"""
BigQuery データベース接続モジュール
"""

import os
import pandas as pd
from functools import lru_cache
from google.cloud import bigquery
from google.oauth2 import service_account

# 環境変数から接続情報を取得
GOOGLE_PROJECT_ID = os.environ.get("GOOGLE_PROJECT_ID")
GOOGLE_CREDENTIALS_JSON = os.environ.get("GOOGLE_CREDENTIALS_JSON")
BIGQUERY_DATASET = os.environ.get("BIGQUERY_DATASET", "kamikome")
BIGQUERY_TABLE = os.environ.get("BIGQUERY_TABLE", "god_comments")


def get_bigquery_client() -> bigquery.Client:
    """BigQueryクライアントを取得"""
    if GOOGLE_CREDENTIALS_JSON:
        # JSON文字列から認証情報を作成（Render等のクラウド環境用）
        import json
        credentials_info = json.loads(GOOGLE_CREDENTIALS_JSON)
        credentials = service_account.Credentials.from_service_account_info(credentials_info)
        return bigquery.Client(credentials=credentials, project=GOOGLE_PROJECT_ID)
    else:
        # デフォルト認証（ローカル開発用: gcloud auth application-default login）
        return bigquery.Client(project=GOOGLE_PROJECT_ID)


@lru_cache(maxsize=1)
def get_all_data() -> pd.DataFrame:
    """全データを取得（キャッシュ付き）"""
    client = get_bigquery_client()
    
    query = f"""
    SELECT *
    FROM `{GOOGLE_PROJECT_ID}.{BIGQUERY_DATASET}.{BIGQUERY_TABLE}`
    """
    
    df = client.query(query).to_dataframe()
    
    # 日付型に変換
    if 'post_date' in df.columns:
        df['post_date'] = pd.to_datetime(df['post_date'])
    
    return df


def refresh_data():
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
    
    if ai_category:
        df = df[df['ai_category'] == ai_category]
    
    if role_upper:
        df = df[df['role_upper'] == role_upper]
    
    if account_name:
        df = df[df['account_name'] == account_name]
    
    if date_from:
        df = df[df['post_date'] >= pd.to_datetime(date_from)]
    
    if date_to:
        df = df[df['post_date'] <= pd.to_datetime(date_to)]
    
    return df


def get_summary_stats() -> dict:
    """サマリー統計を取得"""
    df = get_all_data()
    
    return {
        'total_comments': len(df),
        'total_likes': df['god_comment_likes'].sum() if 'god_comment_likes' in df.columns else 0,
        'avg_likes': df['god_comment_likes'].mean() if 'god_comment_likes' in df.columns else 0,
        'max_likes': df['god_comment_likes'].max() if 'god_comment_likes' in df.columns else 0,
        'median_likes': df['god_comment_likes'].median() if 'god_comment_likes' in df.columns else 0,
        'unique_accounts': df['account_name'].nunique() if 'account_name' in df.columns else 0,
        'avg_views': df['views'].mean() if 'views' in df.columns else 0,
        'avg_ai_confidence': df['ai_confidence'].mean() if 'ai_confidence' in df.columns else 0,
    }


def get_category_counts(column: str) -> pd.DataFrame:
    """カテゴリ別のカウントを取得"""
    df = get_all_data()
    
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

