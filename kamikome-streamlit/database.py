# -*- coding: utf-8 -*-
"""
データベース接続モジュール - Supabase / BigQuery 対応
=====================================================
環境変数 DB_TYPE で切り替え可能：
- DB_TYPE=supabase (デフォルト)
- DB_TYPE=bigquery
"""

import os
import pandas as pd
from typing import Optional

# 環境変数でデータベースタイプを判定
DB_TYPE = os.getenv('DB_TYPE', 'supabase').lower()


def get_connection():
    """
    データベース接続を取得
    DB_TYPE 環境変数に応じて適切な接続を返す
    """
    if DB_TYPE == 'bigquery':
        return _get_bigquery_connection()
    else:
        return _get_supabase_connection()


def _get_supabase_connection():
    """Supabase PostgreSQL 接続"""
    try:
        import psycopg2
        
        database_url = os.getenv('DATABASE_URL')
        
        if database_url:
            conn = psycopg2.connect(database_url)
        else:
            conn = psycopg2.connect(
                host=os.getenv('SUPABASE_HOST'),
                database=os.getenv('SUPABASE_DB', 'postgres'),
                user=os.getenv('SUPABASE_USER', 'postgres'),
                password=os.getenv('SUPABASE_PASSWORD'),
                port=os.getenv('SUPABASE_PORT', '5432')
            )
        return conn
    except Exception as e:
        print(f"Supabase接続エラー: {e}")
        return None


def _get_bigquery_connection():
    """BigQuery 接続（クライアントを返す）"""
    try:
        from google.cloud import bigquery
        
        # 認証情報のパスが環境変数で指定されていれば使用
        credentials_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
        if credentials_path:
            client = bigquery.Client()
        else:
            # デフォルト認証を使用
            client = bigquery.Client()
        return client
    except Exception as e:
        print(f"BigQuery接続エラー: {e}")
        return None


def fetch_all_data() -> pd.DataFrame:
    """
    全データを取得
    
    Returns:
        pd.DataFrame: 全コメントデータ
    """
    if DB_TYPE == 'bigquery':
        return _fetch_bigquery_data()
    else:
        return _fetch_supabase_data()


def _fetch_supabase_data() -> pd.DataFrame:
    """Supabaseから全データ取得"""
    conn = _get_supabase_connection()
    if conn is None:
        return pd.DataFrame()
    
    try:
        query = "SELECT * FROM god_comments ORDER BY id"
        df = pd.read_sql(query, conn)
        return df
    except Exception as e:
        print(f"Supabaseデータ取得エラー: {e}")
        return pd.DataFrame()
    finally:
        conn.close()


def _fetch_bigquery_data() -> pd.DataFrame:
    """BigQueryから全データ取得"""
    client = _get_bigquery_connection()
    if client is None:
        return pd.DataFrame()
    
    try:
        project_id = os.getenv('BIGQUERY_PROJECT_ID', 'your-project-id')
        dataset_id = os.getenv('BIGQUERY_DATASET_ID', 'kamikome_data')
        table_id = os.getenv('BIGQUERY_TABLE_ID', 'god_comments')
        
        query = f"""
        SELECT * FROM `{project_id}.{dataset_id}.{table_id}`
        ORDER BY id
        """
        df = client.query(query).to_dataframe()
        return df
    except Exception as e:
        print(f"BigQueryデータ取得エラー: {e}")
        return pd.DataFrame()


def get_data_summary() -> dict:
    """
    データの基本統計を取得
    
    Returns:
        dict: 統計情報
    """
    df = fetch_all_data()
    
    if df.empty:
        return {
            'total_comments': 0,
            'unique_accounts': 0,
            'avg_likes': 0,
            'emotions': {},
            'roles': {}
        }
    
    summary = {
        'total_comments': len(df),
        'unique_accounts': df['アカウント'].nunique() if 'アカウント' in df.columns else 0,
        'avg_likes': df['神コメいいね数'].mean() if '神コメいいね数' in df.columns else 0,
    }
    
    # 感情分布
    if 'AI_大分類' in df.columns:
        summary['emotions'] = df['AI_大分類'].value_counts().to_dict()
    else:
        summary['emotions'] = {}
    
    # 役割分布
    if '役割_上位' in df.columns:
        summary['roles'] = df['役割_上位'].value_counts().to_dict()
    else:
        summary['roles'] = {}
    
    return summary


# ローカルテスト用：Excelファイルから直接読み込み
def load_local_data(file_path: str = None) -> pd.DataFrame:
    """
    ローカルExcelファイルからデータ読み込み（テスト用）
    
    Args:
        file_path: Excelファイルのパス
        
    Returns:
        pd.DataFrame: 読み込んだデータ
    """
    if file_path is None:
        # デフォルトパス
        file_path = os.getenv(
            'LOCAL_DATA_PATH',
            'D:/fastmoss4/kamikome/god_comments_with_roles.xlsx'
        )
    
    try:
        df = pd.read_excel(file_path)
        return df
    except Exception as e:
        print(f"ローカルファイル読み込みエラー: {e}")
        return pd.DataFrame()


def get_data(use_local: bool = False) -> pd.DataFrame:
    """
    データを取得（ローカル/クラウド切り替え可能）
    
    Args:
        use_local: True の場合はローカルファイルから読み込み
        
    Returns:
        pd.DataFrame: データ
    """
    # 環境変数でローカルモードを指定可能
    if os.getenv('USE_LOCAL_DATA', 'false').lower() == 'true':
        use_local = True
    
    if use_local:
        return load_local_data()
    else:
        df = fetch_all_data()
        # クラウドからデータが取得できない場合はローカルにフォールバック
        if df.empty:
            print("クラウドデータが空のため、ローカルファイルから読み込みます...")
            return load_local_data()
        return df

