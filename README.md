# UPS 蓄电池选型与续航精算 Skill

输入「UPS 容量 + 后备时间」，输出**买什么电池、买几只、多少组、多重、放哪个柜**，并直接给出
**输入侧 / 输出侧 / 电池连接**三回的开关规格与线材规格——拿去就能填设备表。

算法为工程通行的**恒功率法（W/单体）**。内置 15 款 12V、12 款 2V 阀控铅酸放电表、
14 款电池柜、20 款 UPS 主机开关线材表，零第三方依赖。

> 在线试用：<https://guoguang1019.github.io/ups-battery-sizing/>

## 安装

作为 WorkBuddy / Claude Skill 使用，克隆到技能目录即可：

```bash
git clone https://github.com/guoguang1019/ups-battery-sizing.git \
  ~/.workbuddy/skills/ups-battery-sizing
```

也可以只用计算器——直接下载 `assets/calculator.html` 双击打开，纯前端、不联网、不上传任何数据。
页面已做响应式适配，手机上打开自动单列排版，宽表格可左右滑动（首列吸附）。

计算器界面要点：

- **复制结果**：计算完点结果卡右上角，整份报告（输入条件 / 电气量 / 电池选型 / 三组开关线材规格 / 结论 / 复核提示）以纯文本写入剪贴板，粘到微信、Word、邮件都是对齐的列。
- **参考表默认隐藏**：底部 4 张数据表（主机配套规格、12V / 2V 放电表、电池柜）默认不显示，页面只留一行工具条；点「显示表格」或「全部展开」按需调出，显示状态本地记忆。打印时工具条与复制按钮自动隐藏。

## 快速开始

```bash
cd scripts

# 铅酸（默认 10kVA / 220V / 负载率80% / cosφ0.9 / 效率95% / 直流192V / 1小时）
python3 battery_sizing.py lead

# 指定参数
python3 battery_sizing.py lead --kva 80 --supply 380 --batv 384 --time 2h

# 开启工程裕量（老化1.25 × 设计1.10，投标/施工图必开）
python3 battery_sizing.py lead --kva 30 --batv 384 --time 2h --engineering

# 反算：这组电池能撑多久
python3 battery_sizing.py runtime --kva 10 --model 12V100AH --groups 1 --batv 192

# 只查主机开关/线材规格
python3 battery_sizing.py host --kva 45 --supply 380

# JSON 输出（便于批处理）
python3 battery_sizing.py lead --kva 30 --batv 384 --time 2h --json
```

## 输出示例

`30kVA / 380V / 2 小时 / 开启工程裕量`：

```
输入：30kVA / 380V / 负载率 80% / cosφ 0.9 / 效率 95% / 直流 384V / 后备 2小时
工程裕量：老化 1.25 × 设计 1.10 = 1.38（IEEE 485 / GB 50174 做法）

【电气量】
  UPS 实际功率      : 21.60 kW
  最大输入电流      : 57.04 A
  最大输出电流      : 45.63 A
  电池组最大电流    : 80.86 A
  电池单体功率      : 118.42 W/单体（恒功率法）

【电池选型】
  需求功率(含裕量)  : 162.83 W/单体
  推荐电池          : 10H 系列 12V250AH（250Ah/12V，522×268×220mm，单只 76.5kg）
  配置              : 1 组 × 32 节 = 32 节
  选型功率/裕量     : 166.20 W/单体，裕量 1.02 倍
  电池总重          : 2448.0 kg
  电池柜            : CE32-200（1100×1220×1550mm）× 1，单柜 32 节
  备选方案          : 2V300AH × 1组（1.18倍, 3456kg）

【输入侧规格】
  输入开关          : 100 A（≥1.25×57.0A）
  输入线材          : 4*16+1*10

【输出侧规格】
  输出开关          : 100 A（≥1.25×45.6A）
  输出线材          : 4*16+1*10

【电池连接规格】
  电池开关          : 100 A（≥1.25×80.9A）
  电池连接线        : 1*16

【复核提示】
  1. 电池柜：1 个 CE32-200（1100×1220×1550mm），单柜可放 32 节，共可放 32 节 ≥ 需求 32 节，请核对安装空间与门宽
  2. 电池组总重 ≈ 2448.0 kg，请核对楼板荷载（机房活荷载一般 8~10 kN/m²，重型电池室需结构复核）
  3. 开关按 ≥1.25×持续电流 校核：输入 100A 对 71.3A；输出 100A 对 57.0A；电池 100A 对 101.1A
  4. 开关取厂家标准等级、裕量不足 1.25 倍（非硬伤，须按样本确认脱扣整定与短时耐受）：电池 100A / 80.9A = 1.24
```

## 目录

```
SKILL.md                      技能定义、工作流、计算书模板、输出红线
references/calc-method.md     公式推导、裕量系数、硬约束、常见错误清单
references/battery-database.md 12V/2V 放电表、电池柜、主机开关线材（由 JSON 生成）
scripts/battery_sizing.py     计算引擎：lead / runtime / host 三模式
scripts/battery_data.json     放电表与主机规格数据
scripts/build_calculator.py   生成离线单页计算器
scripts/build_reference.py    从 JSON 重新生成 battery-database.md 第 3、4 节（电池柜 / 主机）
scripts/example_input.json    参数文件示例
assets/calculator.html        离线计算器成品（单文件、无依赖）
docs/index.html               GitHub Pages 发布副本（由 build_calculator.py 生成）
```

重新生成计算器（两份同步）：

```bash
python3 scripts/build_calculator.py assets/calculator.html --title "UPS 蓄电池选型计算器（离线版）"
python3 scripts/build_calculator.py docs/index.html --title "UPS 蓄电池选型计算器"
```

## 算法要点

```
实际功率 P   = kVA × cosφ × 负载率
输入电流     = S×1000 / (220 或 380×1.732) / 0.8
电池组电流   = S×1000×cosφ / U_bat × 1.15
单体需求 W   = P×1000 / 逆变效率 / U_bat × 2      ← ×2 因放电表以 2V 单体为基准
选型：取最小的 W 使 W×并联组数 ≥ 需求，组数 1~4 试算
```

- **不自动乘裕量**：默认按铭牌算，`--engineering` 才叠加老化 1.25 × 设计 1.10。投标/施工图必开。
- **12V 不够自动降到 2V**：大容量长延时场景，12V 并联组数会超限，引擎自动改选 2V 单体并给备选方案。
- **开关校核分两级**：开关 < 持续电流 → 告警「必须换大」并给出应选标准等级；
  持续电流 ≤ 开关 < 1.25×持续电流 → 仅在复核提示里给出实际倍数（厂家标准等级常见情况，不判报废）。
- **换品牌必须复核**：开关与线材是主机厂标准配置，受端子与内部走线约束，不是纯算术结果。

## 数据来源与免责

放电表与输入/输出侧开关线材为公开样本数据，口径为端电压 1.75V/cell、25℃、新电池；
**主机重量、尺寸**取自 2026-11-29 提供的《工作簿3.xlsx》（重量 kg / 尺寸 mm）；
**电池组开关、电池线材**取自同日提供的《工作簿4.xlsx》。
**结果仅用于方案初步测算**，工程实施须以所购品牌厂家放电曲线、GB 50174 / GB/T 19638.1 /
YD/T 799 及现场规范复核。

## 相关

- 主机拓扑选型、配电单线图、馈出回路计算 → 用 `ups-power-design` 一类配电设计技能，本技能只管电池侧。

## License

MIT
