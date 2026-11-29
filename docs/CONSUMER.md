# MoonLiberty 0.5.0 发布包消费者验证

2026-11-29 发布 Mooncakes，服务器返回 200 OK。源码为 6b4d0d2ecb3e940574e6005f0b0bdda7882fc88e，标签 v0.5.0。 [发布源码](https://github.com/SongYZZZ/moon-liberty/tree/6b4d0d2ecb3e940574e6005f0b0bdda7882fc88e) · [完整构建与测试](https://github.com/SongYZZZ/moon-liberty/actions/runs/46223796816) · [Mooncakes 包](https://mooncakes.io/docs/SongYZZZ/moon-liberty)

独立目录 D:/Dev/Temp/moon-liberty-consumer-050-20261129 精确依赖 SongYZZZ/moon-liberty@0.5.0。日志确认实际从注册表下载。使用固定 moonc/core 0.10.16+b1a0e846e，native 严格检查及运行通过，JS 和 Wasm GC 严格检查通过。

消费者读入两份标量表样本，报告一处 cell_rise 表值变更，提取后仅保留目标单元，SI 查表返回 50 ps。compatibility_json 返回 implemented_format_rules，完整符合性字段为 false。

注册表包与源码中的 49 个 .mbt、8 个包清单及工具链配置逐字节相同。归档保留 LICENSE 与 NOTICE，排除构建、SDK、依赖缓存和验证输出。SHA-256 为 b9b9cf64b4562d2b636073d9f45b5a86284e7dc2d019c682cb5fe0056d6d4b24。

复现依赖写法。

```moonbit
import {
  "SongYZZZ/moon-liberty@0.5.0",
}
```

项目自带的完整升级案例见 [验收说明](ACCEPTANCE.md)。 [0.4.4 历史发布记录](history/CONSUMER_0_4_4.md)
