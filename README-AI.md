# Simple Image Protocol Viewer

**Image Protocolを使用したTUIベースの画像ビューワー**

yaziライクな操作感と高速な画像表示を備えた、ターミナル上で動作するモダンな画像ビューワーです。

![Python](https://img.shields.io/badge/python-3.13+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Textual](https://img.shields.io/badge/TUI-Textual-purple.svg)

## ✨ 特徴

### 🚀 高速表示
- **Image Protocol対応**: kitty/sixel等のプロトコルで高速レンダリング
- **デバウンス制御**: カーソル移動時のプレビュー更新を最適化（設定可能）
- **LRUキャッシング**: メモリ効率的な画像管理

### 🎨 表示モード
- **通常表示**: Image Protocolによる高品質レンダリング
- **ピクセル表示**: rich-pixelsによるレトロなピクセルアート風表示
- **ズーム機能**: Pillowベースの0.1〜5.0倍ズーム（0.1刻み）

### ⌨️ Vim風操作
- **yaziライク**: カーソル移動するだけでプレビュー自動更新
- **J/K移動**: サイドバー展開時はVim操作で画像選択
- **H/L移動**: サイドバー折り畳み時は高速な画像切り替え
- **自然ソート**: ファイル名を1, 2, 3, 10, 11の順序で表示

### 📊 情報表示
- **リアルタイムステータス**: ファイル名、画像サイズ、ズームレベル、番号
- **フォルダツリー**: DirectoryTreeでディレクトリ構造を閲覧
- **画像フィルタ**: 対応形式のみを自動フィルタリング

## 📦 インストール

### 必要要件
- Python 3.13以上
- Image Protocolをサポートするターミナル（kitty, WezTerm, iTerm2など）

### インストール手順
```bash
# リポジトリをクローン
git clone https://github.com/yourusername/simple_image_protocol_viewer.git
cd simple_image_protocol_viewer

# 依存関係をインストール
pip install -e .

# または uvを使用
uv sync
```

### 依存関係
```
image>=1.5.33              # Image Protocol対応
pillow>=12.1.1             # 画像処理・ズーム機能
textual>=8.0.0             # TUIフレームワーク
textual-dev>=1.8.0         # 開発用ツール
textual-image>=0.8.5       # Image Protocol統合
rich-pixels>=3.0.1         # ピクセルアート表示
toml>=0.10.2               # 設定ファイル解析
```

## 🚀 使い方

### 基本的な起動
```bash
# カレントディレクトリで起動
python main.py

# または仮想環境から
uv run main.py
```

### 基本操作フロー
1. **Alt+S** でサイドバーを開く
2. **J/K** または **↓/↑** でファイルを選択（カーソル移動で即プレビュー）
3. **Enter** で決定、または **Alt+S** でサイドバーを閉じる
4. **H/L** または **←/→** で画像を高速切り替え
5. **Ctrl++/-** でズーム、**Ctrl+0** でリセット

## ⌨️ キーバインディング

### 常時有効
| キー | 機能 |
|------|------|
| `Alt+S` | サイドバー 表示/非表示 |
| `R` | TUI全体をリフレッシュ |
| `P` | ピクセル表示/通常表示 切り替え |
| `O` | デフォルトプログラムで開く |
| `Q` | 終了 |

### サイドバーが開いているとき
| キー | 機能 |
|------|------|
| `J` / `↓` | 次のファイルを選択（即プレビュー） |
| `K` / `↑` | 前のファイルを選択（即プレビュー） |
| `H` / `←` | フォルダを折りたたむ |
| `L` / `→` | フォルダを展開 |
| `Enter` | 選択を決定 |

### サイドバーが閉じているとき
| キー | 機能 |
|------|------|
| `L` / `→` | 次の画像へ移動 |
| `H` / `←` | 前の画像へ移動 |

### ズーム操作
| キー | 機能 |
|------|------|
| `Ctrl++` または `Ctrl+=` | ズームイン（+0.1倍） |
| `Ctrl+-` | ズームアウト（-0.1倍） |
| `Ctrl+0` | ズームリセット（1.0倍） |

## ⚙️ 設定

設定ファイルは初回起動時に自動生成されます：
`~/.config/simpleimageprotocolviewer/config.toml`

### 設定例
```toml
[theme]
default = "default"

[cache]
max_size = 10                  # LRUキャッシュ最大数
preload_enabled = true
preload_max = 5

[display]
thumbnail_width = 1920
thumbnail_height = 1080
fit_to_window = true
preview_debounce_ms = 50      # プレビュー更新のデバウンス（ミリ秒）

[keybindings]
toggle_panel = "alt+s"
next_image = "l,right"
previous_image = "h,left"
zoom_in = "ctrl-plus"
zoom_out = "ctrl-minus"
zoom_reset = "ctrl-0"
execute_program = "o"
toggle_pixel_display = "p"
```

### 設定のカスタマイズ

#### プレビュー更新速度の調整
```toml
[display]
preview_debounce_ms = 50      # 50ms（デフォルト、バランス型）
# preview_debounce_ms = 40    # 40ms（追従感重視）
# preview_debounce_ms = 80    # 80ms（重い画像で安定重視）
```

#### ズーム設定
ズームの上限・下限・ステップは `view/image_container.py` で調整可能：
```python
self.zoom_step: float = 0.1   # ステップ幅
self.zoom_min: float = 0.1    # 最小倍率
self.zoom_max: float = 5.0    # 最大倍率
```

## 📁 対応画像形式

PNG, JPG, JPEG, GIF, BMP, WEBP, TIFF, TIF, ICO, PPM, PGM, PBM

## 🏗️ プロジェクト構造

```
simple_image_protocol_viewer/
├── main.py                    # メインエントリーポイント
├── pyproject.toml             # プロジェクト設定
├── README-AI.md               # このファイル
├── Contact.md                 # 詳細ドキュメント
├── core/                      # ビジネスロジック層
│   ├── config_manager.py      # 設定ファイル管理（TOML）
│   ├── image_manager.py       # 画像リスト・自然ソート
│   └── image_cache.py         # LRUキャッシュ
└── view/                      # UI層（Textual）
    ├── file_panel.py          # ファイラーパネル（DirectoryTree）
    ├── image_container.py     # 画像表示・ズーム機能
    └── status_bar.py          # ステータスバー
```

### アーキテクチャ概要

```
┌─────────────────────────────────────────────────────────┐
│                   SimpleImageViewer                     │
│                    (Textual.App)                        │
├──────────────────┬────────────────────┬─────────────────┤
│   FilePanel      │  ImageContainer    │  StatusBar      │
│ (DirectoryTree)  │  (Image/Pixels)    │  (Static)       │
├──────────────────┴────────────────────┴─────────────────┤
│                    Core Layer                           │
│  ImageManager | ImageCache | ConfigManager             │
└─────────────────────────────────────────────────────────┘
```

## 🎯 実装済み機能

- ✅ Image Protocolによる高速画像表示
- ✅ rich-pixelsピクセル表示モード
- ✅ Pillowベースのズーム機能（0.1〜5.0倍）
- ✅ yaziライクなカーソル移動プレビュー
- ✅ デバウンス制御（設定可能）
- ✅ ファイル自然ソート（1,2,3,10,11順）
- ✅ ファイラーパネル（Vim操作）
- ✅ ステータスバー情報表示
- ✅ 設定ファイル対応（TOML）
- ✅ LRUキャッシング
- ✅ 外部プログラム起動（O キー）

## 🔮 今後の予定

- ⬜ パン機能（画像ドラッグ移動）
- ⬜ プリロード機能の実装
- ⬜ 画像メタデータ表示
- ⬜ スライドショーモード
- ⬜ ブックマーク機能
- ⬜ 複数タブ対応

## 🐛 トラブルシューティング

### Image Protocolが表示されない
- ターミナルがImage Protocolをサポートしているか確認
- kitty, WezTerm, iTerm2 などを推奨

### ズームが反応しない
- 米国キーボード配列の場合、`Ctrl+=` でズームイン
- 日本語キーボードの場合、キーバインドは設定ファイルで調整可能

### プレビューが遅い/速すぎる
- 設定ファイルで `preview_debounce_ms` を調整
- 40〜80ms の範囲で好みに合わせて設定

### 画像が表示されない
- 対応形式（PNG, JPG等）か確認
- Pillowがインストールされているか確認：`pip list | grep -i pillow`

## 📝 開発情報

### 技術スタック
- **言語**: Python 3.13+
- **TUI**: Textual 8.0+
- **画像処理**: Pillow 12.1+
- **プロトコル**: Image Protocol (kitty/sixel)
- **設定**: TOML

### 開発環境のセットアップ
```bash
# uvを使用（推奨）
uv sync

# 開発モードでインストール
pip install -e ".[dev]"

# Textualの開発ツール
textual console
textual run --dev main.py
```

## 📄 ライセンス

MIT License - 詳細は LICENSE ファイルを参照

## 🙏 謝辞

- [Textual](https://textual.textualize.io/) - 素晴らしいTUIフレームワーク
- [rich-pixels](https://github.com/darrenburns/rich-pixels) - ピクセルアート表示
- [yazi](https://github.com/sxyazi/yazi) - UX設計のインスピレーション

## 📞 コンタクト

質問や提案があれば Issue を作成してください。

---

**Enjoy browsing images in your terminal! 🖼️✨**

