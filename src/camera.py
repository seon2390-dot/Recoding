"""Camera controller wrapping Picamera2 for preview, video and photo capture."""
import time
from pathlib import Path

from libcamera import Transform
from picamera2 import Picamera2
from picamera2.encoders import H264Encoder
from picamera2.outputs import FfmpegOutput


class CameraController:
    def __init__(self, config: dict):
        self.config = config
        self.picam2 = Picamera2()
        self._encoder = None
        self.recording = False
        self._record_start_time = None

        video_size = tuple(config["video_resolution"])
        preview_size = tuple(config["preview_resolution"])

        video_config = self.picam2.create_video_configuration(
            main={"size": video_size},
            lores={"size": preview_size},
            display="lores",
            transform=Transform(
                hflip=config.get("flip_horizontal", False),
                vflip=config.get("flip_vertical", False),
            ),
        )
        self.picam2.configure(video_config)

    def start(self):
        self.picam2.start()

    def stop(self):
        if self.recording:
            self.stop_recording()
        self.picam2.stop()

    def start_recording(self, output_dir: Path) -> Path:
        if self.recording:
            raise RuntimeError("이미 녹화 중입니다")
        output_dir.mkdir(parents=True, exist_ok=True)
        filepath = output_dir / time.strftime("video_%Y%m%d_%H%M%S.mp4")

        self._encoder = H264Encoder(bitrate=self.config.get("bitrate", 10000000))
        self.picam2.start_encoder(self._encoder, FfmpegOutput(str(filepath)))
        self.recording = True
        self._record_start_time = time.time()
        return filepath

    def stop_recording(self):
        if not self.recording:
            return
        self.picam2.stop_encoder()
        self.recording = False
        self._record_start_time = None

    def elapsed_seconds(self) -> float:
        if not self.recording or self._record_start_time is None:
            return 0.0
        return time.time() - self._record_start_time

    def capture_photo(self, output_dir: Path) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        filepath = output_dir / time.strftime("photo_%Y%m%d_%H%M%S.jpg")
        self.picam2.capture_file(str(filepath))
        return filepath
