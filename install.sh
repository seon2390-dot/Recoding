#!/usr/bin/env bash
# Raspberry Pi OS (Bookworm 기준)에 Recording 앱을 설치하고
# 부팅 시 자동 실행을 위한 systemd 서비스를 등록합니다.
set -euo pipefail

echo "==> 필수 패키지 설치"
sudo apt update
sudo apt install -y \
    python3-picamera2 \
    python3-pyqt5 \
    python3-opengl \
    libcamera-apps \
    ffmpeg \
    --no-install-recommends

INSTALL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CURRENT_USER="${SUDO_USER:-$USER}"

mkdir -p "$HOME/Videos/recording"

echo "==> systemd 서비스 등록 (recording.service)"
sudo tee /etc/systemd/system/recording.service > /dev/null <<EOF
[Unit]
Description=Recording - Raspberry Pi Video Recorder
After=graphical.target

[Service]
Type=simple
User=${CURRENT_USER}
Environment=DISPLAY=:0
Environment=XAUTHORITY=/home/${CURRENT_USER}/.Xauthority
WorkingDirectory=${INSTALL_DIR}
ExecStart=/usr/bin/python3 ${INSTALL_DIR}/run.py
Restart=on-failure
RestartSec=3

[Install]
WantedBy=graphical.target
EOF

sudo systemctl daemon-reload

echo ""
echo "==> 설치 완료"
echo "부팅 시 자동 실행 활성화: sudo systemctl enable recording.service"
echo "지금 바로 실행:          sudo systemctl start recording.service"
echo "수동 실행:                python3 ${INSTALL_DIR}/run.py"
