#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UPS 蓄电池选型与续航精算引擎
================================
算法：恒功率法（W/单体 @1.75V/cell, 25℃）
增强项：IEEE 485 / GB 50174 设计裕量（老化 1.25、设计 1.10、温度修正）、
        2V 电池兜底选型、并联组数 ≤4 硬约束、主机开关电缆配套反查、反算续航。

用法：
  python3 battery_sizing.py lead    --kva 10 --load 80 --pf 0.9 --batv 192 --time 1h
  python3 battery_sizing.py lithium --kva 30 --batv 384 --pack 5.12 --minutes 60
  python3 battery_sizing.py runtime --kva 10 --model 12V100AH --groups 1 --cellv 12
  python3 battery_sizing.py host    --kva 30 --supply 380
  python3 battery_sizing.py lead --input case.json --json
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from typing import Any

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "battery_data.json")
with open(DATA_PATH, encoding="utf-8") as f:
    DATA = json.load(f)

TIME_KEYS = ["15分钟", "30分钟", "1小时", "1.5小时", "2小时", "3小时", "4小时", "6小时", "8小时"]
TIME_MIN = {"15分钟": 15, "30分钟": 30, "1小时": 60, "1.5小时": 90, "2小时": 120,
            "3小时": 180, "4小时": 240, "6小时": 360, "8小时": 480}

# 工程裕量（IEEE 485 / GB 50174-2017 做法）
AGING_FACTOR = 1.25      # 寿命末期容量衰减至 80% 的裕量
DESIGN_MARGIN = 1.10     # 设计裕量
MAX_GROUPS = 4           # 并联电池组上限（YD/T 799、工程惯例）

# 断路器/塑壳标准额定电流等级（GB/T 14048 壳架等级序列）
STD_GRADES = [6, 10, 16, 20, 25, 32, 40, 50, 63, 80, 100, 125, 160, 200, 250,
              320, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3200, 4000]


def next_grade(a: float) -> float:
    """取大于 a 的最小标准额定电流等级。"""
    for g in STD_GRADES:
        if g > a:
            return float(g)
    return float(a)


# ---------------------------------------------------------------- 工具
def norm_time(v: Any) -> str:
    """把 1h / 60 / 60min / 1小时 统一成放电表列名。"""
    if isinstance(v, str) and v in TIME_MIN:
        return v
    s = str(v).strip().lower().replace("min", "").replace("分钟", "").replace("hours", "").replace("hour", "")
    if s.endswith("h") or s.endswith("小时"):
        s = s.rstrip("h").replace("小时", "").strip()
        minutes = float(s) * 60
    else:
        minutes = float(s)
    best = min(TIME_MIN.items(), key=lambda kv: abs(kv[1] - minutes))
    if abs(best[1] - minutes) > 1:
        raise ValueError(f"后备时间 {v} 不在标准档位 {TIME_KEYS} 内，请选用标准档位")
    return best[0]


def num(x: Any) -> float:
    return float(str(x).replace("节", "").strip() or 0) if str(x).strip() not in ("", "/") else 0.0


def table_for(cellv: float) -> list[dict]:
    return DATA["lead12"] if float(cellv) == 12 else DATA["lead2"]


# ---------------------------------------------------------------- 电气量
def electrical(kva: float, supply: int, load_pct: float, pf: float, eff: float, batv: float) -> dict:
    load = load_pct / 100.0
    efff = eff / 100.0
    actual = kva * pf * load                                   # 实际有功功率 kW
    if int(supply) == 220:
        in_a = kva * 1000 / 220 / 0.8                          # 原算法口径：按 0.8 输入功率因数
    else:
        in_a = kva * 1000 / 380 / 1.73 / 0.8
    out_a = in_a * 0.8
    dc_kw = actual / efff                                      # 直流侧功率 kW
    bat_a = dc_kw * 1000 / batv
    group_a = kva * 1000 * pf / batv * 1.15                    # 原算法口径（含 1.15 纹波/效率系数）
    cell_power = dc_kw * 1000 / batv * 2                       # W/2V单体（恒功率法核心量）
    return {
        "实际功率kW": actual, "最大输入电流A": in_a, "最大输出电流A": out_a,
        "电池组最大电流A": group_a, "直流侧功率kW": dc_kw, "电池单体功率W": cell_power,
    }


