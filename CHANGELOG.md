# 更新日志

## 0.0.2 · 2026-12-06

- 默认通过 Telegram HTTP Bot API 运行，首次部署只需填写 Bot Token。成对提供 API ID 和 API Hash 可继续使用 MTProto。
- HTTP 接入包含私聊解析、富消息和交互菜单、内联查询及访客模式。需要上传本地媒体时，先私聊发送 `/start` 以允许临时文件上传并复用其 Telegram 文件 ID。
- HTTP 模式遵循 Telegram 公共 Bot API 的上传限制。大视频分段发送，超限原文件或压缩包会提示上传限制。

## 0.0.1 · 2026-12-06

- 首次发布慧慧，一个基于 ParseHubBot 的 Telegram 多平台链接解析机器人。
- 在私聊里直接发送链接即可解析，也可用 `/jx` 预览、`/raw` 获取原文件或 `/zip` 打包。支持内联查询和访客模式。
- `/start` 和 `/help` 提供可展开的帮助，`/lang` 和 `/cfg` 提供可点击的语言和配置菜单。管理员可用 `/admin` 管理平台配置。
- 提供 Docker Compose、中文和英文部署指南，以及 GitHub Actions 构建和测试流程。
