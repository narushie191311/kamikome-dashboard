"""
データベース接続モジュール（Supabase / BigQuery 切り替え対応）

環境変数 DATABASE_TYPE で切り替え:
- "supabase" (デフォルト): Supabase PostgreSQL
- "bigquery": Google BigQuery
"""

import os

# データベースタイプを環境変数から取得
DATABASE_TYPE = os.environ.get("DATABASE_TYPE", "supabase").lower()

if DATABASE_TYPE == "bigquery":
    # BigQuery版をインポート
    from database_bigquery import (
        get_all_data,
        refresh_data,
        get_filtered_data,
        get_summary_stats,
        get_category_counts,
        get_numeric_columns,
        get_categorical_columns
    )
    print("📊 Database: BigQuery")
else:
    # Supabase版（デフォルト）
    import pandas as pd
    from functools import lru_cache
    from supabase import create_client, Client

    # 環境変数から接続情報を取得
    SUPABASE_URL = os.environ.get("SUPABASE_URL")
    SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

    def get_supabase_client() -> Client:
        """Supabaseクライアントを取得（シングルトン）"""
        if not SUPABASE_URL or not SUPABASE_KEY:
            raise ValueError(
                "環境変数 SUPABASE_URL と SUPABASE_KEY が設定されていません"
            )
        return create_client(SUPABASE_URL, SUPABASE_KEY)

    @lru_cache(maxsize=1)
    def get_all_data() -> pd.DataFrame:
        """全データを取得（キャッシュ付き）"""
        client = get_supabase_client()
        response = client.table("god_comments").select("*").execute()
        df = pd.DataFrame(response.data)
        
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
    
    print("📊 Database: Supabase")
