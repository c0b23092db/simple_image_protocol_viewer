"""
画像ファイル管理モジュール

機能:
- 対応画像形式のフィルタリング
- ディレクトリ内の画像リスト作成
- 前後の画像パス取得
- 自然ソートによるファイルリスト表示（1,2,3,10,11順）
"""

from pathlib import Path
from typing import List, Optional
import re
from natsort import natsorted

# 対応画像拡張子（Image Protocol / Pillow対応）
SUPPORTED_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp",
    ".tiff", ".tif", ".ico", ".ppm", ".pgm", ".pbm"
}


def _natural_sort_key(filename: str):
    """
    自然ソート用のキーを生成

    例：
    - "image1.png" -> [('image', 0), (1, 0), ('.png', 0)]
    - "image10.png" -> [('image', 0), (10, 0), ('.png', 0)]
    """
    return [
        int(text) if text.isdigit() else text.lower()
        for text in re.split(r'(\d+)', filename)
    ]


class ImageManager:
    """画像ファイルリスト管理"""

    def __init__(self, directory: Path):
        self.directory = directory
        self.image_files: List[Path] = []
        self.current_index: int = -1
        self._scan_directory()

    def _scan_directory(self) -> None:
        """ディレクトリ内の画像ファイルをスキャン（自然ソート）"""
        if not self.directory.exists() or not self.directory.is_dir():
            self.image_files = []
            return
        self.image_files = natsorted(
            [
                f for f in self.directory.iterdir()
                if f.is_file() and f.suffix.lower() in SUPPORTED_EXTENSIONS
            ],
            key=lambda p: _natural_sort_key(p.name)
        )

    def set_current_file(self, file_path: Path) -> bool:
        """現在のファイルを設定"""
        try:
            self.current_index = self.image_files.index(file_path)
            return True
        except ValueError:
            return False

    def get_next_file(self) -> Optional[Path]:
        """次の画像ファイルを取得"""
        if not self.image_files or self.current_index < 0:
            return None
        self.current_index = (self.current_index + 1) % len(self.image_files)
        return self.image_files[self.current_index]

    def get_previous_file(self) -> Optional[Path]:
        """前の画像ファイルを取得"""
        if not self.image_files or self.current_index < 0:
            return None
        self.current_index = (self.current_index - 1) % len(self.image_files)
        return self.image_files[self.current_index]

    def get_current_file(self) -> Optional[Path]:
        """現在の画像ファイルを取得"""
        if 0 <= self.current_index < len(self.image_files):
            return self.image_files[self.current_index]
        return None

    def is_image_file(self, path: Path) -> bool:
        """画像ファイルかどうか判定"""
        return path.suffix.lower() in SUPPORTED_EXTENSIONS

    def refresh(self) -> None:
        """ディレクトリを再スキャン"""
        current_file = self.get_current_file()
        self._scan_directory()
        if current_file and current_file in self.image_files:
            self.set_current_file(current_file)
