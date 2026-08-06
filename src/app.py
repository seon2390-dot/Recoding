"""Touchscreen video recorder UI for the Raspberry Pi 7" Touch Display."""
import sys
from pathlib import Path

from PyQt5 import QtCore, QtWidgets
from picamera2.previews.qt import QGlPicamera2

from .camera import CameraController
from .config import load_config
from .utils import format_duration, free_space_gb, list_recordings

BUTTON_STYLE = """
QPushButton {
    background-color: #2b2b2b;
    color: white;
    border-radius: 12px;
    font-size: 20px;
    padding: 14px;
}
QPushButton:pressed {
    background-color: #444444;
}
"""

RECORD_STYLE_IDLE = BUTTON_STYLE
RECORD_STYLE_ACTIVE = """
QPushButton {
    background-color: #c0392b;
    color: white;
    border-radius: 12px;
    font-size: 20px;
    padding: 14px;
}
QPushButton:pressed {
    background-color: #e74c3c;
}
"""


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.config = load_config()
        self.output_dir = Path(self.config["output_dir"])
        self.camera = CameraController(self.config)

        self.setWindowTitle("Recording")
        self.setStyleSheet("background-color: black;")
        self.showFullScreen()

        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        layout = QtWidgets.QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        preview_w, preview_h = self.config["preview_resolution"]
        self.preview = QGlPicamera2(self.camera.picam2, width=preview_w, height=preview_h, keep_ar=True)
        layout.addWidget(self.preview, stretch=1)

        panel = QtWidgets.QWidget()
        panel.setFixedWidth(220)
        panel.setStyleSheet("background-color: #111111;")
        controls = QtWidgets.QVBoxLayout(panel)
        controls.setSpacing(12)
        controls.setContentsMargins(10, 10, 10, 10)

        self.record_button = QtWidgets.QPushButton("● 녹화 시작")
        self.record_button.setStyleSheet(RECORD_STYLE_IDLE)
        self.record_button.setMinimumHeight(80)
        self.record_button.clicked.connect(self.toggle_recording)
        controls.addWidget(self.record_button)

        self.photo_button = QtWidgets.QPushButton("사진 촬영")
        self.photo_button.setStyleSheet(BUTTON_STYLE)
        self.photo_button.setMinimumHeight(60)
        self.photo_button.clicked.connect(self.take_photo)
        controls.addWidget(self.photo_button)

        self.gallery_button = QtWidgets.QPushButton("저장 목록")
        self.gallery_button.setStyleSheet(BUTTON_STYLE)
        self.gallery_button.setMinimumHeight(60)
        self.gallery_button.clicked.connect(self.open_gallery)
        controls.addWidget(self.gallery_button)

        controls.addStretch(1)

        self.status_label = QtWidgets.QLabel("대기 중")
        self.status_label.setStyleSheet("color: white; font-size: 16px;")
        self.status_label.setWordWrap(True)
        controls.addWidget(self.status_label)

        self.storage_label = QtWidgets.QLabel("")
        self.storage_label.setStyleSheet("color: #aaaaaa; font-size: 14px;")
        controls.addWidget(self.storage_label)

        self.exit_button = QtWidgets.QPushButton("종료")
        self.exit_button.setStyleSheet(BUTTON_STYLE)
        self.exit_button.setMinimumHeight(50)
        self.exit_button.clicked.connect(self.close)
        controls.addWidget(self.exit_button)

        layout.addWidget(panel)

        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update_status)
        self.timer.start(1000)

        self.camera.start()
        self.update_status()

    def toggle_recording(self):
        if self.camera.recording:
            self.camera.stop_recording()
            self.record_button.setText("● 녹화 시작")
            self.record_button.setStyleSheet(RECORD_STYLE_IDLE)
        else:
            filepath = self.camera.start_recording(self.output_dir)
            self.record_button.setText("■ 녹화 중지")
            self.record_button.setStyleSheet(RECORD_STYLE_ACTIVE)
            self.status_label.setText(f"녹화 중: {filepath.name}")

    def take_photo(self):
        filepath = self.camera.capture_photo(self.output_dir)
        self.status_label.setText(f"사진 저장됨: {filepath.name}")

    def open_gallery(self):
        files = list_recordings(self.output_dir)
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("저장된 영상")
        dialog.resize(420, 420)
        vbox = QtWidgets.QVBoxLayout(dialog)
        list_widget = QtWidgets.QListWidget()
        for f in files:
            size_mb = f.stat().st_size / (1024 * 1024)
            list_widget.addItem(f"{f.name}  ({size_mb:.1f} MB)")
        if not files:
            list_widget.addItem("저장된 영상이 없습니다")
        vbox.addWidget(list_widget)
        close_btn = QtWidgets.QPushButton("닫기")
        close_btn.clicked.connect(dialog.accept)
        vbox.addWidget(close_btn)
        dialog.exec_()

    def update_status(self):
        if self.camera.recording:
            elapsed = format_duration(self.camera.elapsed_seconds())
            self.status_label.setText(f"녹화 중 · {elapsed}")
        check_dir = self.output_dir if self.output_dir.exists() else Path("/")
        free_gb = free_space_gb(check_dir)
        self.storage_label.setText(f"여유 공간: {free_gb:.1f} GB")

    def closeEvent(self, event):
        self.camera.stop()
        event.accept()


def main():
    app = QtWidgets.QApplication(sys.argv)
    try:
        window = MainWindow()
    except Exception as exc:
        QtWidgets.QMessageBox.critical(None, "카메라 오류", f"카메라를 초기화할 수 없습니다.\n{exc}")
        sys.exit(1)
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
