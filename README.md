# Recording

Raspberry Pi 4 + 7형 터치 디스플레이 + 적외선(NoIR) 카메라 모듈로 동작하는
터치스크린 기반 비디오 레코더입니다. 화면을 터치해서 녹화 시작/중지, 사진
촬영, 저장된 영상 목록 확인을 할 수 있습니다.

## 사용 하드웨어

- Raspberry Pi 4
- Raspberry Pi Touch Display 7inch (공식 800x480 DSI 터치 디스플레이)
- Raspberry Pi Infrared Illuminated NoIR Camera Module 5MP (IR 필터가 없는
  5MP 카메라, 적외선 LED 조명 내장으로 저조도/야간 촬영 가능)

## 주요 기능

- 라이브 프리뷰를 보면서 버튼 터치로 녹화 시작/중지 (H.264, mp4로 저장)
- 녹화 중 경과 시간 표시
- 사진(정지 이미지) 촬영
- 저장된 영상 목록 및 용량 확인
- 저장 공간(여유 공간) 실시간 표시
- 부팅 시 자동 실행을 위한 systemd 서비스 제공
- `config.json`으로 해상도, 비트레이트, 저장 경로, 상하/좌우 반전 설정 가능

## 하드웨어 연결

1. **카메라 모듈**: Raspberry Pi 4의 `CAM` 포트(CSI 커넥터)에 리본 케이블로
   연결합니다. 케이블의 파란 면이 이더넷 포트 쪽을 향하도록 끼웁니다.
2. **7형 터치 디스플레이**: 공식 DSI 케이블로 Pi의 `DISPLAY` 포트에 연결하고,
   전원/터치 인식을 위한 USB 케이블을 Pi의 USB 포트에 연결합니다.
3. **IR 조명**: 카메라 모듈에 적외선 LED가 내장되어 있다면 대부분 자체
   전원(카메라 케이블 또는 별도 5V)으로 동작합니다. 모듈 설명서의 배선을
   따르세요. GPIO로 IR LED를 켜고 끄는 모델이라면 `src/camera.py`에 원하는
   GPIO 핀 제어 코드를 추가해서 확장할 수 있습니다.

## 설치 (Raspberry Pi OS Bookworm 기준)

1. `raspi-config`에서 카메라 인터페이스가 활성화되어 있는지 확인합니다.
   (`sudo raspi-config` → `Interface Options` → `Camera` → 활성화 후 재부팅)
2. 카메라가 정상 인식되는지 확인합니다.

   ```bash
   libcamera-hello --list-cameras
   ```

3. 이 저장소를 라즈베리파이로 클론합니다.

   ```bash
   git clone <이 저장소 URL> Recording
   cd Recording
   ```

4. 설치 스크립트를 실행합니다. 필요한 패키지 설치와 자동 실행용 systemd
   서비스 등록을 한 번에 처리합니다.

   ```bash
   ./install.sh
   ```

## 실행

수동 실행:

```bash
python3 run.py
```

부팅 시 자동 실행하려면:

```bash
sudo systemctl enable recording.service
sudo systemctl start recording.service
```

앱은 전체화면(800x480)으로 열리며, 오른쪽 패널에 녹화/사진/목록/종료 버튼이
있습니다.

## 화면 구성

| 버튼 | 동작 |
| --- | --- |
| ● 녹화 시작 / ■ 녹화 중지 | 영상 녹화를 시작하거나 중지합니다. 녹화 중에는 버튼이 빨간색으로 바뀌고 경과 시간이 표시됩니다. |
| 사진 촬영 | 현재 화면을 JPEG로 저장합니다. |
| 저장 목록 | 저장된 영상 파일 목록과 각 파일 용량을 보여줍니다. |
| 종료 | 앱을 종료합니다. |

저장 위치 하단에는 남은 저장 공간(GB)이 실시간으로 표시됩니다.

## 설정 (`config.json`)

```json
{
  "video_resolution": [1920, 1080],
  "preview_resolution": [800, 480],
  "bitrate": 10000000,
  "output_dir": "~/Videos/recording",
  "flip_horizontal": false,
  "flip_vertical": false
}
```

- `video_resolution`: 녹화 해상도
- `preview_resolution`: 화면 프리뷰 해상도 (7형 디스플레이는 800x480 권장)
- `bitrate`: H.264 인코딩 비트레이트 (bps)
- `output_dir`: 녹화 영상/사진이 저장되는 폴더
- `flip_horizontal` / `flip_vertical`: 카메라 장착 방향에 따라 좌우/상하 반전

설정을 바꾼 뒤에는 앱을 재시작해야 적용됩니다.

## 저장 위치

기본적으로 영상은 `~/Videos/recording/video_YYYYMMDD_HHMMSS.mp4`, 사진은
`~/Videos/recording/photo_YYYYMMDD_HHMMSS.jpg` 형식으로 저장됩니다.

## 야간/저조도 촬영 (NoIR + 적외선)

NoIR 카메라는 적외선 차단 필터가 없어 낮에는 색감이 다소 붉게(핑크빛) 보일
수 있습니다. 대신 어두운 환경에서 적외선 조명과 함께 사용하면 흑백에 가까운
선명한 야간 영상을 얻을 수 있습니다. 실내 상시 감시용으로 쓸 경우 조명이
없는 환경에서는 IR 조명이 켜진 상태로 사용하는 것을 권장합니다.

## 문제 해결

- **카메라가 인식되지 않음**: `libcamera-hello --list-cameras` 로 카메라가
  보이는지 확인하고, 리본 케이블 방향과 `raspi-config`의 카메라 활성화
  여부를 점검하세요.
- **화면이 안 뜨거나 터치가 안 먹힘**: `DISPLAY`, `XAUTHORITY` 환경변수가
  systemd 서비스에 올바르게 설정되어 있는지 확인하세요 (`install.sh`가
  자동으로 설정합니다). 데스크톱 로그인 세션이 떠 있어야 합니다.
- **녹화 파일이 재생되지 않음**: `ffmpeg`가 설치되어 있는지 확인하세요
  (`sudo apt install ffmpeg`).
- **화면이 상하/좌우로 뒤집혀 보임**: `config.json`의 `flip_horizontal`,
  `flip_vertical` 값을 조정하세요.

## 프로젝트 구조

```
Recording/
├── README.md
├── install.sh          # 패키지 설치 + systemd 서비스 등록
├── requirements.txt     # apt 설치 안내 (pip 패키지 아님)
├── config.json           # 사용자 설정
├── run.py                 # 실행 진입점
└── src/
    ├── app.py           # PyQt5 터치스크린 UI
    ├── camera.py        # Picamera2 기반 녹화/촬영 제어
    ├── config.py        # 설정 파일 로드/저장
    └── utils.py          # 저장 공간, 시간 포맷 유틸
```
