# MoonLiberty 0.5.0 验收与复现

交付是面向标准单元库升级的检查、组合 NLDM 查表和变更审计。Liberty 2017.06 是已列明格式规则的参考版本。全标准认证、波形与统计求值、路径 STA 和向量展开在本次交付范围之外。 [申报书](../PROJECT_APPLICATION.md) · [范围变更](RESUBMISSION_RESPONSE.md) · [支持范围](SUPPORT.md)

| 可验收承诺 | 输入与步骤 | 需要看到的结果 |
| --- | --- | --- |
| 入库检查 | 对 tests/fixtures/basic.lib 执行 inspect、lint，再用 lint 检查 bad-reference.lib | 正例识别两个单元且 lint 零错误。反例退出 1，关联引脚 NO_PIN 的错误为 UnknownRelatedPin，定位到第 9 行、第 7 列 |
| 单表 NLDM 查表 | 对正例的 INV_X1/Y、关联 A、cell_rise，输入 6e-11 秒、1.1e-14 法拉 | 查表为 90 ps。默认策略在超出网格时返回 OutOfRange，退出 2。公开 IHP 样本另由 examples/query 验证 |
| 库升级审计与提取 | 在正例副本将 cell_rise 四个表值各加 0.04 ns，执行 diff，再提取 INV_X1 并重新 lint、query | diff 退出 1，恰好一处变化，定位到 INV_X1 的 cell_rise/values。同一坐标为 130 ps，提取后仅剩 INV_X1，lint 零错误且仍为 130 ps |

从仓库根运行以下命令。三个场景由 verify.py 构造并断言，输出机器可读证据到 artifacts/verification.json。它在临时目录写出库副本。

```powershell
moon build --release --deny-warn
python scripts/verify.py --executable _build/native/release/build/cmd/moon-liberty/moon-liberty.exe --identity
moon run examples/inspect
moon run examples/query
```

| 验收指南项目 | 证据 |
| --- | --- |
| 1. MoonBit 为主，moonc ≥ 0.10.16 | 核心和 CLI 均为 MoonBit，CI 检查固定的 moonc/core 0.10.16+b1a0e846e |
| 2. GitHub 公开、提交记录清晰 | SongYZZZ/moon-liberty 的 main 分支，身份检查核对 origin、模块、README 和申报书 |
| 3. 声明的核心功能可运行 | 上表三个场景覆盖正常流程及明确失败条件 |
| 4. README 可复现 | README 含安装方式、依赖库接入和基于公开样本的命令 |
| 5. CI 覆盖检查、构建、测试 | 固定工具链、严格检查、release 构建、三后端测试及真实库核对 |
| 6. 运行示例 | examples/inspect 和 examples/query，纳入 CI |
| 7. 核心路径测试 | 361 项 native，纯核心 JS/Wasm GC 各 336 项，37 次 CLI 验收及 33 次规则检查。真实库数值核对见复查报告 |
| 8. 发布到 Mooncakes | 0.5.0 已实际发布，源码标签和从注册表安装的证据见 [消费者验证](CONSUMER.md) |
| 9. 开源许可 | Apache-2.0。外部样本及测试读取器来源、版本与许可见 [REFERENCES](REFERENCES.md) |

本页记录仓库工程自查。以往提交给赛事方的材料所涉及的范围变更，是否纳入该轮验收由组委会确认。 [工程复查报告](FINAL_REVIEW.md)
