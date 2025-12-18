# -*- coding: utf-8 -*-
"""
データベース接続モジュール - Supabase / BigQuery / ローカルCSV 対応
=================================================================
優先順位:
1. リポジトリ内のCSVファイル（Streamlit Cloud用）
2. ローカルExcelファイル（ローカル開発用）
3. クラウドDB（Supabase/BigQuery）
"""

import os
import pandas as pd
from pathlib import Path
from typing import Optional

# 環境変数でデータベースタイプを判定
DB_TYPE = os.getenv('DB_TYPE', 'local').lower()

# このファイルのディレクトリを基準にパスを取得
BASE_DIR = Path(__file__).parent


def get_data(use_local: bool = True) -> pd.DataFrame:
    """
    データを取得（自動的に最適なソースを選択）
    
    優先順位:
    1. リポジトリ内CSV（data/god_comments.csv）
    2. ローカルExcel
    3. クラウドDB
    
    Returns:
        pd.DataFrame: データ
    """
    
    # 1. リポジトリ内のCSVを最優先（Streamlit Cloud対応）
    csv_path = BASE_DIR / 'data' / 'god_comments.csv'
    if csv_path.exists():
        try:
            df = pd.read_csv(csv_path, encoding='utf-8-sig')
            print(f"✅ CSVから読み込み: {len(df)}行")
            return df
        except Exception as e:
            print(f"CSV読み込みエラー: {e}")
    
    # 2. ローカルExcelファイル
    local_excel_paths = [
        Path('D:/fastmoss4/kamikome/god_comments_with_roles.xlsx'),
        BASE_DIR.parent / 'kamikome' / 'god_comments_with_roles.xlsx',
        Path(os.getenv('LOCAL_DATA_PATH', ''))
    ]
    
    for excel_path in local_excel_paths:
        if excel_path and excel_path.exists():
            try:
                df = pd.read_excel(excel_path)
                print(f"✅ Excelから読み込み: {len(df)}行")
                return df
            except Exception as e:
                print(f"Excel読み込みエラー ({excel_path}): {e}")
    
    # 3. クラウドDB
    if DB_TYPE == 'bigquery':
        return _fetch_bigquery_data()
    elif DB_TYPE == 'supabase':
        return _fetch_supabase_data()
    
    print("⚠️ データソースが見つかりません")
    return pd.DataFrame()


def _fetch_supabase_data() -> pd.DataFrame:
    """Supabaseから全データ取得"""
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
        
        query = "SELECT * FROM god_comments ORDER BY id"
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception as e:
        print(f"Supabase接続エラー: {e}")
        return pd.DataFrame()


def _fetch_bigquery_data() -> pd.DataFrame:
    """BigQueryから全データ取得"""
    try:
        from google.cloud import bigquery
        
        client = bigquery.Client()
        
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
        print(f"BigQuery接続エラー: {e}")
        return pd.DataFrame()


def get_data_summary() -> dict:
    """
    データの基本統計を取得
    """
    df = get_data()
    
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
    
    if 'AI_大分類' in df.columns:
        summary['emotions'] = df['AI_大分類'].value_counts().to_dict()
    else:
        summary['emotions'] = {}
    
    if '役割_上位' in df.columns:
        summary['roles'] = df['役割_上位'].value_counts().to_dict()
    else:
        summary['roles'] = {}
    
    return summary
