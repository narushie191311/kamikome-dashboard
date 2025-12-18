"""
データベース接続モジュール（CSV / Supabase / BigQuery 対応）

優先順位:
1. リポジトリ内CSV（data/god_comments.csv）- クラウドデプロイ用
2. ローカルExcel - 開発用
3. Supabase / BigQuery - 本番用

環境変数 DATABASE_TYPE で切り替え:
- "local" (デフォルト): CSVまたはExcel
- "supabase": Supabase PostgreSQL
- "bigquery": Google BigQuery
"""

import os
import pandas as pd
from functools import lru_cache
from pathlib import Path

# データベースタイプを環境変数から取得
DATABASE_TYPE = os.environ.get("DATABASE_TYPE", "local").lower()

# このファイルのディレクトリ
BASE_DIR = Path(__file__).parent

# 日本語列名 → 英語列名のマッピング
COLUMN_MAPPING = {
    'コメント内容': 'comment_content',
    'AI_大分類': 'ai_category',
    'AI_細分類': 'ai_subcategory',
    '役割_上位': 'role_upper',
    '役割_細分類': 'role_subcategory',
    '神コメいいね数': 'god_comment_likes',
    'アカウント': 'account_name',
    '再生数': 'views',
    'いいね数': 'favorites',
    '投稿日': 'post_date',
}


def _load_from_csv() -> pd.DataFrame:
    """リポジトリ内のCSVから読み込み"""
    csv_path = BASE_DIR / 'data' / 'god_comments.csv'
    if csv_path.exists():
        try:
            df = pd.read_csv(csv_path, encoding='utf-8-sig')
            print(f"✅ CSV読み込み成功: {len(df)}行")
            return df
        except Exception as e:
            print(f"CSV読み込みエラー: {e}")
    return None


def _load_from_excel() -> pd.DataFrame:
    """ローカルExcelから読み込み"""
    excel_paths = [
        Path('D:/fastmoss4/kamikome/god_comments_with_roles.xlsx'),
        BASE_DIR.parent / 'kamikome' / 'god_comments_with_roles.xlsx',
    ]
    
    for path in excel_paths:
        if path.exists():
            try:
                df = pd.read_excel(path)
                print(f"✅ Excel読み込み成功: {len(df)}行")
                return df
            except Exception as e:
                print(f"Excel読み込みエラー ({path}): {e}")
    return None


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """列名を正規化（日本語→英語マッピング適用）"""
    # マッピングがあれば適用
    df = df.rename(columns=COLUMN_MAPPING)
    
    # 日付型に変換
    if 'post_date' in df.columns:
        df['post_date'] = pd.to_datetime(df['post_date'], errors='coerce')
    
    return df


@lru_cache(maxsize=1)
def get_all_data() -> pd.DataFrame:
    """
    全データを取得（キャッシュ付き）
    
    優先順位: CSV → Excel → Supabase/BigQuery
    """
    df = None
    
    # 1. CSV優先
    df = _load_from_csv()
    
    # 2. Excel
    if df is None:
        df = _load_from_excel()
    
    # 3. クラウドDB
    if df is None:
        if DATABASE_TYPE == "bigquery":
            df = _load_from_bigquery()
        elif DATABASE_TYPE == "supabase":
            df = _load_from_supabase()
    
    # データなし
    if df is None:
        print("⚠️ データソースが見つかりません")
        return pd.DataFrame()
    
    # 列名を正規化
    df = _normalize_columns(df)
    
    return df


def _load_from_supabase() -> pd.DataFrame:
    """Supabaseから読み込み"""
    try:
        from supabase import create_client
        
        url = os.environ.get("SUPABASE_URL")
        key = os.environ.get("SUPABASE_KEY")
        
        if not url or not key:
            print("⚠️ SUPABASE_URL/KEY が未設定")
            return None
        
        client = create_client(url, key)
        response = client.table("god_comments").select("*").execute()
        df = pd.DataFrame(response.data)
        print(f"✅ Supabase読み込み成功: {len(df)}行")
        return df
    except Exception as e:
        print(f"Supabase読み込みエラー: {e}")
        return None


