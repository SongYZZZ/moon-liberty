# Liberty 2017.06 参考规则与格式范围

格式规则参照 Synopsys《Liberty User Guides and Reference Manual Suite》Version 2017.06。版本仅说明规则取自哪份文档。来源、许可及样本见 [REFERENCES](REFERENCES.md)。

| 操作 | 当前范围 |
| --- | --- |
| inspect、lint | 读取单个具名 library，建模直接标量引脚，运行已实现的库级、单元、引用和表检查 |
| compat | 执行报告列出的规则、库级扩展声明检查，并验证 AST 写出后可重新读入。lint 负责独立的领域检查 |
| normalize、extract、expand | 确定性写出并重新解析验证结构。expand 仅从显式 JSON 源映射解析完整语句片段 |
| query | 四类组合 NLDM 表，标量、一维、二维。秒和法拉为 CLI 输入，秒为输出 |
| 高级模型和扩展 | 已解析的结构可随 AST 保留和参与差异。列明的三维表、功耗表和部分 LVF 矩表可检查形状 |

compat 输出的 validation_scope 为 implemented_format_rules。implemented_checks_passed 仅代表已执行规则的结果，implemented_rule_ids 可直接对照规则目录，roundtrip_verified 表示当前输入的结构往返已验证。--standard 2017.06 是调用者指定的参考版本。原有 complete_standard_conformance 和 rule_inventory_exhaustive 字段为 false。expand 输出的 validation_scope 为 syntax_roundtrip。

输入为普通 UTF-8 文本，允许一个开头 BOM。include 只接受显式提供的叶文件名，完整语句片段与根共享预算，嵌套 include 返回错误。资源上限及求值边界见 [支持范围](SUPPORT.md)。

[规则目录](standards/implemented-rules.json)列明 18 个已实现的规则族及其依据、测试和边界。[按结构查看](standards/liberty-2017.06.json) · [复现补充案例](STANDARD_CASES.md)

原版曾把全格式兼容列为未来目标。0.5.0 撤回这一交付承诺，并将审核范围限定于有运行证据的功能。原版表述保留在版本历史中。 [范围变更记录](RESUBMISSION_RESPONSE.md) · [0.4.4 原文](https://github.com/SongYZZZ/moon-liberty/blob/v0.4.4/docs/STANDARD_CONFORMANCE.md)
