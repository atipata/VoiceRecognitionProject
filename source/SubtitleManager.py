import time
import threading
import queue
import OverlaySubtitleManager


import keyboard


class SubtitleManager:
    def __init__(self):
        self.overlay = OverlaySubtitleManager.OverlaySubtitle()
        self.subtitle_queue = queue.Queue()
        self.running = True
        self._setup_keyboard()

    
    def _setup_keyboard(self):
        keyboard.add_hotkey("x", lambda: self.push("test put x", 2))
        keyboard.add_hotkey("z", lambda: self.push("you pressed Z", 2))

    # ----------------------------
    # Public API
    # ----------------------------
    def push(self, text, duration=2):
        """Add subtitle to queue"""
        self.subtitle_queue.put((text, duration))

    def clear(self):
        """Clear current subtitle immediately"""
        self.overlay.clear_text()

    def stop(self):
        """Stop queue system"""
        self.running = False
        self.overlay.close()

    # ----------------------------
    # Worker Thread
    # ----------------------------
    def _queue_worker(self):
        while self.running:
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
    def start(self):
        # Start worker thread
        threading.Thread(
            target=self._queue_worker,
            daemon=True
        ).start()

        # Overlay MUST run in main thread
        self.overlay.start()


# ============================================
# Example Usage
# ============================================
if __name__ == "__main__":
    mgr = SubtitleManager()

    def demo():
        time.sleep(1)

        mgr.push("Hello world", 2)
        mgr.push("สวัสดีค่ะ", 3)
        mgr.push("Netflix-style queue working!", 2)
        mgr.push("Last line ", 2)

    threading.Thread(target=demo, daemon=True).start()

    mgr.start()


# class SubtitleManager:
#     def __init__(self, overlay=OverlaySubtitleManager.OverlaySubtitle):
#         self.overlay = overlay

#     def show(self, text ):
#         """Send subtitle to overlay"""
#         self.overlay.set_text(text)
#     def clear_text(self):
#         self.overlay.set_text(" ")
#     def demo_sequence(self):
#         """Example script"""

#         self.show("Hello world!")
#         time.sleep(3)

#         self.show("this is test \n สวัสดีค่ะ")
#         time.sleep(4)

#         self.show("Overlay subtitle system working!")

#         time.sleep(2)
#         self.clear_text()

# if __name__ == "__main__":
#     overlay = OverlaySubtitleManager.OverlaySubtitle()

#     manager = SubtitleManager(overlay)

#     # Logic thread (subtitle updates)
#     threading.Thread(                                     ######################
#         target=manager.demo_sequence,
#         daemon=True
#     ).start()

#     # Overlay MUST run in main thread
#     overlay.start()

