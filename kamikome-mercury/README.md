# 神コメ分析ダッシュボード - Mercury版 💬

Jupyter NotebookをそのままWebアプリ化！

## 🌟 Mercuryとは？

**Mercury**はJupyter Notebookをインタラクティブなウェブアプリケーションに変換するツールです。

### メリット
- ✅ 既存のノートブックをそのまま使える
- ✅ コードを隠してダッシュボードとして公開
- ✅ ウィジェットで対話的に操作
- ✅ PDFレポート出力機能

## 🚀 クイックスタート

### ローカル実行

```bash
cd kamikome-mercury
pip install -r requirements.txt
mercury run
```

→ http://localhost:8000 でアクセス

### 特定のノートブックを実行

```bash
mercury run 神コメ分析アプリ.ipynb
```

## 📁 ファイル構成

```
kamikome-mercury/
├── 神コメ分析アプリ.ipynb  # メインノートブック
├── god_comments.csv        # データファイル
├── requirements.txt        # 依存パッケージ
└── README.md              # このファイル
```

## 🌐 クラウドデプロイ

### Mercury Cloud（最も簡単）

1. https://cloud.runmercury.com へアクセス
2. GitHubリポジトリを接続
3. ノートブックを選択してデプロイ

### Heroku

```bash
# Procfile
web: mercury run 0.0.0.0:$PORT
```

### Render

```yaml
services:
  - type: web
    name: kamikome-mercury
    runtime: python
    buildCommand: pip install -r requirements.txt
    startCommand: mercury run 0.0.0.0:$PORT
```

## 🎛️ ウィジェット

Mercury では以下のウィジェットが使えます：

| ウィジェット | 説明 |
|-------------|------|
| `mr.Select` | ドロップダウン選択 |
| `mr.Slider` | スライダー |
| `mr.Checkbox` | チェックボックス |
| `mr.Text` | テキスト入力 |
| `mr.File` | ファイルアップロード |

### 例

```python
import mercury as mr

# ドロップダウン
category = mr.Select(
    label="カテゴリ選択",
    choices=["A", "B", "C"],
    value="A"
)

# スライダー
num = mr.Slider(label="件数", min=1, max=100, value=10)

# 選択値を使用
print(f"選択: {category.value}, 件数: {num.value}")
```

## 🆚 フレームワーク比較

| 項目 | Mercury | Streamlit | Dash |
|------|---------|-----------|------|
| 既存ノートブック活用 | ✅ 最適 | △ 書き換え必要 | △ 書き換え必要 |
| 学習コスト | 低 | 低 | 中 |
| カスタマイズ性 | 中 | 中 | 高 |
| PDF出力 | ✅ 標準対応 | ❌ | ❌ |
| コード非表示 | ✅ 簡単 | △ 設定必要 | ✅ |

## 📝 注意事項

- ワードクラウドはWindows環境でのみフォント対応
- 大量データの場合は処理に時間がかかることがあります
- Mercury Cloud無料プランには制限があります

## 📄 ライセンス

MIT License

