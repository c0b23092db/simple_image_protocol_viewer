"""
設定ファイル管理モジュール

機能:
- TOML設定ファイルの読み込み
- デフォルト設定の生成
- 設定項目へのアクセス
"""

from pathlib import Path
import toml
from typing import Any

CONFIG_DIR = Path.home() / ".config" / "simpleimageprotocolviewer"
CONFIG_FILE = CONFIG_DIR / "config.toml"

DEFAULT_CONFIG = {
    "theme": "default",
    "cache": {
        "max_size": 10,  # LRUキャッシュ最大数
        "preload_enabled": True,
        "preload_max": 5,  # プリロード最大数
    },
    "display": {
        "thumbnail_width": 1920,
        "thumbnail_height": 1080,
        "fit_to_window": True,
        "preview_debounce_ms": 50,
    },
    "keybindings": {
        "toggle_panel": "alt+s",
        "next_image": "l,right",
        "previous_image": "h,left",
        "zoom_in": "ctrl-plus",
        "zoom_out": "ctrl-minus",
        "zoom_reset": "ctrl-0",
        "execute_program": "o",
        "toggle_pixel_display": "p",
    },
}


class ConfigManager:
    """設定ファイル管理"""

    def __init__(self, config_path: Path = CONFIG_FILE):
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> dict:
        """設定ファイル読み込み（なければデフォルト作成）"""
        if self.config_path.exists():
            try:
                return toml.load(self.config_path)
            except Exception:
                # 読み込み失敗時はデフォルト使用
                return DEFAULT_CONFIG.copy()
        else:
            # 設定ファイルが存在しない場合は作成
            self._save_default_config()
            return DEFAULT_CONFIG.copy()

    def _save_default_config(self) -> None:
        """デフォルト設定をファイルに保存"""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w") as f:
            toml.dump(DEFAULT_CONFIG, f)

    def get(self, key: str, default: Any = None) -> Any:
        """
        設定値を取得（ドット記法対応）

        例: config.get("cache.max_size") → 10
        """
        keys = key.split(".")
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default

    def save(self) -> None:
        """現在の設定をファイルに保存"""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w") as f:
            toml.dump(self.config, f)