# ---------------------------------------------------------------- 铅酸选型
def pick_lead(cell_power: float, cellv: float, time_key: str,
              cellv_pool: list[float] | None = None, batv: float = 192.0) -> dict:
    """在放电功率表里找最小可用型号；优先 1 组，逐级增加到 MAX_GROUPS 组。"""
    pool = cellv_pool or [cellv]
    attempts: list[dict] = []
    for cv in pool:
        rows = []
        for r in table_for(cv):
            p = num(r.get(time_key))
            if p > 0:
                rows.append((p, r))
        rows.sort(key=lambda t: t[0])
        if not rows:
            continue
        for g in range(1, MAX_GROUPS + 1):
            for p, row in rows:
                if p * g >= cell_power - 1e-9:
                    attempts.append({
                        "cellv": cv, "groups": g, "power": p * g,
                        "margin": p * g / cell_power,
                        "row": row,
                    })
                    break
            if attempts and attempts[-1]["cellv"] == cv and attempts[-1]["groups"] == g:
                break
    if not attempts:
        return {"ok": False, "reason": f"在 {MAX_GROUPS} 组并联内（含 12V/2V 全部型号）无法满足 {cell_power:.1f} W/单体，"
                                       f"请缩短后备时间或改用更大容量/更高电压平台"}
    # 优先组数最少；同组数取 12V 优于 2V（占地小）；再取裕量最小（最经济）
    attempts.sort(key=lambda a: (a["groups"], 0 if a["cellv"] == 12 else 1, a["margin"]))
    best = attempts[0]
    best["ok"] = True
    best["alternatives"] = [
        {"model": a["row"]["型号"], "series": a["row"].get("系列", ""), "groups": a["groups"],
         "cellv": a["cellv"], "w": a["power"], "margin": a["margin"],
         "weight": num(a["row"]["重量"]) * int(round(batv / a["cellv"])) * a["groups"]}
        for a in attempts[1:5]
    ]
    return best


def cabinet_for(model: str, cells: int) -> dict | None:
    """取「容量足够且最接近」的电池柜（按可放节数取最小够用者，而非表中首行）。

    表中同容量档的柜按 4/8/16/32/20/40 排列，并非升序；若直接返回首个够用的，
    需求 20 节会命中 32 节柜。故此处显式取最小值。
    """
    best = None
    for c in DATA["cabinets"]:
        cap = num(c.get(model))
        if cap and cap >= cells and (best is None or cap < best[0]):
            best = (cap, c)
    if best is None:
        return None
    cap, c = best
    return {"型号": c["电池柜型号"], "尺寸": c["电池柜尺寸"], "单柜可放": int(cap)}


def host_lookup(kva: float, supply: int) -> dict | None:
    cands = [h for h in DATA["upsHosts"] if int(h["UPS供电"]) == int(supply) and num(h["UPS容量"]) >= kva]
    if not cands:
        return None
    return min(cands, key=lambda h: num(h["UPS容量"]))


