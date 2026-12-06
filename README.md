# 慧慧 · MeguminParseBot

Telegram 多平台链接解析机器人。

[English](README.en.md)

名字取自《为美好的世界献上祝福！》里的惠惠，机器人显示名为「慧慧」。
本项目基于 [ParseHubBot](https://github.com/z-mio/parse_hub_bot/tree/229f18c5cc88faa9a790cab3cef78d61c5f2f252)，由梓澪发起，采用 [MIT 许可证](LICENSE)。

## 在 Telegram 里用慧慧

有自己的实例后，打开慧慧的私聊，点「开始」，再发一条 B 站、小红书等支持平台的公开链接。慧慧会回复解析结果。想指定这一条的输出形式，把命令和链接一起发：

| 发给慧慧 | 作用 |
|---|---|
| `/jx <链接>` | 查看预览 |
| `/raw <链接>` | 获取原文件 |
| `/zip <链接>` | 打包成压缩包 |
| `/lang` | 点按钮切换语言 |
| `/cfg` | 点开设置，选「默认解析模式」或切换其他选项 |
| `/admin` | 管理员在私聊中用按钮管理平台 Cookie 和代理 |

想在其他聊天里调用慧慧，可以选择这两种方式：

- **内联模式**。在 BotFather 用 `/setinline` 启用，随后在聊天输入框键入 `@机器人用户名 链接`，点选结果发送。 [Telegram 内联模式说明](https://core.telegram.org/bots/inline)
- **访客模式**。在 BotFather 小程序中启用 **Guest Mode**，然后在支持的聊天里发送 `@机器人用户名 链接`，慧慧会直接回复。 [Telegram 访客模式说明](https://core.telegram.org/bots/features#guest-bots)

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
2. 登录 Telegram 的开发者页面，在 **API development tools** 获取 `API_ID` 和 `API_HASH`。 [打开 my.telegram.org](https://my.telegram.org)
3. 在装有 Docker 和 Git 的 Bash 终端克隆仓库并进入目录。

仓库是私有的。如果 Git 提示登录，在 `Username` 输入 `kurumiZafkiel12`，在 `Password` 粘贴你创建的 **GitHub fine-grained personal access token**。创建时将 **Repository access** 限定为 `MeguminParseBot`，并给 **Contents** 设置 **Read-only**。粘贴时终端不会显示字符，按回车即可。 [创建 GitHub Token](https://github.com/settings/personal-access-tokens/new) · [GitHub HTTPS 认证说明](https://docs.github.com/en/get-started/git-basics/about-remote-repositories#cloning-with-https-urls)

```bash
git clone https://github.com/kurumiZafkiel12/MeguminParseBot.git && cd MeguminParseBot
```

粘贴下面整段命令，按提示输入凭据。API Hash 和 Bot Token 输入时会隐藏。要用 `/admin`，在最后一项输入你的 Telegram 数字用户 ID。

```bash
(
  set -e
  docker build -t megumin-parse-bot:local .

  read -rp 'Telegram API ID: ' API_ID
  read -rsp 'Telegram API Hash: ' API_HASH; printf '\n'
  read -rsp 'Bot Token: ' BOT_TOKEN; printf '\n'
  read -rp '管理员数字 ID（可选，逗号分隔）: ' ADMIN_IDS

  if ! [[ "$API_ID" =~ ^[0-9]+$ && -n "$API_HASH" && "$BOT_TOKEN" =~ ^[0-9]+:.+$ ]]; then
    printf '请检查 API ID、API Hash 和 Bot Token。\n' >&2
    exit 1
  fi

  export API_ID API_HASH BOT_TOKEN ADMIN_IDS
  docker run -d --name megumin-parse-bot --restart unless-stopped \
    -e API_ID -e API_HASH -e BOT_TOKEN -e ADMIN_IDS \
    --mount type=volume,source=megumin-parse-bot_data,target=/app/data \
    --mount type=volume,source=megumin-parse-bot_logs,target=/app/logs \
    megumin-parse-bot:local
)
```

凭据由终端交给容器，数据库、会话和日志保存在 Docker 卷中。启动后回到 Telegram 发送 `/start`，再发一条公开链接。看启动日志可运行 `docker logs --tail 50 megumin-parse-bot`。

### 其他运行方式

已有 Compose 部署可以继续使用仓库中的 `docker-compose.yaml`。要在开发环境运行源码，先设置下文的环境变量，安装 uv，并将 `ffmpeg` 和 `ffprobe` 加入 PATH。YouTube 解析还可能需要 Deno。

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
API_ID=        # Telegram API ID，登录 https://my.telegram.org 获取
API_HASH=      # Telegram API Hash，同上获取
BOT_TOKEN=     # 机器人 Token，向 @BotFather 申请

# 🔲 可选
BOT_PROXY=     # Bot 连接 TG 使用的代理，例：http://127.0.0.1:7890
ADMIN_IDS=     # 管理员的 TG 用户 ID，逗号分隔，例：123456789,987654321
               # 管理员可私聊使用 /admin 管理平台配置，并接收 Cookie 失效告警
```

### 🌐 平台配置

用于为各解析平台单独配置 **代理** 和 **Cookie**，推荐通过 `/admin` 在线管理，修改后立即生效，无需重启。

#### 🛠️ 在线管理

使用部署时指定的管理员账号，私聊慧慧并发送 `/admin` 打开配置面板。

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

配置文件位于 `data/config/platform_config.yaml`，也可以直接编辑，修改后在 `/admin` 点「重载配置」或重启 Bot 生效。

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
