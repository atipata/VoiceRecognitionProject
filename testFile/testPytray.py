from pystray import Icon, Menu, MenuItem
from PIL import Image
import sys


class TrayApp:
    def __init__(self, icon_path="image/subtitle_icon.ico"):
        image = Image.open(icon_path)  

        self.icon = Icon(
            "MyApp",
            image,
            "Subtitle App",
            menu=Menu(
                MenuItem("Show", self.show_app),
                MenuItem("Quit", self.quit_app)
            )
        )

    def show_app(self, icon, item):
        print("Show clicked")

    def quit_app(self, icon, item):
        icon.stop()
        sys.exit()

    def run(self):
        self.icon.run()


if __name__ == "__main__":
    TrayApp("image/subtitle_icon.ico").run()