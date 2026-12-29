
import pygame
import math
import wave
import struct
import time

from pathlib import Path


SOUNDS_PATH = Path(__file__).resolve().parent / "sounds"

SOUNDS_PATH.mkdir(parents=True, exist_ok=True)

ALARM_PATH = SOUNDS_PATH / "alarm.wav"

ALARM_INTERVAL = 10
ALARM_VOLUME = 0.5


def generate_alarm_sound():

    sample_rate = 44100

    with wave.open(str(ALARM_PATH), "wb") as audio:

        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)

        for frequency in [660, 880, 660]:

            duration = 0.25
            sample_count = int(sample_rate * duration)

            for i in range(sample_count):

                envelope = min(
                    1.0,
                    i / 441,
                    (sample_count - 1 - i) / 441
                )

                value = int(
                    16000 * envelope *
                    math.sin(
                        2 * math.pi * frequency *
                        i / sample_rate
                    )
                )

                audio.writeframesraw(
                    struct.pack("<h", value)
                )

            silence = b"\x00\x00" * int(
                sample_rate * 0.15
            )

            audio.writeframesraw(silence)

    print("Alarm ses dosyasi olusturuldu.")


class AlarmManager:

    def __init__(self):

        if not ALARM_PATH.exists():
            generate_alarm_sound()

        if not pygame.mixer.get_init():
            pygame.mixer.init()

        self.sound = pygame.mixer.Sound(
            str(ALARM_PATH)
        )

        self.sound.set_volume(ALARM_VOLUME)

        self.channel = None
        self.enabled = True
        self.last_alarm_time = None

    def play_alarm(self):

        if not self.enabled:
            return

        self.channel = self.sound.play()

        self.last_alarm_time = time.monotonic()

        print("Sesli yardim alarmi caliyor.")

    def stop_alarm(self):

        if self.channel is not None:
            self.channel.stop()
            self.channel = None

        self.last_alarm_time = None

    def set_enabled(self, enabled):

        self.enabled = enabled

        if not enabled:
            self.stop_alarm()

    def update(self, waiting_calls):

        if not self.enabled or waiting_calls <= 0:

            self.stop_alarm()
            return

        current_time = time.monotonic()

        if (
            self.last_alarm_time is None
            or current_time - self.last_alarm_time
            >= ALARM_INTERVAL
        ):

            self.play_alarm()
 