"""
ファイラーパネルウィジェット

機能:
- DirectoryTree による画像ファイル表示
- 画像フィルタリング
- 左右キースクロール無効化
"""

from pathlib import Path
from textual.widgets import DirectoryTree
from textual.events import Key
from textual.binding import Binding
from core.image_manager import SUPPORTED_EXTENSIONS


class FilePanel(DirectoryTree):
    """画像ファイル専用ファイラー"""

    DEFAULT_CSS = """
    FilePanel {
        width: 1fr;
        max-width: 30%;
        dock: left;
        overflow: hidden auto;
    }
    """
    BINDINGS = [
        Binding("j", "cursor_down", "Down", show=False),
        Binding("k", "cursor_up", "Up", show=False),
        Binding("h", "collapse_node", "Collapse", show=False),
        Binding("left", "collapse_node", "Collapse", show=False),
        Binding("l", "expand_node", "Expand", show=False),
        Binding("right", "expand_node", "Expand", show=False),
    ]
    def __init__(self, path: str = "."):
        super().__init__(path=path, id="file-panel")

    def filter_paths(self, paths: list[Path]) -> list[Path]:
        """
        画像ファイルのみをフィルタ

        DirectoryTree の filter_paths をオーバーライド
        """
        return [
            p for p in paths
            if p.is_dir() or p.suffix.lower() in SUPPORTED_EXTENSIONS
        ]

    def action_collapse_node(self) -> None:
        """カーソル位置のノードを閉じる"""
        node = self.cursor_node
        if node is not None and not node.is_collapsed:
            node.collapse()

    def action_expand_node(self) -> None:
        """カーソル位置のノードを開く"""
        node = self.cursor_node
        if node is not None and node.is_collapsed:
            node.expand()
