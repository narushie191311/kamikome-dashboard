# BigQuery セットアップガイド

## 1. Google Cloud プロジェクト作成

1. [Google Cloud Console](https://console.cloud.google.com) にアクセス
2. 新しいプロジェクトを作成（例: `kamikome-dashboard`）
3. プロジェクトIDをメモ

## 2. BigQuery API 有効化

1. APIs & Services → Enable APIs and Services
2. 「BigQuery API」を検索して有効化

## 3. サービスアカウント作成

1. IAM & Admin → Service Accounts
2. 「Create Service Account」
   - Name: `dashboard-service-account`
   - Role: `BigQuery Admin`
3. 「Keys」タブ → Add Key → Create new key → JSON
4. JSONファイルをダウンロード

## 4. ローカル開発（方法A: gcloud CLI）

```bash
# gcloud CLIをインストール
# https://cloud.google.com/sdk/docs/install

# ログイン
gcloud auth application-default login

# プロジェクト設定
gcloud config set project YOUR_PROJECT_ID
```

## 5. ローカル開発（方法B: 環境変数）

`.env` ファイル:

```bash
DATABASE_TYPE=bigquery
GOOGLE_PROJECT_ID=your-project-id
# JSONファイルの内容を1行にして設定（改行を削除）
GOOGLE_CREDENTIALS_JSON={"type":"service_account","project_id":"..."}
DASH_USER=admin
DASH_PASSWORD=your_password
```

## 6. データアップロード

```bash
cd kamikome-dashboard
python scripts/upload_data_bigquery.py
```

## 7. Render環境変数

Renderダッシュボードで以下を設定:

| Key | Value |
|-----|-------|
| `DATABASE_TYPE` | `bigquery` |
| `GOOGLE_PROJECT_ID` | `your-project-id` |
| `GOOGLE_CREDENTIALS_JSON` | `{"type":"service_account",...}` (1行JSON) |
| `DASH_USER` | `admin` |
| `DASH_PASSWORD` | `your_password` |

## 費用（無料枠）

| リソース | 無料枠 |
|----------|--------|
| クエリ | 1TB/月 |
| ストレージ | 10GB |
| ストリーミング挿入 | 10GB/月 |

741行のデータなら完全に無料範囲内です。

## BigQuery vs Supabase 比較

| 項目 | BigQuery | Supabase |
|------|----------|----------|
| 無料クエリ | 1TB/月 | 無制限 |
| 無料ストレージ | 10GB | 500MB |
| セットアップ | やや複雑 | 簡単 |
| スリープ | なし | なし（無料枠） |
| 適したケース | 大規模分析 | 小〜中規模アプリ |

## トラブルシューティング

### 認証エラー
```
Could not automatically determine credentials
```
→ `gcloud auth application-default login` を実行

### 権限エラー
```
Access Denied: Table
```
→ サービスアカウントに `BigQuery Admin` ロールを付与

### JSONパースエラー
→ `GOOGLE_CREDENTIALS_JSON` の改行を全て削除して1行にする