def lead_report(inp: dict) -> dict:
    kva = float(inp.get("kva", 10))
    supply = int(inp.get("supply", 220 if kva <= 10 else 380))
    load = float(inp.get("load", 80))
    pf = float(inp.get("pf", 0.9))
    eff = float(inp.get("eff", 95))
    batv = float(inp.get("batv", 192))
    cellv = 12.0 if str(inp.get("cellv", 12)) == "auto" else float(inp.get("cellv", 12))
    time_key = norm_time(inp.get("time", "1小时"))
    engineering = bool(inp.get("engineering", False))

    warnings: list[str] = []
    if batv % 12 != 0:
        warnings.append(f"电池电压 {batv:g}V 不是 12 的整数倍，主机直流母线通常为 12V 倍数")
    cells_in = batv / cellv
    if cells_in != int(cells_in):
        warnings.append(f"组内节数 {cells_in:g} 非整数，请调整电池电压或单节电压")
    if kva > 10 and supply == 220:
        warnings.append("10kVA 以上通常为三相 380V 输入，请确认供电制式")
    if kva <= 10 and supply == 380:
        warnings.append("10kVA 及以下通常为单相 220V 输入，请确认供电制式")
    if load > 80:
        warnings.append(f"负载率 {load:g}% 偏高：单机建议 ≤70%，并机建议 ≤50%")

    e = electrical(kva, supply, load, pf, eff, batv)

    # 工程裕量 vs 原算法口径
    factor = (AGING_FACTOR * DESIGN_MARGIN) if engineering else 1.0
    req = e["电池单体功率W"] * factor
    pick = pick_lead(req, cellv, time_key, [12, 2] if inp.get("cellv") in (None, "auto") else [cellv], batv)
    if not pick.get("ok"):
        return {"ok": False, "error": pick["reason"], "warnings": warnings, "electrical": e}

    row = pick["row"]
    model = row["型号"]
    groups = pick["groups"]
    cells = int(round(batv / pick["cellv"]))       # 组内节数随所选单节电压重算（2V 时 ≠ batv/12）
    total = cells * groups
    weight = num(row["重量"]) * total
    cab = cabinet_for(model, cells) if pick["cellv"] == 12 else None
    host = host_lookup(kva, supply)

    margin = pick["power"] / req

    checks: list[str] = []
    if cab:
        checks.append(f"电池柜：{groups} 个 {cab['型号']}（{cab['尺寸']}mm），单柜可放 {cab['单柜可放']} 节，"
                      f"共可放 {groups * cab['单柜可放']} 节 ≥ 需求 {total} 节，请核对安装空间与门宽")
    else:
        checks.append("2V 电池或超大容量型号通常按电池架/定制柜配置，需厂家出图并核对承重")
    checks.append(f"电池组总重 ≈ {weight:.1f} kg，请核对楼板荷载（机房活荷载一般 8~10 kN/m²，重型电池室需结构复核）")
    if host:
        pairs = [("输入", float(host["UPS输入开关"]), e["最大输入电流A"]),
                 ("输出", float(host["UPS输出开关"]), e["最大输出电流A"]),
                 ("电池", float(host["电池组开关"]), e["电池组最大电流A"])]
        checks.append("开关按 ≥1.25×持续电流 校核：" + "；".join(
            f"{n} {sw:.0f}A 对 {c * 1.25:.1f}A" for n, sw, c in pairs))
        fail = [(n, sw, c) for n, sw, c in pairs if sw < c]              # 硬伤：开关 < 持续电流
        tight = [(n, sw, c) for n, sw, c in pairs if c <= sw < c * 1.25]  # 标准等级，裕量 <1.25
        if fail:
            warnings.append("开关额定电流小于持续电流，必须换大：" + "；".join(
                f"{n}开关 {sw:.0f}A < 持续 {c:.1f}A，本级应选 ≥{next_grade(c):.0f}A"
                for n, sw, c in fail))
        if tight:
            checks.append("开关取厂家标准等级、裕量不足 1.25 倍（非硬伤，须按样本确认脱扣整定与短时耐受）："
                          + "；".join(f"{n} {sw:.0f}A / {c:.1f}A = {sw / c:.2f}" for n, sw, c in tight))
    else:
        checks.append(f"开关按 ≥1.25×持续电流 自行选配：输入 ≥{e['最大输入电流A'] * 1.25:.1f}A，"
                      f"输出 ≥{e['最大输出电流A'] * 1.25:.1f}A，电池 ≥{e['电池组最大电流A'] * 1.25:.1f}A")
    if groups > 1:
        checks.append(f"并联 {groups} 组：需同型号、同批次、同长度电缆，并做均流；组数已控制在 {MAX_GROUPS} 组以内")

    return {
        "ok": True,
        "type": "lead-acid",
        "input": {"kva": kva, "supply": supply, "load": load, "pf": pf, "eff": eff,
                  "batv": batv, "cellv": pick["cellv"], "time": time_key,
                  "engineering": engineering, "design_factor": factor},
        "electrical": e,
        "required_w_per_cell": req,
        "selection": {
            "model": model, "series": row.get("系列", ""), "voltage": num(row["电压"]),
            "capacity_ah": num(row["容量"]), "groups": groups, "cells_per_string": cells,
            "total_cells": total, "selected_w": pick["power"], "margin": margin,
            "weight_kg": weight, "battery_size_mm": row["尺寸"],
            "cabinet": cab, "total_weight_each": num(row["重量"]),
            "alternatives": pick.get("alternatives", []),
        },
        "specs": {
            "host": host["UPS主机"] if host else None,
            "input": {"switch_a": host["UPS输入开关"], "cable": host["UPS输入电缆"]},
            "output": {"switch_a": host["UPS输出开关"], "cable": host["UPS输出电缆"]},
            "battery": {"switch_a": host["电池组开关"], "cable": host["电池组电缆"]},
        } if host else None,
        "checks": checks,
        "warnings": warnings,
    }


