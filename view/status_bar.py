"""
ステータスバーウィジェット

機能:
- ファイル情報表示
- 操作ガイド表示
- ズームレベル表示
"""

from pathlib import Path
from textual.widgets import Static
from PIL import Image as PILImage


class StatusBar(Static):
    """ステータスライン"""

    DEFAULT_CSS = """
    StatusBar {
        dock: bottom;
        height: 1;
        background: $panel;
        color: $text;
        padding: 0 1;
    }
    """

    def __init__(self):
        super().__init__()
        self.update("")

    def update_file_info(
        self, file_path: Path, zoom_level: float = 1.0, index: int = 0, total: int = 0
    ) -> None:
        """
        ファイル情報を更新

        Args:
            file_path: 画像ファイルパス
            zoom_level: 現在のズームレベル
            index: 現在のインデックス（1始まり）
            total: 総ファイル数
        """
        try:
            # 画像サイズを取得
            with PILImage.open(file_path) as img:
                width, height = img.size

            # ステータステキスト構築
            file_name = file_path.name
            size_info = f"{width}x{height}"
            zoom_info = f"Zoom: {zoom_level:.1f}x" if zoom_level != 1.0 else ""

            parts = [file_name, size_info]
            if zoom_info:
                parts.append(zoom_info)
            if total > 0:
                parts.append(f"[{index}/{total}]")

            status_text = " | ".join(parts)
            self.update(status_text)
        except Exception:
            self.update(f"{file_path.name}")

    def clear(self) -> None:
        """ステータスバーをクリア"""
        self.update("")
