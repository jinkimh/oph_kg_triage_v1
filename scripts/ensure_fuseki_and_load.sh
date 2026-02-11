#!/usr/bin/env bash
# Fuseki 기동 대기 → 데이터셋 "oph" 없으면 생성 → init_data.sh 실행
# 사용: ./scripts/ensure_fuseki_and_load.sh
# 전제: docker compose up -d fuseki 로 Fuseki가 3030에서 떠 있음

set -e
FUSEKI_HOST="${FUSEKI_HOST:-http://localhost:3030}"
FUSEKI_URL="${FUSEKI_URL:-http://localhost:3030/oph}"
FUSEKI_USER="${FUSEKI_USER:-admin}"
FUSEKI_PASSWORD="${FUSEKI_PASSWORD:-admin}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "=== Waiting for Fuseki at $FUSEKI_HOST ==="
for i in {1..30}; do
  if curl -sf -o /dev/null "$FUSEKI_HOST/\$/ping" 2>/dev/null || curl -sf -o /dev/null "$FUSEKI_HOST/" 2>/dev/null; then
    echo "Fuseki is up."
    break
  fi
  echo "  attempt $i/30..."
  sleep 2
done

echo "=== Creating dataset 'oph' if missing ==="
# Fuseki 2/4: POST $/datasets with dbName, dbType
CREATE_RES=$(curl -s -w "\n%{http_code}" -X POST "$FUSEKI_HOST/\$/datasets" \
  -u "${FUSEKI_USER}:${FUSEKI_PASSWORD}" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "dbName=oph&dbType=tdb2" 2>/dev/null || true)
HTTP_CODE=$(echo "$CREATE_RES" | tail -n1)
if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "201" ] || [ "$HTTP_CODE" = "204" ]; then
  echo "Dataset created or already exists (HTTP $HTTP_CODE)."
elif [ "$HTTP_CODE" = "409" ] || [ "$HTTP_CODE" = "000" ]; then
  echo "Dataset may already exist or server returned $HTTP_CODE. Proceeding to load."
else
  echo "Create response (code $HTTP_CODE): $(echo "$CREATE_RES" | head -n -1)"
fi

echo "=== Loading KG data (init_data.sh) ==="
export FUSEKI_URL
export FUSEKI_USER
export FUSEKI_PASSWORD
"$SCRIPT_DIR/init_data.sh"

echo "=== Done. Use FUSEKI_URL=$FUSEKI_URL for API. ==="
