# 慧慧 · MeguminParseBot

A multi-platform Telegram link parsing bot.

[简体中文](README.md)

Inspired by Megumin from KonoSuba. The Telegram display name is 慧慧.
Based on [ParseHubBot](https://github.com/z-mio/parse_hub_bot/tree/229f18c5cc88faa9a790cab3cef78d61c5f2f252) by 梓澪, under the [MIT License](LICENSE).

## Use the bot in Telegram

Once your instance is running, open its Telegram chat, tap **Start**, and send a public link from a supported platform. Send one of these commands to choose the output or open a menu.

| Send to the bot | What it does |
|---|---|
| `/jx <link>` | Show a preview |
| `/raw <link>` | Get the original file |
| `/zip <link>` | Get a ZIP archive |
| `/lang` | Tap a button to choose your language |
| `/cfg` | Choose the default parsing mode and change other preferences |
| `/admin` | Manage platform cookies and proxies in a private chat, as an administrator |

- **Inline mode.** Enable `/setinline` in BotFather, type `@BotUsername <link>` in a chat's input field, then select a result to send. [Telegram inline mode documentation](https://core.telegram.org/bots/inline)
- **Guest mode.** Enable **Guest Mode** in the BotFather Mini App, then send `@BotUsername <link>` in a supported chat to get a reply from the bot. [Telegram guest mode documentation](https://core.telegram.org/bots/features#guest-bots)

## ✨ Features

- 🎬 **Multi-platform parsing** — Parse content from 20+ major platforms, including Douyin, Bilibili, YouTube,
  Xiaohongshu, and Twitter
- ⚡ **Inline mode** — Parse a link from any chat by typing `@BotUsername <link>`
- 👥 **Guest mode** — Send `@BotUsername <link>` in a supported chat to get a direct reply from the bot
- 🖼️ **Telegram-ready media** — Automatic transcoding, long-image splitting, and large-video segmentation
- 📦 **Multiple delivery modes** — Online preview, original file, or packaged download
- 🐳 **Docker deployment** — Ready to use out of the box

## 📦 Supported Platforms

| Platform            | Video | Image Posts | Other                                       |
|---------------------|:-----:|:-----------:|---------------------------------------------|
| **Twitter / X**     |  ✅   |     ✅      | 📝 Articles                                 |
| **Instagram**       |  ✅   |     ✅      |                                             |
| **YouTube**         |  ✅   |             | 🎵 Music                                    |
| **Facebook**        |  ✅   |             |                                             |
| **Threads**         |  ✅   |     ✅      |                                             |
| **Bilibili**        |  ✅   |             | 📝 Updates, 🎵 Music                        |
| **Douyin**          |  ✅   |     ✅      | ☀️ Daily posts                              |
| **TikTok**          |  ✅   |     ✅      |                                             |
| **Weibo**           |  ✅   |     ✅      |                                             |
| **Xiaohongshu**     |  ✅   |     ✅      |                                             |
| **Tieba**           |  ✅   |     ✅      |                                             |
| **WeChat OA**       |       |     ✅      |                                             |
| **WeChat Channels** |  ✅   |             |                                             |
| **Kuaishou**        |  ✅   |     ✅      |                                             |
| **Coolapk**         |       |     ✅      |                                             |
| **Pipixia**         |  ✅   |     ✅      |                                             |
| **Zuiyou**          |  ✅   |     ✅      |                                             |
| **Xiaoheihe**       |  ✅   |     ✅      |                                             |
| **Snapchat**        |  ✅   |             |                                             |
| **Zhihu**           |  ✅   |     ✅      | 🐶 Questions, columns, circles, Daily       |
| **Douban**          |  ✅   |     ✅      | 👥 Group topics                             |
| **Bangumi**         |       |     ✅      | 💬 Subject discussions, blogs, group topics |
| **Toutiao**         |  ✅   |     ✅      | 📰 Articles, Weitoutiao posts               |
| **Medium**          |  ✅   |     ✅      | 📰 Articles                                 |
| **Jandan**          |       |     ✅      | 📰 Articles, 💬 Topics                      |

> 🔧 More platforms are being added continuously...

## 🚀 Quick start

### Interactive first-time setup

1. Send `/newbot` to BotFather. Set the display name to 慧慧, choose an available username ending in `bot`, and copy the bot token. [Open BotFather](https://t.me/BotFather)
2. Sign in to Telegram's developer portal and use **API development tools** to obtain the API ID and hash. [Open my.telegram.org](https://my.telegram.org)
3. Clone the repository and change into its directory in a Bash terminal with Docker and Git installed.

This is a private repository. If Git prompts you, enter `kurumiZafkiel12` for `Username` and paste a **GitHub fine-grained personal access token** into the `Password` prompt. When creating the token, limit **Repository access** to `MeguminParseBot` and grant **Contents** **Read-only** access. The terminal hides the characters as you paste. Press Enter to submit. [Create a GitHub token](https://github.com/settings/personal-access-tokens/new) · [GitHub HTTPS authentication](https://docs.github.com/en/get-started/git-basics/about-remote-repositories#cloning-with-https-urls)

```bash
git clone https://github.com/kurumiZafkiel12/MeguminParseBot.git && cd MeguminParseBot
```

Paste the following block and answer the prompts. The API hash and bot token are hidden as you type. To use `/admin`, enter your numeric Telegram user ID at the last prompt.

```bash
(
  set -e
  docker build -t megumin-parse-bot:local .

  read -rp 'Telegram API ID: ' API_ID
  read -rsp 'Telegram API Hash: ' API_HASH; printf '\n'
  read -rsp 'Bot Token: ' BOT_TOKEN; printf '\n'
  read -rp 'Admin IDs (optional, comma-separated): ' ADMIN_IDS

  if ! [[ "$API_ID" =~ ^[0-9]+$ && -n "$API_HASH" && "$BOT_TOKEN" =~ ^[0-9]+:.+$ ]]; then
    printf 'Check your API ID, API hash, and bot token.\n' >&2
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

The terminal passes credentials to the container. Docker volumes retain the database, session, and logs. Send `/start` in Telegram, then send a public link. To see startup logs, run `docker logs --tail 50 megumin-parse-bot`.

### Other ways to run the bot

Existing Compose deployments can keep using `docker-compose.yaml`. To run the source in a development environment, set the variables below, install uv, and put `ffmpeg` and `ffprobe` on PATH. YouTube parsing may also require Deno.

```bash
uv sync --locked --python 3.12
uv run --locked bot.py
```

## ⚙️ Configuration

- **Environment variables:** Required base configuration
- **Platform configuration (optional):** Per-platform proxies and cookies

### 📝 Environment Variables

```dotenv
# ✅ Required
API_ID=        # Telegram API ID; obtain it at https://my.telegram.org
API_HASH=      # Telegram API Hash; obtain it at the same place
BOT_TOKEN=     # Bot token; create one via @BotFather

# 🔲 Optional
BOT_PROXY=     # Proxy for the bot's Telegram connection, e.g. http://127.0.0.1:7890
ADMIN_IDS=     # Telegram user IDs of admins, comma-separated, e.g. 123456789,987654321
               # Admins can use /admin in private chat to manage platform config and receive cookie failure alerts
```

### 🌐 Platform Configuration

Configure **proxies** and **cookies** for each parser platform. Managing them online with `/admin` is recommended —
changes take effect immediately, no restart required.

#### 🛠️ Online Management

From a Telegram account added as an administrator during setup, send `/admin` to the bot in a private chat.

- **Global default proxies** — Set the default parser / downloader proxy pools
- **Platform config** — Choose a proxy mode per platform (global / dedicated / direct) and manage dedicated proxy pools
  and cookies
- **One-click testing** — Test proxy connectivity; send a link to parse it with each selected cookie and check whether
  it works
- **Failure alerts** — Admins are notified when a cookie fails to parse 3 times in a row, with shortcuts to replace it
  and retry the original link
- **Import / Export** — Export a full config backup, or import a file / YAML to replace the whole config; after editing
  the file manually, tap "Reload Configuration" to apply it

### 🔀 Proxy Priority

Parser and downloader proxies each use the same priority order:

```
Disable proxy (disable_*_proxy: true)
  ↓ if not disabled
Platform-specific proxy (parser_proxies / downloader_proxies)
  ↓ if not configured
Global default proxy (default_parser_proxies / default_downloader_proxies)
  ↓ if not configured
Direct connection (no proxy)
```

> 💡 When a proxy pool contains multiple addresses, one is **selected at random** for every request.

### 🍪 Platforms Supporting Cookies

- `Twitter / X`
- `Instagram`
- `Threads`
- `YouTube`
- `Bilibili`
- `Douyin`
- `TikTok`
- `Kuaishou`
- `Xiaohongshu`
- `Zhihu`
- `Douban`
- `WeChat Channels` (requires the Cookie from Tencent Yuanbao yuanbao.tencent.com after logging in)

<details>
<summary>📄 Edit the config file manually</summary>

The config file is located at `data/config/platform_config.yaml` and can also be edited directly. After editing, tap
"Reload Configuration" in `/admin` or restart the bot to apply the changes.

```yaml
# ═══════════════════════ Global default proxies ═══════════════════════
# A platform without an individual proxy configuration uses the global default.
# A proxy may be a single address (string) or a pool of addresses (list, selected at random).
# Supported schemes: http://, https://, socks5://, socks5h://

default_parser_proxies: http://127.0.0.1:7890        # Parser proxy (single)
default_downloader_proxies: # Downloader proxy (pool)
  - http://127.0.0.1:7890
  - http://127.0.0.1:7891

# ═══════════════════════ Per-platform configuration ═══════════════════════
platforms:
  <platform_id>: # Platform ID; see the supported-platform list below
    disable_parser_proxy: false          # Disable parser proxy (use direct connection)
    disable_downloader_proxy: false      # Disable downloader proxy (use direct connection)
    parser_proxies: # Dedicated parser proxy pool for this platform
      - http://proxy1:port
    downloader_proxies: # Dedicated downloader proxy pool for this platform
      - http://proxy2:port
    cookies: # Cookie list for this platform (selected at random)
      - "cookie_string_1"
      - "cookie_string_2"
```

#### 🔑 Supported Platform IDs

`<platform_id>` must be one of the following valid platform IDs:

| Platform ID       | Platform        | Platform ID | Platform    |
|:------------------|:----------------|:------------|:------------|
| `twitter`         | Twitter / X     | `instagram` | Instagram   |
| `youtube`         | YouTube         | `facebook`  | Facebook    |
| `threads`         | Threads         | `bilibili`  | Bilibili    |
| `douyin`          | Douyin          | `tiktok`    | TikTok      |
| `weibo`           | Weibo           | `xhs`       | Xiaohongshu |
| `tieba`           | Baidu Tieba     | `weixin`    | WeChat OA   |
| `weixin_channels` | WeChat Channels | `kuaishou`  | Kuaishou    |
| `coolapk`         | Coolapk         | `pipix`     | Pipixia     |
| `zuiyou`          | Zuiyou          | `xiaoheihe` | Xiaoheihe   |
| `snapchat`        | Snapchat        | `zhihu`     | Zhihu       |
| `douban`          | Douban          | `bangumi`   | Bangumi     |
| `toutiao`         | Toutiao         | `medium`    | Medium      |
| `jandan`          | Jandan          |             |             |

#### 📌 Configuration Examples

##### Example 1: Use direct connections for mainland Chinese platforms and a proxy for overseas platforms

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

##### Example 2: Configure a Twitter cookie and use the global proxy

```yaml
default_parser_proxies: http://127.0.0.1:7890
default_downloader_proxies: http://127.0.0.1:7890

platforms:
  twitter:
    cookies:
      - "auth_token=your_token_here; ct0=your_ct0_here"
```

##### Example 3: Use a dedicated proxy pool for YouTube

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

##### Example 4: Rotate Bilibili cookies, parse directly, and use a proxy for downloads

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

## 🤝 Contributing

Pull requests and issues are welcome!

- For core parsing features, please visit [ParseHub](https://github.com/z-mio/ParseHub).
- When reporting a bug, please include the relevant URL and log information.

### Development Guidelines

Before submitting code, run at least:

```bash
ruff format && ruff check --fix && uv run mypy
uv run pytest
```

## 📄 License

This project is released under the [MIT License](LICENSE).

---

<div align="center">

**If this project helps you, please consider giving it a ⭐ Star!**

</div>
