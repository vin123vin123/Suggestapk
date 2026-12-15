import os
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.popup import Popup
from kivy.core.window import Window
from kivy.utils import platform

Window.clearcolor = (0.12, 0.12, 0.15, 1)


class ImageViewerApp(App):
    def build(self):
        self.images = []
        self.current_index = 0
        self.popup = None
        self.touch_start_x = 0

        # Request Android storage permissions safely on launch
        if platform == "android":
            try:
                from android.permissions import request_permissions, Permission
                perms = [Permission.READ_EXTERNAL_STORAGE]
                if hasattr(Permission, "READ_MEDIA_IMAGES"):
                    perms.append(Permission.READ_MEDIA_IMAGES)
                request_permissions(perms)
            except Exception:
                pass

        Window.bind(on_key_down=self.on_key_down)

        root = BoxLayout(orientation="vertical", padding=10, spacing=10)

        # Image display with touch swipe support
        self.img = Image(source="", allow_stretch=True, keep_ratio=True)
        self.img.bind(on_touch_down=self.on_img_touch_down)
        self.img.bind(on_touch_up=self.on_img_touch_up)
        root.add_widget(self.img)

        # Status label
        self.lbl = Label(
            text="No image loaded",
            size_hint_y=None,
            height=40,
            color=(1, 1, 1, 1),
        )
        root.add_widget(self.lbl)

        # Navigation buttons
        btn_row = BoxLayout(size_hint_y=None, height=55, spacing=10)

        btn_prev = Button(text="Previous")
        btn_prev.bind(on_press=self.prev_image)

        btn_open = Button(text="Open Folder")
        btn_open.bind(on_press=self.open_folder)

        btn_next = Button(text="Next")
        btn_next.bind(on_press=self.next_image)

        btn_row.add_widget(btn_prev)
        btn_row.add_widget(btn_open)
        btn_row.add_widget(btn_next)
        root.add_widget(btn_row)

        # Auto-load bundled sample images first, fallback to Download folder
        sample_dir = self.get_sample_folder()
        if os.path.exists(sample_dir):
            self.load_images_from_folder(sample_dir)
        else:
            self.load_images_from_folder(self.get_download_folder())

        return root

    # ---------- Folder paths ----------
    def get_sample_folder(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base_dir, "sample_images")

    def get_download_folder(self):
        android_dl = "/storage/emulated/0/Download"
        if os.path.exists(android_dl):
            return android_dl
        return os.path.join(os.path.expanduser("~"), "Download")

    # ---------- Touch swipe gestures ----------
    def on_img_touch_down(self, instance, touch):
        if instance.collide_point(*touch.pos):
            self.touch_start_x = touch.x

    def on_img_touch_up(self, instance, touch):
        if self.touch_start_x:
            dx = touch.x - self.touch_start_x
            self.touch_start_x = 0
            if dx < -50:
                self.next_image(None)
            elif dx > 50:
                self.prev_image(None)

    # ---------- Keyboard & volume buttons ----------
    def on_key_down(self, window, key, scancode, codepoint, modifier):
        if key == 27 and self.popup:
            self.popup.dismiss()
            self.popup = None
            return True

        if self.popup:
            return False

        # Right Arrow (275), Space (32), Volume Up (24), or 'd'
        if key in (275, 32, 24) or codepoint == "d":
            self.next_image(None)
            return True
        # Left Arrow (276), Volume Down (25), or 'a'
        elif key in (276, 25) or codepoint == "a":
            self.prev_image(None)
            return True
        elif codepoint == "o":
            self.open_folder(None)
            return True

        return False

    # ---------- Folder picker ----------
    def open_folder(self, instance):
        start_path = self.get_download_folder()
        if not os.path.exists(start_path):
            start_path = os.path.expanduser("~")

        content = BoxLayout(orientation="vertical", spacing=10)
        fc = FileChooserListView(
            path=start_path,
            filters=["*.png", "*.jpg", "*.jpeg", "*.gif", "*.bmp", "*.webp"],
        )

        btn_bar = BoxLayout(size_hint_y=None, height=50, spacing=10)
        btn_samples = Button(text="Samples")
        btn_select = Button(text="Select Folder")
        btn_bar.add_widget(btn_samples)
        btn_bar.add_widget(btn_select)

        content.add_widget(fc)
        content.add_widget(btn_bar)

        self.popup = Popup(
            title="Select Image or Folder",
            content=content,
            size_hint=(0.95, 0.9),
        )
        self.popup.bind(on_dismiss=lambda _: setattr(self, "popup", None))

        def do_select(instance):
            selected_file = None
            if fc.selection:
                path = fc.selection[0]
                if os.path.isdir(path):
                    folder = path
                else:
                    folder = os.path.dirname(path)
                    selected_file = path
            else:
                folder = fc.path

            self.load_images_from_folder(folder, start_file=selected_file)
            if self.popup:
                self.popup.dismiss()

        def load_samples(instance):
            sample_dir = self.get_sample_folder()
            if os.path.exists(sample_dir):
                self.load_images_from_folder(sample_dir)
            if self.popup:
                self.popup.dismiss()

        btn_select.bind(on_press=do_select)
        btn_samples.bind(on_press=load_samples)
        self.popup.open()

    # ---------- Load & display images ----------
    def load_images_from_folder(self, folder, start_file=None):
        exts = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp")
        try:
            self.images = sorted(
                [
                    os.path.join(folder, f)
                    for f in os.listdir(folder)
                    if f.lower().endswith(exts)
                ]
            )
        except Exception:
            self.lbl.text = "Cannot access folder (permission denied)"
            return

        if self.images:
            if start_file and start_file in self.images:
                self.current_index = self.images.index(start_file)
            else:
                self.current_index = 0
            self.show_image()
        else:
            self.lbl.text = "No images found in folder"
            self.img.source = ""

    def show_image(self):
        if 0 <= self.current_index < len(self.images):
            path = self.images[self.current_index]
            self.img.source = path
            self.img.reload()
            self.lbl.text = (
                f"{self.current_index + 1} / {len(self.images)} - "
                f"{os.path.basename(path)}"
            )
        else:
            self.lbl.text = "No image"

    def next_image(self, instance):
        if self.images:
            self.current_index = (self.current_index + 1) % len(self.images)
            self.show_image()

    def prev_image(self, instance):
        if self.images:
            self.current_index = (self.current_index - 1) % len(self.images)
            self.show_image()


if __name__ == "__main__":
    ImageViewerApp().run()
