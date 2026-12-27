
import cv2
import time
import imageio.v2 as imageio

from collections import deque
from pathlib import Path


RECORDINGS_PATH = (
    Path(__file__).resolve().parent / "recordings"
)

RECORDINGS_PATH.mkdir(parents=True, exist_ok=True)

PRE_RECORD_SECONDS = 5
POST_RECORD_SECONDS = 5
FPS = 15


class VideoManager:

    def __init__(self):

        self.buffer = deque()
        self.recording = False
        self.frames = []
        self.record_start = None
        self.call_id = None
        self.last_frame_time = 0

    def add_frame(self, frame):

        now = time.monotonic()

        # Saniyede en fazla 15 kare al
        if now - self.last_frame_time < 1 / FPS:
            return

        self.last_frame_time = now

        # Bellek kullanimini azalt
        frame = cv2.resize(frame, (640, 480))

        # Son 5 saniyeyi bellekte tut
        self.buffer.append((now, frame.copy()))

        while (
            self.buffer
            and now - self.buffer[0][0] > PRE_RECORD_SECONDS
        ):
            self.buffer.popleft()

        # Cagri sonrasi goruntuleri kaydet
        if self.recording:

            self.frames.append(frame.copy())

            if now - self.record_start >= POST_RECORD_SECONDS:
                self.save_video()

    def start_recording(self, call_id):

        if self.recording:
            return False

        self.call_id = call_id

        self.frames = [
            frame.copy()
            for _, frame in self.buffer
        ]

        self.record_start = time.monotonic()
        self.recording = True

        print(f"Video kaydi baslatildi: {call_id}")

        return True

    def save_video(self):

        if not self.frames:
            self.recording = False
            return None

        video_path = RECORDINGS_PATH / f"{self.call_id}.mp4"

        temp_path = RECORDINGS_PATH / f"{self.call_id}.tmp.mp4"

        try:

            with imageio.get_writer(
                str(temp_path),
                fps=FPS,
                codec="libx264",
                pixelformat="yuv420p"
            ) as writer:

                for frame in self.frames:

                    rgb = cv2.cvtColor(
                        frame,
                        cv2.COLOR_BGR2RGB
                    )

                    writer.append_data(rgb)

            temp_path.replace(video_path)

            print(f"Video kaydedildi: {video_path}")

            return video_path

        except Exception as error:

            print(f"Video kayit hatasi: {error}")
            temp_path.unlink(missing_ok=True)

            return None

        finally:

            self.recording = False
            self.frames = []
            self.call_id = None
            self.record_start = None
