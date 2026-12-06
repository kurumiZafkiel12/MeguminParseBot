# 慧慧 · MeguminParseBot

A multi-platform Telegram link parsing bot.

[简体中文](README.md)

Inspired by Megumin from KonoSuba. The Telegram display name is 慧慧.
Based on [ParseHubBot](https://github.com/z-mio/parse_hub_bot/tree/229f18c5cc88faa9a790cab3cef78d61c5f2f252) by 梓澪, under the [MIT License](LICENSE).

## Use the bot in Telegram

Open the bot's private chat and tap **Start** to see the spellbook. Send a supported link directly to use the default mode, or tap a button first to set the output for your next link.

| Button | What it does |
|---|---|
| Preview, Original file, ZIP archive | Choose the output for the next link |
| Parse again | Bypass the cache for the next link |
| Supported platforms | See available sites and content types |
| Settings, Language | Change your default mode, parsing preferences, or language |
| Platform settings | Manage cookies and proxies in a private chat as an administrator |

After choosing a mode, you can tap **Cancel**. The **Megumin's spellbook** button at the bottom of the private chat reopens the main menu. If an existing chat has no button after upgrading, send `spellbook` to open it.

- **Inline mode.** Enable `/setinline` in BotFather. Set `/setinlinefeedback` to 100% to upload selected video and audio results. Type `@BotUsername <link>` in the chat's input field, then select a result to send. [Telegram inline mode documentation](https://core.telegram.org/bots/inline)
- **Guest mode.** Enable **Guest Mode** in the BotFather Mini App, then send `@BotUsername <link>` in a supported chat to get a reply from the bot. [Telegram guest mode documentation](https://core.telegram.org/bots/features#guest-bots)

Send `/start` in the bot's private chat before using inline or guest mode with media that needs an upload. The bot uploads it briefly in that chat, removes the temporary message, and sends the result to the chat you chose. The public Bot API caps new uploads at 10 MB for photos and 50 MB for other files. Large videos are split. Original files and archives above the cap produce an upload-limit message. [Telegram file limits](https://core.telegram.org/bots/api#sending-files)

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
2. On a Linux x86-64 server with Docker, paste the following block into Bash. After the image pulls, paste your BotFather token and press Enter. The terminal hides the token as you enter it. To enable the admin button, also enter your numeric Telegram user ID.

```bash
(
  set -e
  image=ghcr.io/kurumizafkiel12/meguminparsebot:v0.0.3
  docker pull "$image"

  read -rsp 'Bot token from BotFather: ' BOT_TOKEN; printf '\n'
  if ! [[ "$BOT_TOKEN" =~ ^[0-9]+:[A-Za-z0-9_-]+$ ]]; then
    printf 'Enter the complete bot token from BotFather.\n' >&2
    exit 1
  fi

  read -rp 'Admin IDs (optional, comma-separated): ' ADMIN_IDS

  export BOT_TOKEN ADMIN_IDS
  docker run -d --name megumin-parse-bot --restart unless-stopped \
    -e BOT_TOKEN -e ADMIN_IDS \
    --mount type=volume,source=megumin-parse-bot_data,target=/app/data \
    --mount type=volume,source=megumin-parse-bot_logs,target=/app/logs \
    "$image"
)
```

Tap **Start** in Telegram to open the spellbook, then send a public link. To see startup logs, run `docker logs --tail 50 megumin-parse-bot`.

### Upgrade in place

If you deployed `megumin-parse-bot` with a bot token using the earlier guide, paste this block into Bash on the same server to upgrade to `v0.0.3`. The script reuses your token, admin settings, data volume, and log volume without prompting.

```bash
(
  script=$(mktemp) || exit 1
  trap 'rm -f -- "$script"' EXIT
  curl -fsSL https://raw.githubusercontent.com/kurumiZafkiel12/MeguminParseBot/main/scripts/upgrade.sh -o "$script" &&
    bash "$script"
)
```

The script pulls the image before switching containers. After the new container passes its Telegram startup check, the old container stays stopped as `megumin-parse-bot-before-v003`. If startup fails, the script restores the old container. Send `魔法书` in a private Telegram chat to open the new menu.

### Other ways to run the bot

Existing Compose deployments can keep using `docker-compose.yaml`. To run the source in a development environment, clone the repository, set the variables below, install uv, and put `ffmpeg` and `ffprobe` on PATH. YouTube parsing may also require Deno.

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
BOT_TOKEN=     # Bot token; create one via @BotFather

# 🔲 Optional
API_ID=        # Set along with API_HASH to use MTProto. Leave both empty for HTTP Bot API.
API_HASH=      # MTProto application hash from https://my.telegram.org
BOT_PROXY=     # Proxy for the bot's Telegram connection, e.g. http://127.0.0.1:7890
ADMIN_IDS=     # Telegram user IDs of admins, comma-separated, e.g. 123456789,987654321
               # Admins can use /admin in private chat to manage platform config and receive cookie failure alerts
```

### 🌐 Platform Configuration

Configure **proxies** and **cookies** for each parser platform from **Platform settings**. Saved changes take effect immediately.

#### 🛠️ Online Management

From a Telegram account added as an administrator during setup, tap **Platform settings** in the spellbook in a private chat.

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
**Reload Configuration** in **Platform settings** or restart the bot to apply the changes.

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
