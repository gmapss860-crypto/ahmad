#!/usr/bin/env bash
# FreeLLMAPI on this machine: install | start | status | stop | log
set -euo pipefail
HOME_DIR="${FREELLMAPI_HOME:-$HOME/.local/share/freellmapi}"; APP="$HOME_DIR/app"
PORT="${FREELLMAPI_PORT:-3001}"; PIN=e65ac0d63dc6708d39fee44993f2f36b0ee4d76f; URL="http://127.0.0.1:$PORT"
running() { [ -f "$HOME_DIR/pid" ] && kill -0 "$(cat "$HOME_DIR/pid")" 2>/dev/null; }
case "${1:-status}" in
  install)
    mkdir -p "$HOME_DIR"; chmod 700 "$HOME_DIR"
    [ -d "$APP/.git" ] || git clone -q https://github.com/tashfeenahmed/freellmapi "$APP"
    cd "$APP"; git checkout -q "${FREELLMAPI_REF:-$PIN}"
    # No package install scripts; Node 22.13+ has the database built in.
    npm ci -w server -w shared -w client --ignore-scripts --no-audit --no-fund
    npm run build -w server; npm run build -w client
    if [ ! -f .env ]; then
      (umask 077; printf 'ENCRYPTION_KEY=%s\n' "$(node -e 'console.log(require("crypto").randomBytes(32).toString("hex"))')" > .env)
    fi
    echo "installed in $APP" ;;
  start)
    if running; then echo "already running: $URL"; exit 0; fi
    cd "$APP"
    HOST=127.0.0.1 PORT="$PORT" NODE_ENV=production FREEAPI_DB_PATH="$HOME_DIR/data.db" \
      nohup node server/dist/index.js > "$HOME_DIR/log.txt" 2>&1 &
    echo $! > "$HOME_DIR/pid"
    for _ in $(seq 40); do
      curl -fsS --noproxy '*' -o /dev/null "$URL/" 2>/dev/null && { echo "running: $URL"; exit 0; }
      running || break; sleep .5
    done
    tail -20 "$HOME_DIR/log.txt"; exit 1 ;;
  stop) if running; then kill "$(cat "$HOME_DIR/pid")"; fi; rm -f "$HOME_DIR/pid"; echo stopped ;;
  log) tail -40 "$HOME_DIR/log.txt" ;;
  status) if running; then echo "running: $URL"; else echo "not running"; fi ;;
  *) echo "use: install | start | status | stop | log"; exit 2 ;;
esac
