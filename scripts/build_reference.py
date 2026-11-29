#!/usr/bin/env python3
"""从 scripts/battery_data.json 重新生成 references/battery-database.md 中的主机规格表。

只重写第 4 节（UPS 主机配套规格）的表体，其余章节保持原样，避免手工转录出错。
用法：python3 scripts/build_reference.py
"""
from __future__ import annotations

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "scripts", "battery_data.json")
MD = os.path.join(ROOT, "references", "battery-database.md")
HDR = {"UPS输入电缆": "UPS输入线材", "UPS输出电缆": "UPS输出线材", "电池组电缆": "电池线材"}
NOTE = ("**重量、尺寸**取自 2026-11-29 提供的《工作簿3.xlsx》（重量 kg / 尺寸 mm）；"
        "**电池组开关、电池线材**取自同日提供的《工作簿4.xlsx》；"
        "输入/输出侧开关与线材见下表，全部按所选品牌样本复核。")
DOUBT = ("⚠️ **存疑（按原表照录，未擅改）**：160KVA（202kg）轻于 120KVA（266kg）；"
         "500KVA 与 600KVA 同为 900kg，而 600KVA 尺寸更小。若与实际机型不符，请回查厂家样本。")
DOUBT2 = ("⚠️ **电池回路注意**：60KVA 电池开关 160A 低于满负载持续电流 161.7A（含 1.15 纹波系数），"
          "本级宜取 200A；10KVA/220V 电池线材 1*6（约 40~50A 载流量）对 53.9A 已接近上限，"
          "若为管内敷设须放大。上述均按原表照录，未擅改。")


def main() -> int:
    data = json.load(open(DATA, encoding="utf-8"))
    hosts = data["upsHosts"]

    cols = list(hosts[0].keys())
    head = "| " + " | ".join(HDR.get(c, c) for c in cols) + " |"
    sep = "|" + "|".join(["---"] * len(cols)) + "|"
    body = [
        "| " + " | ".join(str(r.get(c, "")).replace("|", "/") for c in cols) + " |"
        for r in hosts
    ]
    table = "\n".join([head, sep] + body)

    lines = open(MD, encoding="utf-8").read().split("\n")
    try:
        start = next(i for i, l in enumerate(lines) if l.startswith("## 4. UPS 主机配套规格"))
        end = next(i for i, l in enumerate(lines) if i > start and l.startswith("## 5."))
    except StopIteration:
        print("未找到第 4 / 第 5 节，放弃写入")
        return 1

    new_sec = [
        lines[start],
        "",
        "**输入开关、输入线材、输出开关、输出线材、电池开关、电池线材**六项即计算书「开关与线材」段的取值来源。",
        "按 `kVA + 供电制式` 取最接近的一档；跨品牌须以该品牌样本为准。",
        "",
        NOTE,
        "",
        DOUBT,
        "",
        DOUBT2,
        "",
        table,
        "",
    ]
    out = lines[:start] + new_sec + lines[end:]
    open(MD, "w", encoding="utf-8").write("\n".join(out))
    print(f"已重写第 4 节：{len(hosts)} 行 → {MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