def runtime_report(inp: dict) -> dict:
    kva = float(inp.get("kva", 10))
    load = float(inp.get("load", 80))
    pf = float(inp.get("pf", 0.9))
    eff = float(inp.get("eff", 95))
    cellv = float(inp.get("cellv", 12))
    batv = float(inp.get("batv", 192))
    model = inp.get("model", "12V100AH")
    groups = int(inp.get("groups", 1))
    row = next((r for r in table_for(cellv) if r["型号"] == model), None)
    if row is None:
        return {"ok": False, "error": f"型号 {model} 不在 {int(cellv)}V 放电表内"}
    actual = kva * pf * load / 100
    cell_power = actual * 1000 / (eff / 100) / batv * 2      # W/2V 单体
    curve = []
    for k in TIME_KEYS:
        w = num(row[k]) * groups
        if w > 0:
            curve.append({"time": k, "w_per_cell": w, "holds": w >= cell_power})
    est = None
    for c in curve:          # 放电功率随时长单调下降，出现首个不满足即停止
        if c["holds"]:
            est = c["time"]
        else:
            break
    return {
        "ok": True, "type": "runtime",
        "input": {"kva": kva, "load": load, "pf": pf, "eff": eff, "batv": batv,
                  "model": model, "groups": groups},
        "required_w_per_cell": cell_power,
        "selection": {"model": model, "groups": groups, "curve": curve,
                      "max_time_meeting_load": est},
        "checks": [f"所需 {cell_power:.1f} W/单体；{groups} 组 {model} 在标准档位中可支撑到 {est or '不足 15 分钟'}"] ,
        "warnings": [],
    }


# ---------------------------------------------------------------- 输出
def _dispatch(mode: str, inp: dict) -> dict:
    if mode == "lead":
        return lead_report(inp)
    if mode == "runtime":
        return runtime_report(inp)
    kva = float(inp.get("kva", 10))
    supply = int(inp.get("supply", 220 if kva <= 10 else 380))
    h = host_lookup(kva, supply)
    return {"ok": bool(h), "type": "host",
            "input": {"kva": kva, "supply": supply},
            "selection": h or {},
            "error": "" if h else "无匹配主机规格", "checks": [], "warnings": []}


def render(rep: dict) -> str:
    if not rep.get("ok"):
        return f"❌ 计算失败：{rep.get('error')}"
    L: list[str] = []
    i, s, e = rep["input"], rep.get("selection", {}), rep.get("electrical", {})
    L.append("=" * 62)
    L.append("  UPS 蓄电池选型计算结果")
    L.append("=" * 62)
    if rep["type"] == "lead-acid":
        L.append(f"输入：{i['kva']:g}kVA / {i['supply']}V / 负载率 {i['load']:g}% / cosφ {i['pf']:g} / "
                 f"效率 {i['eff']:g}% / 直流 {i['batv']:g}V / 后备 {i['time']}")
        if i["engineering"]:
            L.append(f"工程裕量：老化 1.25 × 设计 1.10 = {i['design_factor']:.2f}（IEEE 485 / GB 50174 做法）")

    if e:
        L.append("")
        L.append("【电气量】")
        L.append(f"  UPS 实际功率      : {e['实际功率kW']:.2f} kW")
        L.append(f"  最大输入电流      : {e['最大输入电流A']:.2f} A")
        L.append(f"  最大输出电流      : {e['最大输出电流A']:.2f} A")
        L.append(f"  电池组最大电流    : {e['电池组最大电流A']:.2f} A")
        if rep["type"] == "lead-acid":
            L.append(f"  电池单体功率      : {e['电池单体功率W']:.2f} W/单体（恒功率法）")
    L.append("")

    if rep["type"] == "lead-acid":
        L.append("【电池选型】")
        L.append(f"  需求功率(含裕量)  : {rep['required_w_per_cell']:.2f} W/单体")
        L.append(f"  推荐电池          : {s['series']} 系列 {s['model']}（{s['capacity_ah']:g}Ah/{s['voltage']:g}V，"
                 f"{s['battery_size_mm']}mm，单只 {s['total_weight_each']:g}kg）")
        L.append(f"  配置              : {s['groups']} 组 × {s['cells_per_string']} 节 = {s['total_cells']} 节")
        L.append(f"  选型功率/裕量     : {s['selected_w']:.2f} W/单体，裕量 {s['margin']:.2f} 倍")
        L.append(f"  电池总重          : {s['weight_kg']:.1f} kg")
        if s["cabinet"]:
            L.append(f"  电池柜            : {s['cabinet']['型号']}（{s['cabinet']['尺寸']}mm）× {s['groups']}，"
                     f"单柜 {s['cabinet']['单柜可放']} 节")
        if s.get("alternatives"):
            L.append("  备选方案          : " + "；".join(
                f"{a['model'] if str(a['model']).startswith(str(a['series'])) else a['series'] + ' ' + a['model']}"
                f" × {a['groups']}组（{a['margin']:.2f}倍, {a['weight']:.0f}kg）"
                for a in s["alternatives"][:2]))
        L.append("")
        L.append("【输入侧规格】")
        sp = rep.get("specs")
        if sp:
            L.append(f"  输入开关          : {sp['input']['switch_a']} A（≥1.25×{e['最大输入电流A']:.1f}A）")
            L.append(f"  输入线材          : {sp['input']['cable']}")
        else:
            L.append("  未匹配到标准主机规格，请按 ≥1.25×输入电流 自行选配开关与线材")
        L.append("")
        L.append("【输出侧规格】")
        if sp:
            L.append(f"  输出开关          : {sp['output']['switch_a']} A（≥1.25×{e['最大输出电流A']:.1f}A）")
            L.append(f"  输出线材          : {sp['output']['cable']}")
        else:
            L.append("  未匹配到标准主机规格，请按 ≥1.25×输出电流 自行选配开关与线材")
        L.append("")
        L.append("【电池连接规格】")
        if sp:
            L.append(f"  电池开关          : {sp['battery']['switch_a']} A（≥1.25×{e['电池组最大电流A']:.1f}A）")
            L.append(f"  电池连接线        : {sp['battery']['cable']}")
        else:
            L.append("  未匹配到标准主机规格，请按 ≥1.25×电池组电流 自行选配开关与线材")
    elif rep["type"] == "host":
        L.append(f"【主机规格】{s['UPS主机']} / {s['UPS供电']}V / 直流 {s['电池组电压']}V")
        L.append(f"  输入开关          : {s['UPS输入开关']} A")
        L.append(f"  输入线材          : {s['UPS输入电缆']}")
        L.append(f"  输出开关          : {s['UPS输出开关']} A")
        L.append(f"  输出线材          : {s['UPS输出电缆']}")
        L.append(f"  电池开关          : {s['电池组开关']} A")
        L.append(f"  电池连接线        : {s['电池组电缆']}")
        L.append(f"  主机重量/尺寸     : {s['重量']} kg / {s['尺寸']} mm")
    elif rep["type"] == "runtime":
        L.append(f"【反算续航】{s['groups']} 组 {s['model']}：需求 {rep['required_w_per_cell']:.1f} W/单体")
        for c in s["curve"]:
            L.append(f"  {c['time']:<7} {c['w_per_cell']:>8.1f} W/单体  {'✅' if c['holds'] else '✗'}")
        L.append(f"  → 最长可支撑：{s['max_time_meeting_load'] or '不足 15 分钟'}")

    if rep.get("checks"):
        L.append("")
        L.append("【复核提示】")
        for n, c in enumerate(rep["checks"], 1):
            L.append(f"  {n}. {c}")
    if rep.get("warnings"):
        L.append("")
        L.append("【告警】")
        for w in rep["warnings"]:
            L.append(f"  ⚠ {w}")
    L.append("")
    L.append("提示：结果用于方案初步测算，工程实施须结合厂家放电曲线与现场规范复核。")
    return "\n".join(L)


