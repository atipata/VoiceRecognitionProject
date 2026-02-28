import time
import threading
import queue
import OverlaySubtitleManager
import VoskManager
import ArgosTranslator
import MarianTranslator
import keyboard


class SubtitleManager:
    def __init__(self,translated=False):
        self.overlay = OverlaySubtitleManager.OverlaySubtitle()
        self.subtitle_queue = queue.Queue()
        self.running = True
        self.translated=translated
        self.result_text=""
        self.pause_event = threading.Event()
        self.pause_event.set()  #(not paused)
        self.vosk = VoskManager.VoskMicRecognizer("model/vosk/vosk-model-ja-0.22")
        self.translator = ArgosTranslator.ArgosTranslator("ja", "en")
        self.translator = MarianTranslator.MarianTranslator()
        self.vosk.start()
 
        self._setup_keyboard()

    
    def _setup_keyboard(self):
        # keyboard.add_hotkey("x", lambda: self.push("test put x", 2))
        # keyboard.add_hotkey("z", lambda: self.push("you pressed Z", 2))
        # keyboard.add_hotkey("space", self.toggle_pause)
        return

    # Public API
    def push(self, text, duration=2):
        """Add subtitle to queue"""
        if(self.translated):
            translated_text = self.translator.translate(text)
            MAX_WORDS=15
            words = translated_text.split()
            if len(words) > MAX_WORDS or len(translated_text)>100:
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
    
    

    # Worker Thread
    def _queue_worker(self):
        while self.running:
            self.pause_event.wait()
            try:
                text, duration = self.subtitle_queue.get(timeout=0.1)

                self.overlay.set_text(text)
                time.sleep(duration)
                self.overlay.clear_text()

            except queue.Empty:
                continue

    # ----------------------------
    # Start System
    # ----------------------------
    def _vosk_loop(self):
        while self.running:
            self.pause_event.wait()

            text = self.vosk.listen_once()
            if text:
                chars_per_second = 5  
                duration = max(2, min(4, len(text) / chars_per_second))
                self.push(text, duration)
                
    def start(self):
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
        self.overlay.close()


# ============================================
# Example Usage
# ============================================
if __name__ == "__main__":
    mgr = SubtitleManager(translated=True)
    mgr.start()
    