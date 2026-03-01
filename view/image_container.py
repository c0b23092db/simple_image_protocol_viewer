"""
画像表示コンテナウィジェット

機能:
- Image Protocol での画像表示
- アスペクト比維持（fit-to-window）
- rich-pixelsによるピクセル表示
- ズーム・パン（将来実装）
"""

from pathlib import Path
import hashlib
import tempfile
from textual.containers import VerticalScroll
from textual.app import ComposeResult
from textual.widgets import Static
from textual_image.widget import Image
from PIL import Image as PILImage


class PixelDisplay(Static):
    """rich-pixelsを使用したピクセル表示ウィジェット"""

    def __init__(self, image_path: Path, width: int = 80, height: int = 30):
        super().__init__()
        self.image_path = image_path
        self.display_width = width
        self.display_height = height
        self._update_pixel_display()

    def _update_pixel_display(self) -> None:
        """ピクセル表示を更新"""
        try:
            from rich_pixels import Pixels

            # PILで画像を読み込み、リサイズ
            img = PILImage.open(self.image_path)
            img.thumbnail(
                (self.display_width * 2, self.display_height * 2),
                PILImage.Resampling.LANCZOS,
            )

            # Rich Pixelsで表示
            pixels = Pixels.from_image(img)
            self.update(pixels)
        except Exception as e:
            self.update(f"ピクセル表示エラー: {str(e)}")


class ImageContainer(VerticalScroll):
    """画像表示専用コンテナ"""

    DEFAULT_CSS = """
    ImageContainer {
        align: center middle;
        overflow: auto;
    }

    #image-view {
        width: auto;
        height: auto;
        max-width: 100%;
        max-height: 100%;
    }

    #pixel-view {
        width: auto;
        height: auto;
    }
    """

    def __init__(self):
        super().__init__()
        self.image_widget = Image(id="image-view")
        self.pixel_widget: PixelDisplay | None = None
        self.current_path: Path | None = None
        self.zoom_level: float = 1.0
        self.zoom_step: float = 0.1
        self.zoom_min: float = 0.1
        self.zoom_max: float = 5.0
        self.is_pixel_display: bool = False
        self._zoom_cache_dir = Path(tempfile.gettempdir()) / "simple_image_protocol_viewer_zoom"
        self._zoom_cache_dir.mkdir(parents=True, exist_ok=True)

    def compose(self) -> ComposeResult:
        yield self.image_widget

    def load_image(self, path: Path) -> bool:
        """
        画像を読み込んで表示

        Returns:
            成功時True、失敗時False
        """
        if not path or not path.exists():
            return False

        try:
            if self.current_path != path:
                self.zoom_level = 1.0
            self.current_path = path

            # 現在のモードに応じて表示方式を切り替え
            if self.is_pixel_display:
                self._show_pixel_display()
            else:
                self._show_normal_display()

            return True
        except Exception:
            return False

    def _show_normal_display(self) -> None:
        """通常表示（Image Protocol）で表示"""
        if not self.current_path:
            return

        # ピクセル表示ウィジェットを削除
        if self.pixel_widget and self.pixel_widget.id == "pixel-view":
            self.remove_children()
            self.pixel_widget = None

        # 画像ウィジェットを再追加
        if self.image_widget not in self.children:
            self.image_widget = Image(id="image-view")
            self.mount(self.image_widget)

        if self.zoom_level == 1.0:
            self.image_widget.image = str(self.current_path)
            return

        zoomed_image_path = self._build_zoomed_image_path(self.current_path, self.zoom_level)
        self.image_widget.image = str(zoomed_image_path)

    def _build_zoomed_image_path(self, path: Path, zoom_level: float) -> Path:
        """Pillowでリサイズした一時画像を生成してパスを返す"""
        digest = hashlib.sha1(str(path).encode("utf-8")).hexdigest()[:12]
        zoom_tag = f"{zoom_level:.2f}".replace(".", "_")
        target = self._zoom_cache_dir / f"{digest}_z{zoom_tag}.png"

        if target.exists():
            return target

        with PILImage.open(path) as src:
            new_width = max(1, int(src.width * zoom_level))
            new_height = max(1, int(src.height * zoom_level))
            resized = src.resize((new_width, new_height), PILImage.Resampling.LANCZOS)
            resized.save(target, format="PNG")

        return target

    def _show_pixel_display(self) -> None:
        """ピクセル表示で表示"""
        if not self.current_path:
            return

        # 画像ウィジェットを削除
        self.remove_children()

        # ピクセル表示ウィジェットを作成・追加
        self.pixel_widget = PixelDisplay(
            self.current_path, width=80, height=30
        )
        self.pixel_widget.id = "pixel-view"
        self.mount(self.pixel_widget)

    def toggle_pixel_display(self) -> bool:
        """
        ピクセル表示モードをトグル

        Returns:
            トグル後のモード（True: ピクセル表示, False: 通常表示）
        """
        self.is_pixel_display = not self.is_pixel_display

        if self.current_path:
            self.load_image(self.current_path)

        return self.is_pixel_display

    def reload_current(self) -> None:
        """現在の画像を再描画（リフレッシュ用）"""
        if self.current_path:
            self.load_image(self.current_path)

    def zoom_in(self) -> float:
        """ズームインして表示を更新"""
        if not self.current_path:
            return self.zoom_level

        self.zoom_level = min(self.zoom_max, round(self.zoom_level + self.zoom_step, 2))
        self._refresh_current_mode()
        return self.zoom_level

    def zoom_out(self) -> float:
        """ズームアウトして表示を更新"""
        if not self.current_path:
            return self.zoom_level

        self.zoom_level = max(self.zoom_min, round(self.zoom_level - self.zoom_step, 2))
        self._refresh_current_mode()
        return self.zoom_level

    def zoom_reset(self) -> float:
        """ズームを1.0に戻して表示を更新"""
        if not self.current_path:
            return self.zoom_level

        self.zoom_level = 1.0
        self._refresh_current_mode()
        return self.zoom_level

    def _refresh_current_mode(self) -> None:
        """現在モードで再描画"""
        if self.is_pixel_display:
            self._show_pixel_display()
        else:
            self._show_normal_display()

    def clear(self) -> None:
        """画像表示をクリア"""
        self.current_path = None
        self.remove_children()
        self.is_pixel_display = False