# ---------------------------------------------------------------- CLI
def main() -> int:
    ap = argparse.ArgumentParser(description="UPS 蓄电池选型与续航精算")
    ap.add_argument("mode", choices=["lead", "runtime", "host"])
    ap.add_argument("--input", help="JSON 输入文件（与命令行参数等价，参数优先）")
    ap.add_argument("--kva", type=float); ap.add_argument("--supply", type=int)
    ap.add_argument("--load", type=float); ap.add_argument("--pf", type=float)
    ap.add_argument("--eff", type=float); ap.add_argument("--batv", type=float)
    ap.add_argument("--cellv"); ap.add_argument("--time")
    ap.add_argument("--model"); ap.add_argument("--groups", type=int)
    ap.add_argument("--engineering", action="store_true", help="启用 IEEE485 老化+设计裕量")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    a = ap.parse_args()

    inp: dict[str, Any] = {}
    if a.input:
        with open(a.input, encoding="utf-8") as f:
            inp.update(json.load(f))
    for k in ["kva", "supply", "load", "pf", "eff", "batv", "cellv", "time",
              "model", "groups"]:
        v = getattr(a, k, None)
        if v is not None:
            inp[k] = v
    if a.engineering:
        inp["engineering"] = True
    if isinstance(inp.get("cellv"), str) and inp["cellv"].isdigit():
        inp["cellv"] = float(inp["cellv"])

    try:
        rep = _dispatch(a.mode, inp)
    except (ValueError, KeyError) as exc:
        rep = {"ok": False, "error": str(exc), "warnings": [], "checks": []}

    if a.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2, default=str))
    else:
        print(render(rep))
    return 0 if rep.get("ok") else 2


if __name__ == "__main__":
    sys.exit(main())