def _load_from_bigquery() -> pd.DataFrame:
    """BigQueryから読み込み"""
    try:
        from google.cloud import bigquery
        
        client = bigquery.Client()
        project_id = os.environ.get('BIGQUERY_PROJECT_ID', 'your-project-id')
        dataset_id = os.environ.get('BIGQUERY_DATASET_ID', 'kamikome_data')
        table_id = os.environ.get('BIGQUERY_TABLE_ID', 'god_comments')
        
        query = f"SELECT * FROM `{project_id}.{dataset_id}.{table_id}`"
        df = client.query(query).to_dataframe()
        print(f"✅ BigQuery読み込み成功: {len(df)}行")
        return df
    except Exception as e:
        print(f"BigQuery読み込みエラー: {e}")
        return None


def refresh_data() -> pd.DataFrame:
    """キャッシュをクリアしてデータを再取得"""
    get_all_data.cache_clear()
    return get_all_data()


def get_filtered_data(
    ai_category: str = None,
    role_upper: str = None,
    account_name: str = None,
    date_from: str = None,
    date_to: str = None
) -> pd.DataFrame:
    """フィルタリングされたデータを取得"""
    df = get_all_data()
    
    # 日本語列名でも英語列名でも対応
    category_col = 'ai_category' if 'ai_category' in df.columns else 'AI_大分類'
    role_col = 'role_upper' if 'role_upper' in df.columns else '役割_上位'
    account_col = 'account_name' if 'account_name' in df.columns else 'アカウント'
    date_col = 'post_date' if 'post_date' in df.columns else '投稿日'
    
    if ai_category and category_col in df.columns:
        df = df[df[category_col] == ai_category]
    
    if role_upper and role_col in df.columns:
        df = df[df[role_col] == role_upper]
    
    if account_name and account_col in df.columns:
        df = df[df[account_col] == account_name]
    
    if date_from and date_col in df.columns:
        df = df[df[date_col] >= pd.to_datetime(date_from)]
    
    if date_to and date_col in df.columns:
        df = df[df[date_col] <= pd.to_datetime(date_to)]
    
    return df


def get_summary_stats() -> dict:
    """サマリー統計を取得"""
    df = get_all_data()
    
    # 日本語/英語両対応
    likes_col = 'god_comment_likes' if 'god_comment_likes' in df.columns else '神コメいいね数'
    account_col = 'account_name' if 'account_name' in df.columns else 'アカウント'
    views_col = 'views' if 'views' in df.columns else '再生数'
    
    return {
        'total_comments': len(df),
        'total_likes': df[likes_col].sum() if likes_col in df.columns else 0,
        'avg_likes': df[likes_col].mean() if likes_col in df.columns else 0,
        'max_likes': df[likes_col].max() if likes_col in df.columns else 0,
        'median_likes': df[likes_col].median() if likes_col in df.columns else 0,
        'unique_accounts': df[account_col].nunique() if account_col in df.columns else 0,
        'avg_views': df[views_col].mean() if views_col in df.columns else 0,
    }


def get_category_counts(column: str) -> pd.DataFrame:
    """カテゴリ別のカウントを取得"""
    df = get_all_data()
    
    # 列名マッピング（逆方向も対応）
    reverse_mapping = {v: k for k, v in COLUMN_MAPPING.items()}
    
    # 英語名で来たら日本語名も探す
    if column not in df.columns and column in reverse_mapping:
        column = reverse_mapping[column]
    
    if column not in df.columns:
        return pd.DataFrame()
    
    counts = df[column].value_counts().reset_index()
    counts.columns = [column, 'count']
    return counts


def get_numeric_columns() -> list:
    """数値カラムのリストを取得"""
    df = get_all_data()
    return df.select_dtypes(include=['int64', 'float64']).columns.tolist()


def get_categorical_columns() -> list:
    """カテゴリカラムのリストを取得"""
    df = get_all_data()
    return df.select_dtypes(include=['object']).columns.tolist()


print(f"📊 Database Module Loaded (Type: {DATABASE_TYPE})")
