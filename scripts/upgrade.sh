#!/usr/bin/env bash
set +x
set -euo pipefail

name=megumin-parse-bot
image=ghcr.io/kurumizafkiel12/meguminparsebot:v0.0.3
backup=$name-before-v003
candidate=$name-next-v003

die() {
  printf '%s\n' "$1" >&2
  exit 1
}

original=$(docker container inspect --format '{{.Id}}' "$name") ||
  die "找不到旧容器 $name。此命令适用于按首次部署指南创建的容器。"
old_image=$(docker container inspect --format '{{.Config.Image}}' "$original")
was_running=$(docker container inspect --format '{{.State.Running}}' "$original")
if [[ $old_image == "$image" && $was_running == true ]]; then
  printf '慧慧 v0.0.3 已在运行。\n'
  exit 0
fi

for reserved_name in "$backup" "$candidate"; do
  if docker container inspect "$reserved_name" >/dev/null 2>&1; then
    die "容器名 $reserved_name 已被占用。请先检查已有的升级记录。"
  fi
done

mounts=$(docker container inspect --format '{{range .Mounts}}{{println .Destination}}{{end}}' "$original")
if ! grep -Fxq /app/data <<< "$mounts"; then
  die '旧容器没有 /app/data 挂载，无法确认数据能随容器迁移。'
fi

# Read settings without printing their values or putting them in command arguments.
unset BOT_TOKEN API_ID API_HASH
settings=$(docker container inspect --format '{{range .Config.Env}}{{println .}}{{end}}' "$original")
env_args=()
while IFS= read -r setting; do
  key=${setting%%=*}
  case "$key" in
    BOT_TOKEN|ADMIN_IDS|API_ID|API_HASH|BOT_PROXY|DATA_PATH|LANGUAGE|CACHE_MAX_ENTRIES|CACHE_DISABLED|\
    RATE_LIMIT_ENABLED|RATE_LIMIT_BURST|RATE_LIMIT_BURST_WINDOW|RATE_LIMIT_COOLDOWN|\
    RATE_LIMIT_THROTTLE|RATE_LIMIT_THROTTLE_WINDOW|DOWNLOAD_DIR|DATABASE_URL|DEBUG|\
    DEBUG_SKIP_CLEANUP|DEMO_MODE)
      export "$setting"
      env_args+=(-e "$key")
      ;;
  esac
done <<< "$settings"
unset settings setting

[[ -n ${BOT_TOKEN:-} ]] || die '旧容器中找不到 Bot Token。'
[[ -z ${API_ID:-} && -z ${API_HASH:-} ]] ||
  die '此升级命令适用于使用 Bot Token 启动的 HTTP Bot API 部署。'

docker pull "$image"
new_id=
cutover=false
renamed=false
rollback() {
  local status=$?
  if (( status == 0 )); then
    return
  fi
  trap - EXIT INT TERM
  if [[ -n $new_id ]] && ! docker rm -f "$new_id" >/dev/null; then
    printf '无法移除新容器。已保留原容器和数据卷。\n' >&2
    exit "$status"
  fi
  if [[ $renamed == true ]] && ! docker rename "$original" "$name"; then
    printf '无法恢复容器名称。旧容器仍保留为 %s。\n' "$backup" >&2
    exit "$status"
  fi
  if [[ $cutover == true && $was_running == true ]] && ! docker start "$original" >/dev/null; then
    printf '无法重新启动旧容器 %s。\n' "$name" >&2
    exit "$status"
  fi
  if [[ $cutover == true ]]; then
    printf '升级失败，旧容器已恢复。\n' >&2
  fi
  exit "$status"
}
trap rollback EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

new_id=$(docker create --name "$candidate" --restart unless-stopped \
  --volumes-from "$original" "${env_args[@]}" "$image")
cutover=true
if [[ $was_running == true ]]; then
  docker stop "$original" >/dev/null
fi
docker rename "$original" "$backup"
renamed=true
docker rename "$new_id" "$name"
docker start "$new_id" >/dev/null

deadline=$((SECONDS + 90))
while (( SECONDS < deadline )); do
  state=$(docker container inspect --format '{{.State.Status}} {{.RestartCount}}' "$new_id")
  [[ $state == 'running 0' ]] || die '新版容器在启动时退出或重启。'
  if docker logs "$new_id" 2>&1 | grep -F '慧慧已连接 Telegram HTTP Bot API' >/dev/null; then
    printf '慧慧已升级到 v0.0.3。旧容器保留为 %s。\n' "$backup"
    exit 0
  fi
  sleep 2
done
die '新版容器在 90 秒内未完成 Telegram 启动检查。'
