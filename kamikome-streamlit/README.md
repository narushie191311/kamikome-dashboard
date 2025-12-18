# 神コメ分析ダッシュボード - Streamlit版 💬

TikTokの「神コメント」データを可視化・分析するStreamlitアプリケーション

## 🌟 特徴

- **シンプルなUI**: Streamlitの直感的なインターフェース
- **インタラクティブ**: リアルタイムでフィルタリング・分析
- **多彩な可視化**: Plotlyによる高品質なチャート
- **ワードクラウド**: 日本語対応のテキスト分析
- **クラウド対応**: Supabase / BigQuery からデータ取得可能

## 📁 ディレクトリ構造

```
kamikome-streamlit/
├── app.py              # メインアプリケーション
├── database.py         # データベース接続モジュール
├── pages/              # マルチページアプリ
│   ├── 1_📈_ワードクラウド.py
│   ├── 2_📊_詳細分析.py
│   └── 3_🔎_コメント検索.py
├── requirements.txt    # 依存パッケージ
└── README.md          # このファイル
```

## 🚀 クイックスタート

### 1. 依存パッケージのインストール

```bash
cd kamikome-streamlit
pip install -r requirements.txt
```

### 2. ローカルで起動

```bash
streamlit run app.py
```

ブラウザで http://localhost:8501 が自動で開きます。

## ⚙️ 設定

### 環境変数

| 変数名 | 説明 | デフォルト |
|--------|------|------------|
| `USE_LOCAL_DATA` | `true`でローカルExcelを使用 | `false` |
| `LOCAL_DATA_PATH` | ローカルExcelファイルのパス | `D:/fastmoss4/kamikome/god_comments_with_roles.xlsx` |
| `DB_TYPE` | データベースタイプ (`supabase` or `bigquery`) | `supabase` |

### Supabase接続

```bash
export DATABASE_URL="postgresql://user:password@host:port/database"
# または個別に設定
export SUPABASE_HOST="your-host"
export SUPABASE_PASSWORD="your-password"
```

### BigQuery接続

```bash
export DB_TYPE="bigquery"
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
export BIGQUERY_PROJECT_ID="your-project-id"
export BIGQUERY_DATASET_ID="kamikome_data"
export BIGQUERY_TABLE_ID="god_comments"
```

## 📊 機能一覧

### メインダッシュボード (app.py)
- **KPI表示**: 総コメント数、ユニークアカウント、平均いいね数
- **概要**: 感情分布パイチャート、役割別棒グラフ
- **エンゲージメント**: いいね数分布、役割別平均いいね
- **感情分析**: サンバースト、ツリーマップ
- **役割分析**: 階層構造、ヒートマップ
- **時系列**: 日別推移

### ワードクラウドページ
- 全体ワードクラウド
- 感情別ワードクラウド
- 役割別ワードクラウド
- 感情×役割マトリックス

### 詳細分析ページ
- 散布図分析（相関分析）
- ヒートマップ（相関行列/クロス集計）
- パラレル座標図
- サンキーダイアグラム
- カスタムクエリ

### コメント検索ページ
- キーワード検索
- 複合フィルタリング
- ページネーション
- CSVエクスポート

## 🌐 クラウドデプロイ

### Streamlit Cloud（推奨）

1. GitHubにリポジトリをプッシュ
2. [Streamlit Cloud](https://streamlit.io/cloud) でアカウント作成
3. リポジトリを選択してデプロイ
4. Secrets に環境変数を設定

### Render

```yaml
# render.yaml
services:
  - type: web
    name: kamikome-streamlit
    runtime: python
    buildCommand: pip install -r requirements.txt
    startCommand: streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

### Heroku

```
# Procfile
web: streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

## 🆚 Dash版との比較

| 項目 | Streamlit | Dash |
|------|-----------|------|
| 学習曲線 | 低い（初心者向け） | やや高い |
| コード量 | 少ない | 多め |
| カスタマイズ性 | 中程度 | 高い |
| コールバック | 自動（リアクティブ） | 明示的に定義 |
| デプロイ | Streamlit Cloud で簡単 | Render/Heroku |
| 認証 | Streamlit Cloud で対応 | 自前実装 |

**結論**: 素早くプロトタイプを作るならStreamlit、高度なカスタマイズが必要ならDash

## 📝 開発メモ

### 日本語フォント

Windows環境では以下のフォントを自動検出:
- Yu Gothic (yugothb.ttc)
- MS Gothic (msgothic.ttc)

Linux/Macでは `fonts-japanese-gothic` パッケージをインストール:
```bash
sudo apt install fonts-japanese-gothic  # Ubuntu/Debian
```

### キャッシュ

`@st.cache_data(ttl=3600)` でデータを1時間キャッシュ。
更新したい場合はサイドバーの「キャッシュクリア」または `st.cache_data.clear()` を使用。

## 🤝 貢献

Issue や Pull Request を歓迎します！

## 📄 ライセンス

MIT License

