"""
Simple Image Protocol Viewer - メインエントリーポイント

アプリケーション統括:
- イベント処理
- core と view の連携
- キーバインディング
"""

import os
import subprocess
from pathlib import Path
from typing import Any
from textual.app import App, ComposeResult
from textual.events import Key
from textual.widgets import Tree

from core import ImageManager, ImageCache, ConfigManager
from view import ImageContainer, FilePanel, StatusBar


class SimpleImageViewer(App):
    """Simple Image Protocol Viewer アプリケーション"""

    CSS = """
    Screen {
        layout: horizontal;
    }

    FilePanel {
        width: 1fr;
        max-width: 30%;
        dock: left;
    }

    ImageContainer {
        width: 2fr;
        height: 1fr;
    }

    StatusBar {
        dock: bottom;
        height: 1;
    }
    """

    def __init__(self):
        super().__init__()
        self.config = ConfigManager()
        self.image_manager = ImageManager(Path.cwd())
        self.image_cache = ImageCache(
            max_size=self.config.get("cache.max_size", 10)
        )
        self.panel_visible = True
        self._last_preview_path: Path | None = None
        self._pending_preview_path: Path | None = None
        self._preview_timer: Any = None
        self._preview_debounce_ms = self.config.get("display.preview_debounce_ms", 50)

    def compose(self) -> ComposeResult:
        yield FilePanel(path=".")
        yield ImageContainer()
        yield StatusBar()

    def on_directory_tree_file_selected(self, event) -> None:
        """ファイル選択イベント"""
        selected_path = Path(event.path)

        # 画像ファイルかチェック
        if not self.image_manager.is_image_file(selected_path):
            self.notify("対応していないファイル形式です", severity="warning")
            return

        # 画像マネージャーに現在ファイルを設定
        self.image_manager.directory = selected_path.parent
        self.image_manager.refresh()
        self.image_manager.set_current_file(selected_path)
        self._last_preview_path = selected_path

        # 画像表示
        container = self.query_one(ImageContainer)
        if container.load_image(selected_path):
            self._update_status_bar(selected_path)
        else:
            self.notify("画像の読み込みに失敗しました", severity="error")

    def on_tree_node_highlighted(self, event: Tree.NodeHighlighted) -> None:
        """ファイルパネルのカーソル移動に合わせて画像プレビューを更新（デバウンス）"""
        if not isinstance(event.control, FilePanel):
            return

        data = event.node.data
        if not hasattr(data, "path"):
            return

        path = Path(data.path)
        if not path.is_file() or not self.image_manager.is_image_file(path):
            return

        if self._last_preview_path == path or self._pending_preview_path == path:
            return

        self._pending_preview_path = path

        if self._preview_timer is not None:
            self._preview_timer.stop()

        self._preview_timer = self.set_timer(
            self._preview_debounce_ms / 1000,
            self._flush_debounced_preview,
        )

    def _flush_debounced_preview(self) -> None:
        """デバウンス後のプレビュー更新を適用"""
        path = self._pending_preview_path
        self._pending_preview_path = None

        if path is None or self._last_preview_path == path:
            return

        self.image_manager.directory = path.parent
        self.image_manager.refresh()
        self.image_manager.set_current_file(path)

        container = self.query_one(ImageContainer)
        if container.load_image(path):
            self._last_preview_path = path
            self._update_status_bar(path)

    def on_key(self, event: Key) -> None:
        """キーイベント処理"""
        key = event.key

        match key:
            case "alt+s":
                panel = self.query_one(FilePanel)
                panel.styles.display = "none" if panel.styles.display == "block" else "block"
                self.panel_visible = not self.panel_visible
                if self.panel_visible:
                    panel.focus()
                    container = self.query_one(ImageContainer)
                    if container.current_path:
                        self._sync_file_panel_cursor(container.current_path)
            case "r":
                self.refresh()
            case "p":
                container = self.query_one(ImageContainer)
                is_pixel = container.toggle_pixel_display()
                mode_text = "ピクセル表示に切り替えました" if is_pixel else "通常表示に切り替えました"
                self.notify(mode_text, timeout=2)
            case "ctrl+plus" | "ctrl+equals":
                container = self.query_one(ImageContainer)
                zoom_level = container.zoom_in()
                if container.current_path:
                    self._update_status_bar(container.current_path)
                self.notify(f"ズーム: {zoom_level:.1f}x", timeout=1)
            case "ctrl+minus" | "ctrl+underscore":
                container = self.query_one(ImageContainer)
                zoom_level = container.zoom_out()
                if container.current_path:
                    self._update_status_bar(container.current_path)
                self.notify(f"ズーム: {zoom_level:.1f}x", timeout=1)
            case "ctrl+0":
                container = self.query_one(ImageContainer)
                zoom_level = container.zoom_reset()
                if container.current_path:
                    self._update_status_bar(container.current_path)
                self.notify(f"ズーム: {zoom_level:.1f}x", timeout=1)
            case "o":
                self._open_with_default_program()
        if not self.panel_visible:
            match key:
                case "h" | "left":
                    self._show_previous_image()
                case "l" | "right":
                    self._show_next_image()

    def _show_next_image(self) -> None:
        """次の画像を表示"""
        next_file = self.image_manager.get_next_file()
        if next_file:
            container = self.query_one(ImageContainer)
            container.load_image(next_file)
            self._update_status_bar(next_file)
            # サイドバーのカーソルを同期
            if self.panel_visible:
                self._sync_file_panel_cursor(next_file)
        else:
            self.notify("次の画像がありません", severity="info")

    def _show_previous_image(self) -> None:
        """前の画像を表示"""
        prev_file = self.image_manager.get_previous_file()
        if prev_file:
            container = self.query_one(ImageContainer)
            container.load_image(prev_file)
            self._update_status_bar(prev_file)
            # サイドバーのカーソルを同期
            if self.panel_visible:
                self._sync_file_panel_cursor(prev_file)
        else:
            self.notify("前の画像がありません", severity="info")

    def _sync_file_panel_cursor(self, file_path: Path) -> None:
        """ファイルパネルのカーソルを指定ファイルに同期"""
        try:
            panel = self.query_one(FilePanel)
            # DirectoryTreeのcursor_nodeを更新
            panel.cursor_line = None  # リセット
            # ファイルパスに対応するノードを検索して選択
            for index, node in enumerate(panel._line_paths):
                if node == file_path:
                    panel.cursor_line = index
                    break
        except Exception:
            # エラーが発生した場合はスキップ（パネルが表示されていない可能性）
            pass

    def _update_status_bar(self, file_path: Path) -> None:
        """ステータスバーを更新"""
        try:
            status_bar = self.query_one(StatusBar)
            container = self.query_one(ImageContainer)

            # インデックスと総数を取得
            index = self.image_manager.current_index + 1 if self.image_manager.current_index >= 0 else 0
            total = len(self.image_manager.image_files)

            status_bar.update_file_info(
                file_path=file_path,
                zoom_level=container.zoom_level,
                index=index,
                total=total
            )
        except Exception:
            pass

    def _open_with_default_program(self) -> None:
        """現在の画像をデフォルトプログラムで開く"""
        container = self.query_one(ImageContainer)

        # 現在の画像がない場合
        if not container.current_path:
            self.notify("画像が選択されていません", severity="warning")
            return

        image_path = container.current_path

        try:
            if os.name == "nt":  # Windows
                os.startfile(str(image_path))
            else:  # macOS, Linux
                subprocess.run(["xdg-open", str(image_path)], check=False)

            self.notify(f"デフォルトプログラムで開きました: {image_path.name}", timeout=2)
        except Exception as e:
            self.notify(
                f"プログラムの実行に失敗しました: {str(e)}",
                severity="error",
                timeout=3
            )


if __name__ == "__main__":
    app = SimpleImageViewer()
    app.run()
