#!/usr/bin/env bash
# API만 재빌드·재시작 (코드/렉시콘 반영). Fuseki는 그대로 둠.
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

echo "=== API 이미지 재빌드 (최신 코드·렉시콘 반영) ==="
docker compose build api --no-cache

echo "=== API 컨테이너 재시작 ==="
docker compose up -d api

echo "=== 5초 대기 후 health 확인 ==="
sleep 5
curl -s http://localhost:8000/api/v1/health || true
echo ""
echo "=== 완료. 트리아지 다시 시도해 보세요. ==="
