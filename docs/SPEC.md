# 造纸湿部断纸质控规范

## 业务场景

班组在第 255 分钟提交在制卷次的质控决定。快照是合成的纸机 DCS 抄表、ERP 纸种计划和化验记录，含迟上报、量纲混用、重复计数器冲突、换线拼接及计划重叠。部署后先看质控表，再核对待复查卷次的换线区间与模型分裂路径。容量表示班次最多能领样的实验室席位，默认五个。

## 特征与模型

真空统一为 kPa，速度为米每分钟，浓度为百分数。稳定历史按纸种计算 Welford 方差和仪表下限。拼接断开前序短窗口，分机台、分纸种保存真空下降斜率。CART 使用三维标准化特征和 Gini 降幅，叶节点最少五条，概率采用 Laplace 平滑。树的切点取相邻不同值中点。先验不允许超训练范围读数自动放行。

首个命中处置规则依次为同卷冲突、确认的规格越限、未核验严重读数、模型缺失、高风险，再到继续生产。实验室席位对每台机有独立上限，耗尽时保留待位状态与处置证据。样例卷重由现场转速示意折算，化验对账仍使用独立确认的磅单重量。

## 回放

只统计同时有观察、结单、已确认化验的历史行，训练和复盘分别切开水位。全负样本的加权召回保留空值。曲线展示不同处置阈值下漏判的已确认断纸公斤数。对于真实生产，实际安全限制由现场规程和工艺责任人确认。


## 输入记录

### 机台抄表

- `line` 类型 `str`。
- `reel` 类型 `str`。
- `period` 类型 `int`，有效范围 0–10000000。
- `ingested` 类型 `int`，有效范围 0–10000000。
- `speed` 类型 `float`，有效范围 0–2200。
- `vacuum` 类型 `float`，有效范围 0–1000。
- `vacuum_unit` 类型 `str`。
- `consistency` 类型 `float`，有效范围 0–30。
- `spliced` 类型 `bool`。
- `counter` 类型 `int`，有效范围 0–100000000。
### 纸种换线

- `line` 类型 `str`。
- `grade` 类型 `str`。
- `order` 类型 `str`。
- `effective` 类型 `int`，有效范围 0–10000000。
- `until` 类型 `int`，有效范围 0–10000000。
- `stabilize` 类型 `int`，有效范围 0–180。
- `recorded` 类型 `int`，有效范围 0–10000000。
- `revision` 类型 `int`，有效范围 1–50。
### 湿部特征

- `reel` 类型 `str`。
- `line` 类型 `str`。
- `grade` 类型 `str`。
- `period` 类型 `int`，有效范围 0–10000000。
- `vacuum_kpa` 类型 `float`，有效范围 0–90。
- `consistency` 类型 `float`，有效范围 0–10。
- `speed` 类型 `float`，有效范围 0–2200。
- `steady` 类型 `bool`。
- `spliced` 类型 `bool`。
### 断纸拟合

- `reel` 类型 `str`。
- `line` 类型 `str`。
- `grade` 类型 `str`。
- `period` 类型 `int`，有效范围 0–10000000。
- `consistency_z` 类型 `float`，有效范围 -5000–5000。
- `vacuum_z` 类型 `float`，有效范围 -5000–5000。
- `speed_z` 类型 `float`，有效范围 -5000–5000。
- `break_within` 类型 `bool`。
- `observed` 类型 `int`，有效范围 0–10000000。
### 质检处置

- `reel` 类型 `str`。
- `line` 类型 `str`。
- `grade` 类型 `str`。
- `probability` 类型 `float`，有效范围 0–1。
- `model_ready` 类型 `bool`。
- `feature_reason` 类型 `str`。
- `mass_kg` 类型 `float`，有效范围 1–100000。
- `critical` 类型 `bool`。
- `critical_evidence` 类型 `bool`。
- `period` 类型 `int`，有效范围 0–10000000。
### 班组对账

- `reel` 类型 `str`。
- `grade` 类型 `str`。
- `break_probability` 类型 `float`，有效范围 0–1。
- `mass_kg` 类型 `float`，有效范围 1–100000。
- `observed_break` 类型 `bool`。
- `captured` 类型 `int`，有效范围 0–10000000。
- `finalized` 类型 `int`，有效范围 0–10000000。
- `confirmed` 类型 `bool`。

## 换线和化验复盘

工作台运行证据包含纸种有效期的分钟对账、双侧 CUSUM 真空趋势、不同化验席位的留样损失、CART 单轴反事实及按纸种的可靠性数据。反事实只回放模型对小幅单轴变化的响应，证据保留原路径、目标范围、叶分组样本和阈值变化。稳定分钟与换线、闲置、冲突分钟相加等于班次长度。化验可靠性逐纸种保存已结卷次与磅单体量，概率分箱包含最高档上端点。

## 压榨换辊重放

压榨换辊工作流以 `sheetgrade.press_roll_release` 为入口：

1. `segment_readings` 按机台把连续抄表切段；时钟倒退、重复时间点、计数器回退/跳号和超过 `max_gap` 的断采都会断段。
2. `confirm_press_roll_break` 用换辊点两侧相邻连续抄表确认断点；无法观察边界或中间存在断采时返回未确认。
3. `build_wet_baseline` 只使用换辊后、截止水位前且与目标卷位于同一连续段的稳定非拼接样本。样本达到 `min_samples` 出完整基线；达到 `provisional_samples` 但不足完整样本数时出保守临时基线；否则标记依据不足。
4. 换辊前已结卷保留传入的原放行结论；换辊后队列卷和跨换辊卷只使用换辊后连续段支撑结论，并在 `evidence_segment`/`support_segment` 中给出区间、样本和基线信息。依据不足者沿用既有状态体系转「测点复核」。
5. `LabReservationLedger` 与 `PressRollReleaseService` 以 `batch_id + line + reel` 生成幂等键；同批重放返回原化验位，不新增占用。

HTTP 兼容入口为 `POST /api/press-roll-release`（亦可使用 `/api/press_roll/release`），请求体可包含 `batch_id`、`meters`/`continuous_readings`、`signals`、`reels`/`pending_reels`、`roll_change`、`prior_decisions` 与 `lab`。
