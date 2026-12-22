#!/usr/bin/env bash
# 服务器一键更新脚本：拉取 learn-bot 代码到站点目录并写入 Bot Token
# 用法：bash bootstrap.sh <BOT_TOKEN>
set -e
REPO="https://raw.githubusercontent.com/baiwangao/python-learn-bot/main"
TOKEN="${1:-}"

DIR=""
for d in "$PWD" "$HOME" "/home/container" "/mnt/server" "/mnt/server/home"; do
  if [ -f "$d/site.zip" ] || [ -f "$d/app.py" ]; then DIR="$d"; break; fi
done
if [ -z "$DIR" ]; then
  DIR="$(find / -maxdepth 4 -name site.zip 2>/dev/null | head -1 | xargs -r dirname)"
fi
DIR="${DIR:-$HOME}"
echo "==> 目标目录: $DIR"
cd "$DIR"

for f in app.py bot.py codegen.py questions.py store.py .env.example; do
  curl -fsSL "$REPO/$f" -o "$f"
  echo "  ok $f"
done

if [ -n "$TOKEN" ]; then
  printf 'BOT_TOKEN=%s\nBOT_ENABLED=1\n' "$TOKEN" > .env
  echo "==> 已写入 .env"
fi

echo "==> 完成！请在控制台点击「重启」"
ls -la
