#!/usr/bin/env bash
# 전체 스택 재시작:
# 1) 기존 컨테이너 종료
# 2) Fuseki 재기동 + KG 적재
# 3) API/Web 재기동
# 4) health 확인
#
# 사용:
#   ./scripts/restart_all.sh
#   ./scripts/restart_all.sh --rebuild
#   ./scripts/restart_all.sh --wipe-volume

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

WEB_BIND="${WEB_BIND:-0.0.0.0}"
WEB_PORT="${WEB_PORT:-1291}"

WIPE_VOLUME=false
REBUILD=false

for arg in "$@"; do
  case "$arg" in
    --wipe-volume)
      WIPE_VOLUME=true
      ;;
    --rebuild)
      REBUILD=true
      ;;
    *)
      echo "Unknown option: $arg"
      echo "Usage: ./scripts/restart_all.sh [--rebuild] [--wipe-volume]"
      exit 1
      ;;
  esac
done

echo "=== 1) 기존 컨테이너 종료 ==="
if [ "$WIPE_VOLUME" = true ]; then
  echo "    - Fuseki 볼륨까지 제거합니다 (--wipe-volume)."
  docker compose down -v --remove-orphans
else
  docker compose down --remove-orphans
fi

echo "=== 2) Fuseki 기동 + 데이터 적재 ==="
docker compose up -d fuseki
"$SCRIPT_DIR/ensure_fuseki_and_load.sh"

echo "=== 3) API/Web 기동 ==="
if [ "$REBUILD" = true ]; then
  echo "    - API/Web 이미지를 재빌드합니다 (--rebuild)."
  docker compose up -d --build api web
else
  docker compose up -d api web
fi

echo "=== 4) API health 대기 (최대 60초) ==="
for i in $(seq 1 30); do
  if curl -sf -o /dev/null "http://localhost:8000/api/v1/health"; then
    echo "    API 응답 OK."
    break
  fi
  echo "    $i/30 대기 중..."
  sleep 2
done

echo "=== 5) 상태 확인 ==="
docker compose ps
echo ""
curl -s "http://localhost:8000/api/v1/health" || true
echo ""
if [ "$WEB_BIND" = "0.0.0.0" ]; then
  echo "Web: http://localhost:${WEB_PORT}"
else
  echo "Web: http://${WEB_BIND}:${WEB_PORT}"
fi
echo "API: http://localhost:8000"
echo "Fuseki: http://localhost:3030"
