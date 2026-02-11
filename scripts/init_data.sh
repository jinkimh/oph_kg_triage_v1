#!/usr/bin/env bash
# Fuseki 4개 Named Graph에 TTL 적재 — DESIGN §6.2, NFR-205
# 전제: Fuseki 실행 중, dataset "oph" 생성됨 (예: http://localhost:3030/oph)
# 사용: FUSEKI_URL=http://localhost:3030/oph [FUSEKI_USER=admin FUSEKI_PASSWORD=admin] ./scripts/init_data.sh

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
DATA_DIR="$ROOT_DIR/data/ttl"
FUSEKI_URL="${FUSEKI_URL:-http://localhost:3030/oph}"
FUSEKI_USER="${FUSEKI_USER:-admin}"
FUSEKI_PASSWORD="${FUSEKI_PASSWORD:-admin}"
CURL_AUTH="-u ${FUSEKI_USER}:${FUSEKI_PASSWORD}"
GRAPH_TBOX="http://example.org/graph/tbox"
GRAPH_PROFILES="http://example.org/graph/profiles"
GRAPH_REFERENCES="http://example.org/graph/references"
GRAPH_CASES="http://example.org/graph/cases"

echo "=== Fuseki URL: $FUSEKI_URL ==="
echo "=== Loading TBox (ontology) ==="
curl -s $CURL_AUTH -X POST "${FUSEKI_URL}/data?graph=${GRAPH_TBOX}" \
  -H "Content-Type: text/turtle" \
  --data-binary @"$DATA_DIR/ontology.ttl"

echo ""
echo "=== Loading References ==="
curl -s $CURL_AUTH -X POST "${FUSEKI_URL}/data?graph=${GRAPH_REFERENCES}" \
  -H "Content-Type: text/turtle" \
  --data-binary @"$DATA_DIR/references.ttl"

echo ""
echo "=== Loading Profiles (30 diseases, EvidenceItems) ==="
curl -s $CURL_AUTH -X POST "${FUSEKI_URL}/data?graph=${GRAPH_PROFILES}" \
  -H "Content-Type: text/turtle" \
  --data-binary @"$DATA_DIR/profiles.ttl"

echo ""
echo "=== Loading SafetyGate (SymptomCluster + SafetyGateQuestion) ==="
curl -s $CURL_AUTH -X POST "${FUSEKI_URL}/data?graph=${GRAPH_PROFILES}" \
  -H "Content-Type: text/turtle" \
  --data-binary @"$DATA_DIR/safety_gate.ttl"

echo ""
echo "=== Loading Sample Cases ==="
curl -s $CURL_AUTH -X POST "${FUSEKI_URL}/data?graph=${GRAPH_CASES}" \
  -H "Content-Type: text/turtle" \
  --data-binary @"$DATA_DIR/sample_cases.ttl"

echo ""
echo "=== Done. Named graphs: tbox, references, profiles (+ safety_gate), cases ==="
