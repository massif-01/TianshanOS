# 从代码核对接口与权限

RM-01 · 天山 OS 0.8.1　[文档中心](README.md)

先查[网页调用入口](../components/ts_webui/web/js/api.js)和[接口注册表](../components/ts_api/src/)，再核对[请求方法与访问策略](../components/ts_api/include/ts_api_policy.h)。接口入口允许提交请求后，具体操作还会检查账号和锁定状态。

| 任务 | 接口 | 注意事项 |
| --- | --- | --- |
| 查询设备状态 | `device.status` | [设备接口](../components/ts_api/src/ts_api_device.c) |
| 查看存储状态 | `storage.status` | [存储接口](../components/ts_api/src/ts_api_storage.c) |
| 检查 SD 卡与目录 | `storage.sd.inspect` | admin 或 root 读取卡和目录状态 |
| 补齐或初始化 | `storage.sd.prepare` | POST。补齐目录可用 admin。格式化要求 root，且运维锁定已解除 |
| 核对自动化配置 | `automation.config.status` | [配置接口](../components/ts_api/src/ts_api_automation.c) |

**整卡格式化会清空数据。** 应按[卡片维护逻辑](../components/ts_api/src/ts_api_sd.c)读取最新状态并核对目标。挂载失败时，先保留数据，避免直接初始化。

本页提供当前实现的查找入口。旧接口示例仅用于历史排查。

[查看历史资料](archive/legacy/API_REFERENCE.md)
