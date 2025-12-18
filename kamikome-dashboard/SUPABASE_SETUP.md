# Supabase セットアップガイド

## 1. Supabaseアカウント作成

1. [supabase.com](https://supabase.com) にアクセス
2. GitHubアカウントでサインイン
3. 「New Project」をクリック

## 2. プロジェクト作成

- **Organization**: 任意（個人の場合はデフォルト）
- **Project name**: `kamikome-dashboard`
- **Database Password**: 強力なパスワードを設定（後で使用）
- **Region**: `Northeast Asia (Tokyo)` を選択
- **Pricing Plan**: Free（無料）

## 3. テーブル作成

プロジェクト作成後、以下の手順でテーブルを作成：

1. 左メニューから「SQL Editor」をクリック
2. 「New Query」をクリック
3. `scripts/supabase_schema.sql` の内容をコピー＆ペースト
4. 「Run」ボタンをクリック

## 4. APIキー取得

1. 左メニューから「Settings」→「API」をクリック
2. 以下の値をメモ：
   - **Project URL**: `https://xxxxx.supabase.co`
   - **anon public key**: `eyJhbGciOiJI...`（長い文字列）

## 5. 環境変数の設定

### ローカル開発用（.envファイル作成）

```bash
# .env
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJI...
DASH_USER=admin
DASH_PASSWORD=your_secure_password
```

### Render環境変数

Renderダッシュボードで以下を設定：

| Key | Value |
|-----|-------|
| `SUPABASE_URL` | `https://xxxxx.supabase.co` |
| `SUPABASE_KEY` | `eyJhbGciOiJI...` |
| `DASH_USER` | `admin` |
| `DASH_PASSWORD` | `your_secure_password` |

## 6. データアップロード

環境変数設定後、以下を実行：

```bash
cd kamikome-dashboard
python scripts/upload_data.py
```

## トラブルシューティング

### RLSエラー
Row Level Security が原因でデータ挿入できない場合：
- Supabase Dashboard → Authentication → Policies
- `god_comments` テーブルのポリシーを確認

### 接続エラー
- `SUPABASE_URL` と `SUPABASE_KEY` が正しいか確認
- Supabase プロジェクトがアクティブか確認（無料枠は7日間非アクティブで一時停止）

