import os
import shutil
import sqlite3
from collections import Counter
from PIL import Image as PILImage

from kivy.app import App
from kivy.utils import platform
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.scatter import Scatter
from kivy.uix.stencilview import StencilView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.popup import Popup
from kivy.core.window import Window

Window.clearcolor = (0.12, 0.12, 0.15, 1)

APP_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_DIR = os.path.join(APP_DIR, "sample_images")
BUNDLED_DB = os.path.join(APP_DIR, "images.db")


class ClippedScatter(Scatter):
    """Scatter widget that automatically keeps the image fitted when reset."""
    def on_size(self, *args):
        if self.children:
            self.children[0].size = self.size


class ImageViewerApp(App):
    def build(self):
        self.images = []
        self.current_index = 0
        self.color_info = {}
        self.db_path = self.init_writable_db()

        root = BoxLayout(orientation="vertical", padding=10, spacing=8)

        # Clipping container so zoomed image stays inside viewer area
        viewer_area = StencilView()

        # Scatter allows pinch-to-zoom, dragging when zoomed, and button zoom
        self.scatter = ClippedScatter(
            do_rotation=False,
            scale_min=0.5,
            scale_max=6.0,
            auto_bring_to_front=False
        )
        self.img = Image(source="", allow_stretch=True, keep_ratio=True)
        self.scatter.add_widget(self.img)
        viewer_area.add_widget(self.scatter)

        viewer_area.bind(size=self._update_scatter_size, pos=self._update_scatter_pos)
        root.add_widget(viewer_area)

        # File & Index status label
        self.lbl = Label(
            text="No image loaded",
            size_hint_y=None,
            height=28,
            color=(1, 1, 1, 1)
        )
        root.add_widget(self.lbl)

        # Color info label
        self.color_lbl = Label(
            text="Color Info: N/A",
            size_hint_y=None,
            height=35,
            color=(0.4, 0.85, 1, 1),
            bold=True
        )
        root.add_widget(self.color_lbl)

        # Row 1: Zoom controls & Exit button
        top_btn_row = BoxLayout(size_hint_y=None, height=48, spacing=6)

        btn_zoom_out = Button(text="Zoom -")
        btn_zoom_out.bind(on_press=self.zoom_out)

        btn_zoom_reset = Button(text="Reset 1x")
        btn_zoom_reset.bind(on_press=self.reset_zoom)

        btn_zoom_in = Button(text="Zoom +")
        btn_zoom_in.bind(on_press=self.zoom_in)

        btn_exit = Button(text="Exit", background_color=(0.85, 0.25, 0.25, 1))
        btn_exit.bind(on_press=self.exit_app)

        top_btn_row.add_widget(btn_zoom_out)
        top_btn_row.add_widget(btn_zoom_reset)
        top_btn_row.add_widget(btn_zoom_in)
        top_btn_row.add_widget(btn_exit)
        root.add_widget(top_btn_row)

        # Row 2: Navigation, Folder & DB Save buttons
        bottom_btn_row = BoxLayout(size_hint_y=None, height=52, spacing=6)

        btn_prev = Button(text="Prev")
        btn_prev.bind(on_press=self.prev_image)

        btn_samples = Button(text="Samples")
        btn_samples.bind(on_press=self.load_samples)

        btn_save = Button(text="Save Color", background_color=(0.2, 0.7, 0.4, 1))
        btn_save.bind(on_press=self.analyze_and_save_color)

        btn_open = Button(text="Folder")
        btn_open.bind(on_press=self.open_folder)

        btn_next = Button(text="Next")
        btn_next.bind(on_press=self.next_image)

        bottom_btn_row.add_widget(btn_prev)
        bottom_btn_row.add_widget(btn_samples)
        bottom_btn_row.add_widget(btn_save)
        bottom_btn_row.add_widget(btn_open)
        bottom_btn_row.add_widget(btn_next)
        root.add_widget(bottom_btn_row)

        self.load_db_colors()
        self.load_samples()

        return root

    def on_start(self):
        self.request_android_storage_permissions()

    def request_android_storage_permissions(self):
        if platform == "android":
            try:
                from android.permissions import request_permissions, Permission
                perms = [
                    Permission.READ_EXTERNAL_STORAGE,
                    Permission.WRITE_EXTERNAL_STORAGE,
                ]
                # Android 13+ (API 33+) granular media permission
                if hasattr(Permission, "READ_MEDIA_IMAGES"):
                    perms.append(Permission.READ_MEDIA_IMAGES)
                request_permissions(perms)
            except Exception as e:
                self.lbl.text = f"Perm Error: {e}"

    def _update_scatter_size(self, instance, value):
        self.scatter.size = value
        self.img.size = value

    def _update_scatter_pos(self, instance, value):
        self.scatter.pos = value

    # ---------- Zoom & Exit Controls ----------
    def zoom_in(self, instance):
        self.scatter.scale = min(self.scatter.scale * 1.25, 6.0)

    def zoom_out(self, instance):
        self.scatter.scale = max(self.scatter.scale / 1.25, 0.5)

    def reset_zoom(self, instance=None):
        self.scatter.scale = 1.0
        if self.scatter.parent:
            self.scatter.pos = self.scatter.parent.pos

    def exit_app(self, instance):
        App.get_running_app().stop()

    # ---------- Writable SQLite Setup ----------
    def init_writable_db(self):
        writable_path = os.path.join(self.user_data_dir, "images.db")
        if not os.path.exists(writable_path) and os.path.exists(BUNDLED_DB):
            shutil.copyfile(BUNDLED_DB, writable_path)

        conn = sqlite3.connect(writable_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS image_colors (
                filename TEXT PRIMARY KEY,
                hex_code TEXT,
                rgb TEXT,
                dominant_rgb TEXT
            )
        """)
        conn.commit()
        conn.close()
        return writable_path

    def load_db_colors(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()

            for (table_name,) in tables:
                cursor.execute(f"SELECT * FROM {table_name}")
                for row in cursor.fetchall():
                    if len(row) >= 2:
                        fname = os.path.basename(str(row[0]))
                        details = " | ".join(str(x) for x in row[1:] if x is not None)
                        self.color_info[fname] = details
            conn.close()
        except Exception as e:
            self.color_lbl.text = f"DB Read Error: {e}"

    # ---------- Color Analysis & DB Save ----------
    def analyze_and_save_color(self, instance):
        if not self.images:
            return

        path = self.images[self.current_index]
        filename = os.path.basename(path)

        try:
            with PILImage.open(path) as im:
                rgb_im = im.convert("RGB").resize((100, 100))
                pixels = list(rgb_im.getdata())

            num_pixels = len(pixels)
            avg_r = sum(p[0] for p in pixels) // num_pixels
            avg_g = sum(p[1] for p in pixels) // num_pixels
            avg_b = sum(p[2] for p in pixels) // num_pixels
            hex_code = f"#{avg_r:02X}{avg_g:02X}{avg_b:02X}"
            rgb_str = f"Avg RGB({avg_r},{avg_g},{avg_b})"

            most_common = Counter(pixels).most_common(1)[0][0]
            dom_str = f"Dom RGB{most_common}"

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO image_colors (filename, hex_code, rgb, dominant_rgb)
                VALUES (?, ?, ?, ?)
            """, (filename, hex_code, rgb_str, dom_str))
            conn.commit()
            conn.close()

            summary = f"{hex_code} | {rgb_str} | {dom_str}"
            self.color_info[filename] = summary
            self.color_lbl.text = f"Saved: {summary}"

        except Exception as e:
            self.color_lbl.text = f"Analyze Error: {e}"

    # ---------- Sample & Folder Loaders ----------
    def load_samples(self, instance=None):
        if os.path.exists(SAMPLE_DIR):
            self.load_images_from_folder(SAMPLE_DIR)
        else:
            self.lbl.text = "sample_images folder not found"

    def open_folder(self, instance):
        self.request_android_storage_permissions()
        start_path = "/storage/emulated/0" if os.path.exists("/storage/emulated/0") else os.path.expanduser("~")
        content = BoxLayout(orientation="vertical", spacing=10)
        fc = FileChooserListView(
            path=start_path,
            filters=[
                "*.png", "*.PNG",
                "*.jpg", "*.JPG",
                "*.jpeg", "*.JPEG",
                "*.gif", "*.GIF",
                "*.bmp", "*.BMP",
                "*.webp", "*.WEBP",
            ],
        )
        btn_select = Button(text="Select Folder / Image", size_hint_y=None, height=50)
        content.add_widget(fc)
        content.add_widget(btn_select)

        popup = Popup(title="Select Image Folder", content=content, size_hint=(0.95, 0.9))

        def do_select(btn_instance):
            target = fc.selection[0] if fc.selection else fc.path
            folder = target if os.path.isdir(target) else os.path.dirname(target)
            self.load_images_from_folder(folder)
            popup.dismiss()

        btn_select.bind(on_press=do_select)
        popup.open()

    def load_images_from_folder(self, folder):
        exts = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp")
        try:
            self.images = sorted(
[os.path.join(folder, f) for f in os.listdir(folder)
            if f.lower().endswith(exts)]
)
        except PermissionError:
        	self.lbl.text = "Permission denied: allow Photos/Storage in Settings"
        	return
        	self.current_index = 0
        if self.images:
            self.show_image()
        else:
            self.lbl.text = "No images found"
            self.color_lbl.text = "Color Info: N/A"
            self.img.source = ""

    def show_image(self):
        if 0 <= self.current_index < len(self.images):
            self.reset_zoom()  # Reset zoom level when switching images
            path = self.images[self.current_index]
            filename = os.path.basename(path)
            self.img.source = path
            self.img.reload()
            self.lbl.text = f"{self.current_index + 1} / {len(self.images)} - {filename}"

            info = self.color_info.get(filename, "Tap 'Save Color' to analyze")
            self.color_lbl.text = f"Color Info: {info}"
# ---------- Navigation ----------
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

