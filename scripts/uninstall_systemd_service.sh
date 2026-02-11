#!/usr/bin/env bash
# systemd 서비스 비활성화/삭제 (root 권한 필요)
# 사용:
#   ./scripts/uninstall_systemd_service.sh

set -euo pipefail

SERVICE_NAME="oph-triage.service"
UNIT_PATH="/etc/systemd/system/${SERVICE_NAME}"

if ! command -v systemctl >/dev/null 2>&1; then
  echo "[ERROR] systemctl을 찾을 수 없습니다."
  exit 1
fi

if ! sudo -n true >/dev/null 2>&1; then
  echo "[INFO] sudo 비밀번호가 필요합니다. 아래 명령을 직접 실행하세요:"
  echo "  sudo bash $0"
  exit 1
fi

echo "[1/4] Stop + disable ${SERVICE_NAME}"
sudo systemctl disable --now "${SERVICE_NAME}" || true

echo "[2/4] Remove unit file"
sudo rm -f "${UNIT_PATH}"

echo "[3/4] Reload systemd daemon"
sudo systemctl daemon-reload

echo "[4/4] Done"
