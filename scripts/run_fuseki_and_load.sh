#!/usr/bin/env bash
# Fuseki 기동 → 대기 → KG 적재 → 확인. (로컬 API는 별도 실행)
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

echo "=== 1) Fuseki 컨테이너 기동 ==="
docker compose up -d fuseki

echo "=== 2) Fuseki 준비 대기 (최대 60초) ==="
for i in $(seq 1 30); do
  if curl -sf -o /dev/null "http://localhost:3030/\$/ping" 2>/dev/null; then
    echo "    Fuseki 응답 OK."
    break
  fi
  echo "    $i/30 대기 중..."
  sleep 2
done

echo "=== 3) KG 데이터 적재 (admin 비밀번호) ==="
export FUSEKI_URL="http://localhost:3030/oph"
export FUSEKI_USER=admin
export FUSEKI_PASSWORD=admin
"$SCRIPT_DIR/init_data.sh"

echo "=== 4) 확인: /oph 쿼리 테스트 ==="
COUNT=$(curl -s -X POST "http://localhost:3030/oph/query" \
  -H "Content-Type: application/sparql-query" \
  -d "SELECT (COUNT(*) AS ?n) WHERE { GRAPH <http://example.org/graph/profiles> { ?s ?p ?o } }" 2>/dev/null | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    bindings = d.get('results', {}).get('bindings', [])
    print(bindings[0]['n']['value'] if bindings else '0')
except Exception:
    print('0')
" 2>/dev/null || echo "0")
echo "    profiles 그래프 트리플 수: $COUNT"

echo ""
echo "=== 완료. 이제 API를 아래처럼 실행하세요 ==="
echo "  export FUSEKI_URL=http://localhost:3030"
echo "  export FUSEKI_PASSWORD=admin"
echo "  python3 -m uvicorn src.server:app --host 0.0.0.0 --port 8000"
echo ""
echo "  또는 전체 스택: docker compose up -d  (fuseki + api + web)"
echo "  웹: http://localhost:3000  (Docker) 또는 cd web && npm run dev → http://localhost:5173"
