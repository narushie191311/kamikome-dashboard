# 神コメ分析ダッシュボード

TikTok神コメントデータのインタラクティブ可視化ダッシュボード

## 機能

- **Overview**: KPIカード、感情/役割分布
- **Engagement**: 相関ヒートマップ、散布図マトリックス
- **Emotion**: 感情分類パイ、サンキー図、信頼度分布
- **Role**: 役割ツリーマップ、サンバースト、クロス集計
- **Timeline**: 月別推移、曜日パターン
- **Account**: TOP Nアカウント、レーダーチャート
- **WordCloud**: ワードクラウド、頻出単語分析

## 技術スタック

- **Framework**: Plotly Dash
- **Database**: Supabase (PostgreSQL) または BigQuery（切り替え可能）
- **Hosting**: Render
- **Authentication**: Basic Auth

## データベース選択

| 項目 | Supabase | BigQuery |
|------|----------|----------|
| セットアップ | ⭐ 簡単 | 中程度 |
| 無料枠 | 500MB | 10GB |
| 認証 | APIキーのみ | サービスアカウント |
| おすすめ | 初心者向け | Google Cloud利用者 |

環境変数 `DATABASE_TYPE` で切り替え:
- `supabase` (デフォルト)
- `bigquery`

## セットアップ

### 1. 環境構築

```bash
cd kamikome-dashboard
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. データベース設定

#### オプションA: Supabase（おすすめ）

`SUPABASE_SETUP.md` の手順に従ってください。

`.env` ファイル:
```bash
DATABASE_TYPE=supabase
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJI...
DASH_USER=admin
DASH_PASSWORD=your_password
```

データアップロード:
```bash
python scripts/upload_data.py
```

#### オプションB: BigQuery

`BIGQUERY_SETUP.md` の手順に従ってください。

`.env` ファイル:
```bash
DATABASE_TYPE=bigquery
GOOGLE_PROJECT_ID=your-project-id
GOOGLE_CREDENTIALS_JSON={"type":"service_account",...}
DASH_USER=admin
DASH_PASSWORD=your_password
```

データアップロード:
```bash
python scripts/upload_data_bigquery.py
```

### 5. ローカル起動

```bash
python app.py
```

ブラウザで http://localhost:8050 にアクセス

## デプロイ (Render)

### 1. GitHubリポジトリ作成

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/kamikome-dashboard.git
git push -u origin main
```

### 2. Renderでデプロイ

1. [render.com](https://render.com) でサインイン
2. New → Web Service
3. GitHubリポジトリを接続
4. 設定:
   - Name: `kamikome-dashboard`
   - Environment: `Python`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:server --bind 0.0.0.0:$PORT`
5. Environment Variables に以下を追加:
   - `SUPABASE_URL`
   - `SUPABASE_KEY`
   - `DASH_USER`
   - `DASH_PASSWORD`
6. Create Web Service

## ファイル構成

```
kamikome-dashboard/
├── app.py              # メインアプリ
├── database.py         # Supabase接続
├── pages/
│   ├── overview.py
│   ├── engagement.py
│   ├── emotion.py
│   ├── role.py
│   ├── timeline.py
│   ├── account.py
│   └── wordcloud.py
├── scripts/
│   ├── upload_data.py
│   └── supabase_schema.sql
├── requirements.txt
├── Procfile
└── render.yaml
```

## 注意事項

- Render無料枠は15分アクセスなしでスリープ
- Supabase無料枠は500MB、50K行/月
- ワードクラウドはサーバーサイドで画像生成

## ライセンス

MIT License

