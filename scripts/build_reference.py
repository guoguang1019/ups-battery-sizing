#!/usr/bin/env python3
"""从 scripts/battery_data.json 重新生成 references/battery-database.md 的第 3、4 节。

第 3 节 = 电池柜规格（可放节数），第 4 节 = UPS 主机配套规格。
其余章节保持原样，避免手工转录出错。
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
CAB_NOTE = ("型号规则：`C-{节数}` 为 100Ah 及以下档（如 C-16 = 可放 16 节 100Ah 级），"
            "`CE{节数}-{容量档}` 为 150/200Ah 档（如 CE32-150 = 可放 32 节 150Ah 级）。"
            "`/` 表示该柜不可放此容量电池；同一柜可放不同容量电池时按表列节数取小。\n\n"
            "选柜规则：取**可放节数 ≥ 需求且容量最小**的那一款（最接近、最省空间），"
            "**不按表中行序**——同档行序为 4/8/16/32/20/40，并非升序，按行序取会"
            "把 20 节需求错配到 32 节柜。")
CAB_SOURCE = "型号取自 2026-11-29 提供的《工作簿5.xlsx》；尺寸与可放节数沿用原表，未改动。"


def md_table(rows: list[dict], hdr: dict | None = None) -> str:
    cols = list(rows[0].keys())
    head = "| " + " | ".join((hdr or {}).get(c, c) for c in cols) + " |"
    sep = "|" + "|".join(["---"] * len(cols)) + "|"
    body = ["| " + " | ".join(str(r.get(c, "")).replace("|", "/") for c in cols) + " |"
            for r in rows]
    return "\n".join([head, sep] + body)


def section_bounds(lines: list[str], num: int) -> tuple[int, int]:
    """返回第 num 节的 [start, end) 行索引（end 指向下一节标题）。"""
    start = next(i for i, l in enumerate(lines) if l.startswith(f"## {num}."))
    nxt = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("## "))
    return start, nxt


def main() -> int:
    data = json.load(open(DATA, encoding="utf-8"))
    lines = open(MD, encoding="utf-8").read().split("\n")

    # 先改靠后的第 4 节，再改第 3 节，避免前面的行号位移
    for num, builder in (
        (4, lambda: ["## 4. UPS 主机配套规格（开关 / 线材 / 重量 / 尺寸）", "",
                     "**输入开关、输入线材、输出开关、输出线材、电池开关、电池线材**六项"
                     "即计算书「开关与线材」段的取值来源。",
                     "按 `kVA + 供电制式` 取最接近的一档；跨品牌须以该品牌样本为准。", "",
                     NOTE, "", DOUBT, "", DOUBT2, "", md_table(data["upsHosts"], HDR), ""]),
        (3, lambda: ["## 3. 电池柜规格（可放节数）", "",
                     CAB_NOTE, "", CAB_SOURCE, "", md_table(data["cabinets"]), ""]),
    ):
        try:
            start, end = section_bounds(lines, num)
        except StopIteration:
            print(f"未找到第 {num} 节，放弃写入")
            return 1
        lines = lines[:start] + builder() + lines[end:]
        print(f"已重写第 {num} 节")

    open(MD, "w", encoding="utf-8").write("\n".join(lines))
    print(f"→ {MD}  （电池柜 {len(data['cabinets'])} 行 / 主机 {len(data['upsHosts'])} 行）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
