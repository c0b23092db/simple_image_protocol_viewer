# Simple Image Protocol Viewer

**Image Protocolを使用したTUIベースの画像ビューワー**

Image Protocolによる高速な画像表示、LRUキャッシング、プリロード機能を備えたターミナルUI画像ビューワーです。

## 📋 プロジェクト概要

| 項目 | 詳細 |
|------|------|
| **プロジェクト名** | Simple Image Protocol Viewer |
| **説明** | Image Protocolを使用したTUIベースの画像ビューワー |
| **言語** | Python 3.13+ |
| **UIフレームワーク** | Textual |
| **ライセンス** | MIT |

## 🎯 主な機能

- **Image Protocol対応**: 高速な画像表示
- **LRUキャッシング**: メモリ効率的な画像管理（8.0.0+）
- **プリロード機能**: 次の画像を事前読み込み
- **DirectoryTree**: フォルダ構造からの画像選択
- **設定管理**: TOMLベースのカスタマイズ可能な設定
- **キーバインディング**: 設定可能なキー操作

## 📁 ディレクトリ構造

```
simple_image_protocol_viewer/
├── main.py                    # メインエントリーポイント
├── pyproject.toml             # プロジェクト設定
├── README.md                  # 基本情報
├── Contact.md                 # このファイル（詳細ドキュメント）
├── 仕様書.md                   # 仕様書
├── core/                      # ビジネスロジック層
│   ├── __init__.py
│   ├── config_manager.py      # 設定ファイル管理
│   ├── image_manager.py       # 画像ファイル管理・リスト作成
│   └── image_cache.py         # LRU画像キャッシュ
├── view/                      # UI層（Textualウィジェット）
│   ├── __init__.py
│   ├── file_panel.py          # ファイラーパネル
│   ├── image_container.py     # 画像表示コンテナ
│   └── status_bar.py          # ステータスバー
└── demo/                      # デモ・テスト用
    └── main.py
```

## 📦 依存関係

```toml
Python >= 3.13
image >= 1.5.33              # Image Protocol対応
pillow >= 12.1.1             # 画像処理
textual >= 8.0.0             # TUIフレームワーク
textual-dev >= 1.8.0         # 開発用ツール
textual-image >= 0.8.5       # Image Protocol統合
toml >= 0.10.2               # 設定ファイル解析
```

## 🏗️ アーキテクチャ

### core/ - ビジネスロジック層

#### `config_manager.py`
- TOML設定ファイルの読み込み・管理
- デフォルト設定の自動生成
- 設定ディレクトリ: `~/.config/simpleimageprotocolviewer/`

**主な設定項目:**
- `theme`: UIテーマ
- `cache.max_size`: キャッシュ最大数（デフォルト: 10）
- `cache.preload_enabled`: プリロード有効化
- `display.thumbnail_size`: サムネイルサイズ
- `keybindings`: キーボード操作設定

#### `image_manager.py`
- 対応画像形式のサポート
- ディレクトリ内の画像ファイルリスト作成
- 前後の画像パス取得機能

**対応形式:** PNG, JPG, JPEG, GIF, BMP, WEBP, TIFF, TIF, ICO, PPM, PGM, PBM

#### `image_cache.py`
- LRU（Least Recently Used）キャッシング
- メモリ効率的な画像管理
- 自動的な古い画像の削除

### view/ - UI層（Textualウィジェット）

#### `file_panel.py`
- DirectoryTree ベースのファイラーパネル
- 画像ファイルのフィルタリング表示
- ディレクトリ構造の閲覧

#### `image_container.py`
- Image Protocol での高速画像表示
- アスペクト比維持（fit-to-window）
- ズーム・パン機能（将来実装予定）

#### `status_bar.py`
- アプリケーション状態の表示
- 現在のファイル情報表示

### main.py - メインアプリケーション

```
SimpleImageViewer (Textual.App)
├── イベント処理（キーボード入力、ウィジェット更新）
├── core と view の連携
├── キーバインディング管理
└── UI レイアウト定義
```

**レイアウト:**
```
┌─────────────────────────┐
│  FilePanel (30%)         │  ImageContainer (70%)
│                          │
│                          │
├─────────────────────────┤
│  StatusBar              │
└─────────────────────────┘
```

## ⌨️ デフォルトキーバインディング

### 常時有効

| キー | 機能 |
|------|------|
| `Alt+S` | パネル表示/非表示 |
| `R` | TUI全体をリフレッシュ |
| `P` | ピクセル表示/通常表示 切り替え |
| `O` | デフォルトプログラムで開く |

### パネルが開いているとき

| キー | 機能 |
|------|------|
| `J` | 次の画像を選択 |
| `K` | 前の画像を選択 |
| `↓`, `↑` | ファイラー内でのカーソル移動 |
| `←`, `→` | 無効（ファイル名スクロール防止） |

### パネルが閉じているとき

| キー | 機能 |
|------|------|
| `L`, `→` | 次の画像 |
| `H`, `←` | 前の画像 |

### その他

| キー | 機能 |
|------|------|
| `Ctrl++` | ズームイン（実装予定） |
| `Ctrl+-` | ズームアウト（実装予定） |
| `Ctrl+0` | ズームリセット（実装予定） |

## 🚀 実行方法

```bash
# 依存関係をインストール
pip install -e .

# アプリケーション実行
python main.py
```

## 🔧 設定ファイル

設定ファイルは `~/.config/simpleimageprotocolviewer/config.toml` に自動生成されます。

```toml
[theme]
default = "default"

[cache]
max_size = 10
preload_enabled = true
preload_max = 5

[display]
thumbnail_width = 1920
thumbnail_height = 1080
fit_to_window = true
preview_debounce_ms = 50

[keybindings]
toggle_panel = "alt+s"
next_image = "l,right"
previous_image = "h,left"
zoom_in = "ctrl-plus"
zoom_out = "ctrl-minus"
zoom_reset = "ctrl-0"
execute_program = "o"
```

## 📝 開発ノート

- **フロントエンド**: Textual（TUI）
- **バックエンド**: Pillow + Image Protocol
- **設定管理**: TOML形式
- **キャッシング戦略**: LRU(Least Recently Used)
- **将来予定**: ズーム・パン機能の実装

## 📄 関連ドキュメント

- [仕様書](./仕様書.md) - 詳細な技術仕様
- [README](./README.md) - プロジェクト基本情報
