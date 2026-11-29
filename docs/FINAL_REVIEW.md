# MoonLiberty 0.5.0 工程验收复查

0.5.0 的交付范围收敛到标准单元库升级审计。已验证入库检查、组合 NLDM 查表、库变更比较与单元提取。旧申报书的全标准兼容交付承诺已撤回，范围调整和旧材料有独立记录。 [逐项验收说明](ACCEPTANCE.md) · [范围变更说明](RESUBMISSION_RESPONSE.md)

| 交付 | 实测 |
| --- | --- |
| 入库检查 | 错误样本的未声明关联引脚返回 UnknownRelatedPin，定位到第 9 行第 7 列 |
| 组合 NLDM 查表 | 合成库内部查表 90 ps，超出网格默认拒绝。公开 IHP 示例读取实际库并输出秒 |
| 升级审计 | 修改四个采样值后只报告一处 cell_rise/values 变化，同一坐标变为 130 ps |
| 单元提取 | 提取 INV_X1 后只有该单元，lint 零错误，复查仍为 130 ps |
| 辅助规则 | compat 输出 implemented_format_rules，expand 输出 syntax_roundtrip。支持边界见规则目录 |
| 工具链和回归 | moonc/core 0.10.16+b1a0e846e。原生 361 项，核心 JS/Wasm GC 各 336 项。CLI 验收 37 次，辅助规则 33 次，不变量 70 次（含 55 次 Decimal 核对） |

两套固定外部读取器核对了 IHP 312 次和 Nangate 72 次数值查询，共 384 次，并验证相应的结构往返和提取。Yosys 固定样本通过结构核对，ASAP7 原始缺分号样本继续返回错误。

完整标准认证、CCS/ECSM/LVF 数值计算、路径 STA 和向量展开均在交付范围之外。解析成功的扩展结构可保留，规则列表仅覆盖已实施项目。公开接口保留，JSON 增加适用范围。 [规则与格式范围](STANDARD_CONFORMANCE.md)

0.5.0 已发布并通过独立安装运行。GitHub 对发布源码的完整 CI 通过。 [CI](https://github.com/SongYZZZ/moon-liberty/actions/runs/46223796816)对已报赛事轮次能否采用本次范围，由组委会确认。 [消费者验证](CONSUMER.md) · [0.4.4 复查记录](history/FINAL_REVIEW_0_4_4.md)
