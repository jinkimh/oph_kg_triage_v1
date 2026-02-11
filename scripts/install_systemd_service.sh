#!/usr/bin/env bash
# systemd 서비스 설치/활성화 (root 권한 필요)
# 사용:
#   ./scripts/install_systemd_service.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
SERVICE_NAME="oph-triage.service"
UNIT_PATH="/etc/systemd/system/${SERVICE_NAME}"

if ! command -v systemctl >/dev/null 2>&1; then
  echo "[ERROR] systemctl을 찾을 수 없습니다. systemd 환경에서 실행하세요."
  exit 1
fi

if ! command -v docker >/dev/null 2>&1; then
  echo "[ERROR] docker 명령을 찾을 수 없습니다."
  exit 1
fi

if ! sudo -n true >/dev/null 2>&1; then
  echo "[INFO] sudo 비밀번호가 필요합니다. 아래 명령을 직접 실행하세요:"
  echo "  sudo bash $0"
  exit 1
fi

TMP_UNIT="$(mktemp)"
cat > "$TMP_UNIT" <<EOF
[Unit]
Description=Oph Triage KG (Docker Compose)
After=network-online.target docker.service
Wants=network-online.target docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=${ROOT_DIR}
ExecStart=/usr/bin/docker compose up -d
ExecStop=/usr/bin/docker compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
EOF

echo "[1/4] Installing unit: ${UNIT_PATH}"
sudo install -m 644 "$TMP_UNIT" "$UNIT_PATH"
rm -f "$TMP_UNIT"

echo "[2/4] Reloading systemd daemon"
sudo systemctl daemon-reload

echo "[3/4] Enabling + starting ${SERVICE_NAME}"
sudo systemctl enable --now "${SERVICE_NAME}"

echo "[4/4] Status"
sudo systemctl --no-pager --full status "${SERVICE_NAME}" || true

echo ""
echo "서비스 주소: http://117.16.152.123:1291"
