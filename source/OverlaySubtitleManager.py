import win32api, win32con, win32gui, win32ui


class OverlaySubtitle:
    def __init__(
        self,
        text="",
        font="Roboto",
        font_size=40,
        border_thickness=2,
        bottom_margin=200,
        update_interval=2
    ):
        self.text = text
        self.font = font
        self.font_size = font_size
        self.border_thickness = border_thickness
        self.bottom_margin = bottom_margin

        self.hInstance = win32api.GetModuleHandle()
        self.className = "OverlaySubtitleClass"

        self.hWindow = None

        self.update_interval = update_interval
        self.counter = 0
        self.hotkey_registered=False

    # Start overlay window

    def start(self):
        self._register_window_class()
        self._create_window()
        self._register_hotkey()

        win32gui.PumpMessages()

    # def set_text(self, new_text: str):
    #     """Set subtitle text instantly"""
    #     self.text = new_text
    #     self.redraw()

    def clear_text(self):
        """Remove subtitle text"""
        self.text = ""
        self.redraw()

    def redraw(self):
        """Force overlay repaint"""
        if self.hWindow:
            win32gui.InvalidateRect(self.hWindow, None, True)

    def close(self):
        """Close overlay window"""
        if self.hWindow:
            # win32gui.DestroyWindow(self.hWindow)
            win32gui.PostMessage(self.hWindow, win32con.WM_CLOSE, 0, 0)


    # Register window class

    def _register_window_class(self):
        wndClass = win32gui.WNDCLASS()
        wndClass.lpfnWndProc = self._wndProc
        wndClass.hInstance = self.hInstance
        wndClass.hCursor = win32gui.LoadCursor(None, win32con.IDC_ARROW)
        wndClass.hbrBackground = win32gui.GetStockObject(win32con.WHITE_BRUSH)
        wndClass.lpszClassName = self.className

        try:
            win32gui.RegisterClass(wndClass)
        except:
            pass  # already registered


    # Create transparent overlay window

    def _create_window(self):
        exStyle = (
            # win32con.WS_EX_COMPOSITED |
            win32con.WS_EX_LAYERED |
            win32con.WS_EX_NOACTIVATE |
            win32con.WS_EX_TOPMOST |
            win32con.WS_EX_TRANSPARENT
        )

        style = win32con.WS_POPUP | win32con.WS_VISIBLE

        screenW = win32api.GetSystemMetrics(win32con.SM_CXSCREEN)
        screenH = win32api.GetSystemMetrics(win32con.SM_CYSCREEN)

        self.hWindow = win32gui.CreateWindowEx(
            exStyle,
            self.className,
            None,
            style,
            0, 0,
            screenW, screenH,
            None, None,
            self.hInstance,
            None
        )

        # Transparent background = white colorkey
        win32gui.SetLayeredWindowAttributes(
            self.hWindow,
            0x00ffffff,
            255,
            win32con.LWA_COLORKEY | win32con.LWA_ALPHA
        )

        win32gui.SetWindowPos(
            self.hWindow,
            win32con.HWND_TOPMOST,
            0, 0, 0, 0,
            win32con.SWP_NOACTIVATE |
            win32con.SWP_NOMOVE |
            win32con.SWP_NOSIZE |
            win32con.SWP_SHOWWINDOW
        )



    # Register ESC global hotkey

    def _register_hotkey(self):
        if self.hotkey_registered:
            win32gui.RegisterHotKey(self.hWindow,1,0,win32con.VK_ESCAPE)
        return


    # Draw outlined subtitle text

    def _draw_outline_text(self, hdc, rect):
        win32gui.SetBkMode(hdc, win32con.TRANSPARENT)

        t = self.border_thickness
        offsets = [
            (-t, 0), (t, 0),
            (0, -t), (0, t),
            (-t, -t), (t, t),
            (-t, t), (t, -t)
        ]

        # Outline black
        win32gui.SetTextColor(hdc, 0x00000000)
        for dx, dy in offsets:
            r = (rect[0] + dx, rect[1] + dy, rect[2] + dx, rect[3] + dy)
            win32gui.DrawText(
                hdc, self.text, -1, r,
                win32con.DT_CENTER |
                win32con.DT_NOCLIP |
                win32con.DT_WORDBREAK |
                win32con.DT_BOTTOM
            )

        # Main white text
        win32gui.SetTextColor(hdc, 0x00fefefe)
        win32gui.DrawText(
            hdc, self.text, -1, rect,
            win32con.DT_CENTER |
            win32con.DT_NOCLIP |
            win32con.DT_WORDBREAK |
            win32con.DT_BOTTOM
        )


    # Window procedure

    def _wndProc(self, hWnd, message, wParam, lParam):

        # ESC closes overlay
        if message == win32con.WM_HOTKEY:
            self.close()
            return 0

        # Paint event
        if message == win32con.WM_PAINT:
            hdc, ps = win32gui.BeginPaint(hWnd)

            dpiScale = win32ui.GetDeviceCaps(hdc, win32con.LOGPIXELSX) / 96.0

            lf = win32gui.LOGFONT()
            lf.lfFaceName = self.font
            lf.lfHeight = int(self.font_size * dpiScale)

            hf = win32gui.CreateFontIndirect(lf)
            win32gui.SelectObject(hdc, hf)

            screenW = win32api.GetSystemMetrics(win32con.SM_CXSCREEN)
            screenH = win32api.GetSystemMetrics(win32con.SM_CYSCREEN)

            # Bottom center subtitle zone
            rect = (0, screenH - self.bottom_margin, screenW, screenH)

            self._draw_outline_text(hdc, rect)

            win32gui.EndPaint(hWnd, ps)
            win32gui.DeleteObject(hf)
            return 0

        # Destroy cleanup
        if message == win32con.WM_DESTROY:
            if self.hotkey_registered:
                try:
                    win32gui.UnregisterHotKey(hWnd, 1)
                except:
                    pass
            win32gui.PostQuitMessage(0)
            return 0
        

        return win32gui.DefWindowProc(hWnd, message, wParam, lParam)


    # Change text dynamically

    def set_text(self, new_text):
        self.text = new_text
        # force redraw
        win32gui.InvalidateRect(self.hWindow, None, True)


import threading
import time




if __name__ == "__main__":
    overlay = OverlaySubtitle()
    threading.Thread(target=overlay.start, daemon=True).start()

    time.sleep(1)

    overlay.set_text("Hello world!\nสวัสดีค่ะ")

    time.sleep(3)

    overlay.set_text("New subtitle text!")

    time.sleep(2)

    overlay.clear_text()  

    time.sleep(2)

    overlay.set_text("Bye 👋")

    time.sleep(2)

    overlay.close()
    # overlay.set_text("hello?\nนี่คือ ซับไตเติ้ลoverlay",3)

