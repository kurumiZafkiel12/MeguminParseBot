# 慧慧 · MeguminParseBot

Telegram 多平台链接解析机器人。

[English](README.en.md)

名字取自《为美好的世界献上祝福！》里的惠惠，机器人显示名为「慧慧」。
本项目基于 [ParseHubBot](https://github.com/z-mio/parse_hub_bot/tree/229f18c5cc88faa9a790cab3cef78d61c5f2f252)，由梓澪发起，采用 [MIT 许可证](LICENSE)。

## 在 Telegram 里用慧慧

打开慧慧的私聊，点「开始」打开魔法书。直接贴链接会按默认方式解析。想指定下一条链接的输出，先点按钮再贴链接。

| 按钮 | 作用 |
|---|---|
| 预览、原文件、打包 | 选择下一条链接的输出方式 |
| 重新解析 | 对下一条链接跳过旧缓存 |
| 支持的平台 | 查看可解析的网站和内容类型 |
| 配置、语言 | 更改默认输出、解析设置或显示语言 |
| 平台配置 | 管理员在私聊中管理 Cookie 和代理 |

选完模式后可以点「取消」。在私聊底部点「慧慧的魔法书」可随时返回主菜单。升级后如果旧对话还没显示新按钮，发一次「魔法书」就能打开。

想在其他聊天里调用慧慧，可以选择这两种方式：

- **内联模式**。在 BotFather 用 `/setinline` 启用。要让选中的视频或音频自动上传，再用 `/setinlinefeedback` 开启结果回传并选择 100%。随后在聊天输入框键入 `@机器人用户名 链接`，点选结果发送。 [Telegram 内联模式说明](https://core.telegram.org/bots/inline)
- **访客模式**。在 BotFather 小程序中启用 **Guest Mode**，然后在支持的聊天里发送 `@机器人用户名 链接`，慧慧会直接回复。 [Telegram 访客模式说明](https://core.telegram.org/bots/features#guest-bots)

使用内联或访客模式发送需要现场上传的媒体前，先私聊慧慧发送 `/start`。慧慧会在私聊临时上传文件并清理临时消息，再把文件发到你选择的聊天。公共 Bot API 的新上传上限为照片 10 MB、其他文件 50 MB。大视频会分段，超限原文件和压缩包会提示上传限制。 [Telegram 文件限制](https://core.telegram.org/bots/api#sending-files)

## ✨ 功能特性

- 🎬 **多平台解析** — 抖音、B站、YouTube、小红书、Twitter 等 20+ 主流平台一站搞定
- ⚡ **内联模式** — 在任意聊天窗口输入 `@BotUsername <链接>` 即可解析
- 👥 **访客模式** — 在支持的聊天中发送 `@BotUsername <链接>`，让慧慧直接回复
- 🖼️ **Tg 兼容** — 自动转码、长图切割、大视频分段
- 📦 **多种模式** — 在线预览, 原始文件, 打包下载
- 🐳 **Docker 部署** — 开箱即用

## 📦 支持平台一览

| 平台            | 视频 | 图文 | 其他                        |
|-----------------|:----:|:----:|-----------------------------|
| **Twitter / X** |  ✅  |  ✅  | 📝 文章                     |
| **Instagram**   |  ✅  |  ✅  |                             |
| **YouTube**     |  ✅  |      | 🎵 音乐                     |
| **Facebook**    |  ✅  |      |                             |
| **Threads**     |  ✅  |  ✅  |                             |
| **Bilibili**    |  ✅  |      | 📝 动态, 🎵 音乐            |
| **抖音**        |  ✅  |  ✅  | ☀️日常                      |
| **TikTok**      |  ✅  |  ✅  |                             |
| **微博**        |  ✅  |  ✅  |                             |
| **小红书**      |  ✅  |  ✅  |                             |
| **贴吧**        |  ✅  |  ✅  |                             |
| **微信公众号**  |      |  ✅  |                             |
| **微信视频号**  |  ✅  |      |                             |
| **快手**        |  ✅  |  ✅  |                             |
| **酷安**        |      |  ✅  |                             |
| **皮皮虾**      |  ✅  |  ✅  |                             |
| **最右**        |  ✅  |  ✅  |                             |
| **小黑盒**      |  ✅  |  ✅  |                             |
| **Snapchat**    |  ✅  |      |                             |
| **知乎**        |  ✅  |  ✅  | 🐶 问答, 专栏, 圈子, 日报   |
| **豆瓣**        |  ✅  |  ✅  | 👥 小组话题                 |
| **Bangumi**     |      |  ✅  | 💬 条目讨论, 日志, 小组话题 |
| **今日头条**    |  ✅  |  ✅  | 📰 文章, 微头条             |
| **Medium**      |  ✅  |  ✅  | 📰 文章                     |
| **煎蛋**        |      |  ✅  | 📰 文章, 💬 话题            |

> 🔧 更多平台持续接入中...

## 🚀 快速开始

### 首次交互式部署

1. 在 BotFather 发送 `/newbot`，把显示名设为「慧慧」，选一个尚未占用且以 `bot` 结尾的用户名。注册后复制 Bot Token。 [打开 BotFather](https://t.me/BotFather)
2. 在装有 Docker 的 Linux x86-64 服务器上，用 Bash 粘贴下面整段命令。拉取镜像后，粘贴 BotFather 给的 Bot Token 并按回车，输入时不会回显。要开启管理员按钮，可再填 Telegram 数字用户 ID。

```bash
(
  set -e
  image=ghcr.io/kurumizafkiel12/meguminparsebot:v0.0.3
  docker pull "$image"

  read -rsp 'BotFather 的 Bot Token: ' BOT_TOKEN; printf '\n'
  if ! [[ "$BOT_TOKEN" =~ ^[0-9]+:[A-Za-z0-9_-]+$ ]]; then
    printf '请填写 BotFather 提供的完整 Bot Token。\n' >&2
    exit 1
  fi

  read -rp '管理员数字 ID（可选，逗号分隔）: ' ADMIN_IDS

  export BOT_TOKEN ADMIN_IDS
  docker run -d --name megumin-parse-bot --restart unless-stopped \
    -e BOT_TOKEN -e ADMIN_IDS \
    --mount type=volume,source=megumin-parse-bot_data,target=/app/data \
    --mount type=volume,source=megumin-parse-bot_logs,target=/app/logs \
    "$image"
)
```

启动后回到 Telegram，点「开始」打开魔法书，再发一条公开链接。看启动日志可运行 `docker logs --tail 50 megumin-parse-bot`。

### 保留数据升级

如果你按旧版指南用 Bot Token 启动了 `megumin-parse-bot`，在同一台服务器的 Bash 里粘贴整段命令即可升级到 `v0.0.3`。脚本复用旧容器的 Token、管理员设置、数据卷和日志卷，整个过程无需重新输入。

```bash
(
  script=$(mktemp) || exit 1
  trap 'rm -f -- "$script"' EXIT
  curl -fsSL https://raw.githubusercontent.com/kurumiZafkiel12/MeguminParseBot/main/scripts/upgrade.sh -o "$script" &&
    bash "$script"
)
```

脚本先拉取镜像，再切换容器。新版通过 Telegram 启动检查后，旧容器会保留为 `megumin-parse-bot-before-v003`。如果新版启动失败，脚本会恢复旧容器。升级后在 Telegram 私聊发送「魔法书」即可打开新版菜单。

### 其他运行方式

已有 Compose 部署可以继续使用仓库中的 `docker-compose.yaml`。要在开发环境运行源码，先克隆仓库、设置下文的环境变量、安装 uv，并将 `ffmpeg` 和 `ffprobe` 加入 PATH。YouTube 解析还可能需要 Deno。

```bash
uv sync --locked --python 3.12
uv run --locked bot.py
```

## ⚙️ 配置说明

- **环境变量:** 基础配置
- **平台配置 (可选):** 平台代理和 Cookie

### 📝 环境变量

```dotenv
# ✅ 必填
BOT_TOKEN=     # 机器人 Token，向 @BotFather 申请

# 🔲 可选
API_ID=        # 与 API_HASH 同时设置时启用 MTProto，留空使用 HTTP Bot API
API_HASH=      # MTProto 应用 API Hash，登录 https://my.telegram.org 获取
BOT_PROXY=     # Bot 连接 TG 使用的代理，例：http://127.0.0.1:7890
ADMIN_IDS=     # 管理员的 TG 用户 ID，逗号分隔，例：123456789,987654321
               # 管理员可私聊使用 /admin 管理平台配置，并接收 Cookie 失效告警
```

### 🌐 平台配置

用于为各解析平台单独配置 **代理** 和 **Cookie**。魔法书中的「平台配置」保存后立即生效。

#### 🛠️ 在线管理

使用部署时指定的管理员账号，私聊慧慧，在魔法书里点「平台配置」。

- **全局默认代理** — 设置解析 / 下载的默认代理池
- **平台配置** — 按平台选择代理模式（全局 / 专用 / 直连），管理专用代理池和 Cookie
- **一键测试** — 测试代理连通性；发送链接，用所选 Cookie 逐条解析验证是否可用
- **失效告警** — Cookie 连续解析失败 3 次时通知管理员，可直接跳转更换并用原链接重试
- **导入 / 导出** — 导出完整配置备份，导入文件或 YAML 整份替换；手动改过文件后点「重载配置」生效

### 🔀 代理优先级

解析代理和下载代理各自遵循相同的优先级逻辑：

```
禁用代理 (disable_*_proxy: true)
  ↓ 未禁用
平台专用代理 (parser_proxies / downloader_proxies)
  ↓ 未配置
全局默认代理 (default_parser_proxies / default_downloader_proxies)
  ↓ 未配置
直连（不使用代理）
```

> 💡 当代理池中有多个地址时，每次请求会 **随机选取**一个

### 🍪 支持 Cookie 的平台

- `Twitter / X`
- `Instagram`
- `Threads`
- `YouTube`
- `Bilibili`
- `抖音`
- `TikTok`
- `快手`
- `小红书`
- `知乎`
- `豆瓣`
- `微信视频号`（需要填腾讯元宝 yuanbao.tencent.com 登录后的 Cookie）

<details>
<summary>📄 手动编辑配置文件</summary>

配置文件位于 `data/config/platform_config.yaml`。直接编辑后，可在「平台配置」里点「重载配置」，或重启机器人。

```yaml
# ═══════════════════════ 全局默认代理 ═══════════════════════
# 当某平台未单独配置代理时，会使用全局默认代理
# 支持填写单个地址(字符串)或多个地址(列表，随机选取)
# 支持 http://、https://、socks5://、socks5h:// 协议

default_parser_proxies: http://127.0.0.1:7890        # 解析代理（单个）
default_downloader_proxies: # 下载代理（代理池）
  - http://127.0.0.1:7890
  - http://127.0.0.1:7891

# ═══════════════════════ 平台独立配置 ═══════════════════════
platforms:
  <platform_id>: # 平台 ID，见下方支持列表
    disable_parser_proxy: false          # 是否禁用解析代理（直连）
    disable_downloader_proxy: false      # 是否禁用下载代理（直连）
    parser_proxies: # 该平台专用解析代理池
      - http://proxy1:port
    downloader_proxies: # 该平台专用下载代理池
      - http://proxy2:port
    cookies: # 该平台 Cookie 列表（随机选取）
      - "cookie_string_1"
      - "cookie_string_2"
```

#### 🔑 支持的平台 ID

`<platform_id>` 必须是以下合法的平台 ID：

| 平台 ID           | 对应平台    | 平台 ID     | 对应平台   |
|:------------------|:------------|:------------|:-----------|
| `twitter`         | Twitter / X | `instagram` | Instagram  |
| `youtube`         | YouTube     | `facebook`  | Facebook   |
| `threads`         | Threads     | `bilibili`  | 哔哩哔哩   |
| `douyin`          | 抖音        | `tiktok`    | TikTok     |
| `weibo`           | 微博        | `xhs`       | 小红书     |
| `tieba`           | 百度贴吧    | `weixin`    | 微信公众号 |
| `weixin_channels` | 微信视频号  | `kuaishou`  | 快手       |
| `coolapk`         | 酷安        | `pipix`     | 皮皮虾     |
| `zuiyou`          | 最右        | `xiaoheihe` | 小黑盒     |
| `snapchat`        | Snapchat    | `zhihu`     | 知乎       |
| `douban`          | 豆瓣        | `bangumi`   | Bangumi    |
| `toutiao`         | 今日头条    | `medium`    | Medium     |
| `jandan`          | 煎蛋        |             |            |

#### 📌 配置示例

##### 示例 1：国内平台直连，海外平台走代理

```yaml
default_parser_proxies: http://127.0.0.1:7890
default_downloader_proxies: http://127.0.0.1:7890

platforms:
  bilibili:
    disable_parser_proxy: true
    disable_downloader_proxy: true
  douyin:
    disable_parser_proxy: true
    disable_downloader_proxy: true
  xhs:
    disable_parser_proxy: true
    disable_downloader_proxy: true
```

##### 示例 2：Twitter 配置 Cookie + 使用全局代理

```yaml
default_parser_proxies: http://127.0.0.1:7890
default_downloader_proxies: http://127.0.0.1:7890

platforms:
  twitter:
    cookies:
      - "auth_token=your_token_here; ct0=your_ct0_here"
```

##### 示例 3：YouTube 使用独立代理池

```yaml
platforms:
  youtube:
    parser_proxies:
      - http://proxy-us-1:8080
      - http://proxy-us-2:8080
      - http://proxy-eu-1:8080
    downloader_proxies:
      - http://proxy-us-1:8080
      - http://proxy-eu-1:8080
```

##### 示例 4：B站指定 Cookie 轮换 + 解析直连 + 下载走代理

```yaml
platforms:
  bilibili:
    disable_parser_proxy: true
    downloader_proxies:
      - http://127.0.0.1:7890
    cookies:
      - "SESSDATA=xxx; bili_jct=xxx; buvid3=xxx"
      - "SESSDATA=yyy; bili_jct=yyy; buvid3=yyy"
```

</details>

## 🤝 参与贡献

欢迎提交 Pull Request 或 Issue!

- 核心解析相关请前往 [ParseHub](https://github.com/z-mio/ParseHub)
- Bug 反馈请附上相关 URL 和日志信息

### 开发规范

提交代码前请至少执行:

```bash
ruff format && ruff check --fix && uv run mypy
uv run pytest
```

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 协议开源

---

<div align="center">

**如果这个项目对你有帮助，欢迎点个 ⭐ Star!**

</div>
