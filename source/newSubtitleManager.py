import threading
import queue
import time
from dataclasses import dataclass

import OverlaySubtitleManager
import VoskManager
import MarianTranslator
from pystray import Icon, Menu, MenuItem
from PIL import Image


# ==============================
# Data Model
# ==============================

@dataclass
class SubtitleItem:
    original: str
    translated: str | None
    duration: float


# ==============================
# Workers
# ==============================

class AudioWorker(threading.Thread):
    def __init__(self, controller):
        super().__init__(daemon=True)
        self.controller = controller

    def run(self):
        while self.controller.running:
            self.controller.pause_event.wait()
            text = self.controller.vosk.listen_once()
            if text:
                self.controller.audio_queue.put(text)


class TranslationWorker(threading.Thread):
    def __init__(self, controller):
        super().__init__(daemon=True)
        self.controller = controller

    def run(self):
        while self.controller.running:
            try:
                text = self.controller.audio_queue.get(timeout=0.1)
            except queue.Empty:
                continue

            translated = None

            if self.controller.translated:
                translated = self.controller.translator.translate(text)

            duration = max(2, min(4, len(text) / 5))

            item = SubtitleItem(text, translated, duration)
            self.controller.display_queue.put(item)


class DisplayWorker(threading.Thread):
    def __init__(self, controller):
        super().__init__(daemon=True)
        self.controller = controller

    def run(self):
        while self.controller.running:
            self.controller.pause_event.wait()
            try:
                item = self.controller.display_queue.get(timeout=0.1)
            except queue.Empty:
                continue

            if item.translated:
                text = f"{item.original}\n{item.translated}"
            else:
                text = item.original

            self.controller.overlay.set_text(text)

            start = time.time()
            while time.time() - start < item.duration:
                if not self.controller.pause_event.is_set():
                    break
                time.sleep(0.1)

            self.controller.overlay.clear_text()


# ==============================
# Controller
# ==============================

class SubtitleController:
    def __init__(self, translated=False):

        self.running = True
        self.translated = translated
        self.pause_event = threading.Event()
        self.pause_event.set()

        self.overlay = OverlaySubtitleManager.OverlaySubtitle()
        self.vosk = VoskManager.VoskMicRecognizer("model/vosk/vosk-model-ja-0.22")
        self.translator = MarianTranslator.MarianTranslator()

        self.audio_queue = queue.Queue(maxsize=20)
        self.display_queue = queue.Queue(maxsize=20)

        self._create_tray()

    # ----------------------
    # Tray
    # ----------------------

    def _create_tray(self):
        image = Image.open("image/subtitle_icon.ico")

        self.tray_icon = Icon(
            "SubtitleApp",
            image,
            "Subtitle Manager",
            menu=Menu(
                MenuItem("Pause",
                         self._toggle_pause,
                         checked=lambda item: not self.pause_event.is_set()),
                MenuItem("Translate",
                         self._toggle_translate,
                         checked=lambda item: self.translated),
                MenuItem("Quit", self._quit)
            )
        )

        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def _toggle_pause(self, icon, item):
        if self.pause_event.is_set():
            self.pause_event.clear()
        else:
            self.pause_event.set()
        self.tray_icon.update_menu()

    def _toggle_translate(self, icon, item):
        self.translated = not self.translated
        self.tray_icon.update_menu()

    def _quit(self, icon, item):
        self.stop()
        icon.stop()

    # ----------------------
    # Lifecycle
    # ----------------------

    def start(self):

        self.vosk.start()

        AudioWorker(self).start()
        TranslationWorker(self).start()
        DisplayWorker(self).start()

        self.overlay.start()

    def stop(self):
        self.running = False
        self.pause_event.set()
        self.vosk.stop()
        self.overlay.close()


# ==============================
# Entry
# ==============================

if __name__ == "__main__":
    app = SubtitleController(translated=True)
    app.start()