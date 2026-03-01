# Simple Image Protocol Viewer
**Image Protocolを使用したTUIベースの画像ビューワー**

詳細は[README-AI.md](README-AI.md)を読んでください。

## Build
``` bash
uv run python -m nuitka --mode=onefile --include-package=rich._unicode_data --zig --lto=yes main.py
```
