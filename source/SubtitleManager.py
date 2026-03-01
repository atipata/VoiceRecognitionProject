import time
import threading
import queue
import OverlaySubtitleManager
import VoskLoopback
# import ArgosTranslator
import MarianTranslator
from pystray import Icon, Menu, MenuItem
from PIL import Image
# import keyboard


class SubtitleManager:
    def __init__(self,translated=False):
        self.overlay = OverlaySubtitleManager.OverlaySubtitle()
        self.subtitle_queue = queue.Queue(maxsize=10)
        self.running = True
        self.translated=translated
        self.result_text=""
        self.pause_event = threading.Event()
        self.pause_event.set()  #(not paused)
        self.vosk = VoskLoopback.VoskSystemAudio("model/vosk/vosk-model-ja-0.22")
        self.translator = MarianTranslator.MarianTranslator()
        # self.use_marian=True
        # if self.use_marian:
        #     self.translator = MarianTranslator.MarianTranslator()
        # else:
        #     self.translator = ArgosTranslator.ArgosTranslator("ja", "en")
        self.vosk.start()
        self._setup_keyboard()

    
    def _setup_keyboard(self):
        # keyboard.add_hotkey("x", lambda: self.push("test put x", 2))
        # keyboard.add_hotkey("z", lambda: self.push("you pressed Z", 2))
        # keyboard.add_hotkey("space", self.toggle_pause)
        return
    
    # ----------------------------
    # Public API
    def push(self, text, duration=2):
        """Add subtitle to queue"""
        if(self.translated):
            translated_text = self.translator.translate(text)
            MAX_WORDS,MAX_LEN=15,200
            words = translated_text.split()
            if len(words) > MAX_WORDS or len(translated_text)>MAX_LEN:
                self.result_text=text
            else:
                self.result_text=text+'\n'+translated_text
        else:
            self.result_text=text

        self.subtitle_queue.put((self.result_text, duration))

    def clear(self):
        """Clear current subtitle immediately"""
        self.overlay.clear_text()

    

    def toggle_pause(self):
        if self.pause_event.is_set():
            print("Paused")
            self.pause_event.clear()
        else:
            print("Resumed")
            self.pause_event.set()
    
    def toggle_translate(self):
        if self.translated:
            print("Not translated")
            self.translated=False
        else:
            print("Translated")
            self.translated=True
    
    
    # ----------------------------
    # System Tray
    def _create_tray(self):
        image = Image.open("image/subtitle_icon.ico")  

        self.tray_icon = Icon(
            "SubtitleApp",
            image,
            "Subtitle Manager",
            menu=Menu(
                MenuItem("Pause", self._tray_toggle_pause,
                         checked=lambda item: not self.pause_event.is_set()),
                MenuItem("Translate", self._tray_toggle_translated,
                         checked=lambda item: self.translated),
                MenuItem("Quit", self._tray_quit)
            )
        )

        threading.Thread(
            target=self.tray_icon.run,
            daemon=True
        ).start()

    def _tray_toggle_pause(self, icon, item):
        self.toggle_pause()

    def _tray_quit(self, icon, item):
        self.stop()
        icon.stop()
    
    def _tray_toggle_translated(self,icon,item):
        self.toggle_translate()

    # ----------------------------
    # Worker Thread
    def _queue_worker(self):
        while self.running:
            self.pause_event.wait()
            try:
                text, duration = self.subtitle_queue.get(timeout=0.1)

                self.overlay.set_text(text)
                start = time.time()
                while time.time() - start < duration:
                    if not self.pause_event.is_set():
                        break
                    time.sleep(0.1)
                self.overlay.clear_text()

            except queue.Empty:
                continue

    # ----------------------------
    # Start System
    def _vosk_loop(self):
        while self.running:
            self.pause_event.wait()

            text = self.vosk.listen_once()
            if text:
                chars_per_second = 5  
                duration = max(2, min(4, len(text) / chars_per_second))
                self.push(text, duration)
                
    def start(self):
        # system tray
        self._create_tray()
        # subtitle queue worker
        threading.Thread(
            target=self._queue_worker,
            daemon=True
        ).start()

        # vosk listener worker
        threading.Thread(
            target=self._vosk_loop,
            daemon=True
        ).start()

        # overlay MUST run in main thread
        self.overlay.start()

    def stop(self):
        self.running = False
        self.vosk.stop()
        self.pause_event.set()
        self.overlay.close()


# ============================================
# Example Usage
# ============================================
if __name__ == "__main__":
    mgr = SubtitleManager(translated=False)
    mgr.start()
    