"""
画像キャッシュモジュール

機能:
- LRU（Least Recently Used）キャッシュ
- Pillow Image オブジェクトのメモリ保持
- キャッシュサイズ制御
"""

from pathlib import Path
from typing import Optional, Dict
from collections import OrderedDict
from PIL import Image


class ImageCache:
    """LRU画像キャッシュ"""

    def __init__(self, max_size: int = 10):
        """
        Args:
            max_size: 最大キャッシュ数（前後±5枚程度を想定）
        """
        self.max_size = max_size
        self.cache: OrderedDict[Path, Image.Image] = OrderedDict()

    def get(self, path: Path) -> Optional[Image.Image]:
        """キャッシュから画像取得（LRU更新）"""
        if path not in self.cache:
            return None
        # LRU: 最後にアクセスしたものを末尾に移動
        self.cache.move_to_end(path)
        return self.cache[path]

    def put(self, path: Path, image: Image.Image) -> None:
        """画像をキャッシュに追加"""
        if path in self.cache:
            self.cache.move_to_end(path)
        else:
            self.cache[path] = image
            # サイズ超過時は最も古いものを削除
            if len(self.cache) > self.max_size:
                oldest = next(iter(self.cache))
                removed_image = self.cache.pop(oldest)
                removed_image.close()  # メモリ解放

    def clear(self) -> None:
        """キャッシュをクリア"""
        for img in self.cache.values():
            img.close()
        self.cache.clear()

    def preload(self, paths: list[Path], thumbnail_size: tuple[int, int] = (1920, 1080)) -> None:
        """
        複数画像を事前読み込み（サムネイル化）
        
        Args:
            paths: プリロードする画像パスリスト
            thumbnail_size: サムネイルサイズ（端末解像度想定）
        """
        for path in paths[:self.max_size]:
            if path in self.cache:
                continue
            try:
                img = Image.open(path)
                # サムネイル化（アスペクト比維持）
                img.thumbnail(thumbnail_size, Image.Resampling.LANCZOS)
                self.put(path, img)
            except Exception:
                # 読み込み失敗は無視（次の画像へ）
                pass
