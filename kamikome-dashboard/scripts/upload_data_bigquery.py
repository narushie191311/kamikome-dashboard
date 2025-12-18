"""
Excel データを BigQuery にアップロードするスクリプト
"""

import os
import sys
from pathlib import Path

# 親ディレクトリをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from dotenv import load_dotenv
from google.cloud import bigquery
from google.oauth2 import service_account
import json

# .envファイルから環境変数を読み込み
load_dotenv()

# BigQuery接続情報
GOOGLE_PROJECT_ID = os.environ.get("GOOGLE_PROJECT_ID")
GOOGLE_CREDENTIALS_JSON = os.environ.get("GOOGLE_CREDENTIALS_JSON")
BIGQUERY_DATASET = os.environ.get("BIGQUERY_DATASET", "kamikome")
BIGQUERY_TABLE = os.environ.get("BIGQUERY_TABLE", "god_comments")

# Excelファイルのパス
EXCEL_PATH = Path(__file__).parent.parent.parent / "kamikome" / "god_comments_with_roles.xlsx"


def get_bigquery_client() -> bigquery.Client:
    """BigQueryクライアントを取得"""
    if GOOGLE_CREDENTIALS_JSON:
        credentials_info = json.loads(GOOGLE_CREDENTIALS_JSON)
        credentials = service_account.Credentials.from_service_account_info(credentials_info)
        return bigquery.Client(credentials=credentials, project=GOOGLE_PROJECT_ID)
    else:
        return bigquery.Client(project=GOOGLE_PROJECT_ID)


def load_excel_data() -> pd.DataFrame:
    """Excelファイルを読み込み"""
    print(f"📂 Excelファイル読み込み中: {EXCEL_PATH}")
    
    if not EXCEL_PATH.exists():
        raise FileNotFoundError(f"Excelファイルが見つかりません: {EXCEL_PATH}")
    
    df = pd.read_excel(EXCEL_PATH)
    print(f"   行数: {len(df)}, 列数: {len(df.columns)}")
    return df


def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    """DataFrameをBigQuery用の形式に変換"""
    
    # カラム名マッピング（日本語 → 英語）
    column_mapping = {
        'T': 't',
        '詳細': 'detail',
        '再生数': 'views',
        'お気に入り': 'favorites',
        '共有': 'shares',
        'コメント': 'comments_count',
        '保存': 'saves',
        '日付': 'post_date',
        'アカウント名': 'account_name',
        '男': 'male_ratio',
        '女': 'female_ratio',
        '要約': 'summary',
        '分類': 'category',
        '感情': 'emotion',
        'いいね1000以上の神コメ（ショートドラマに限らず）': 'god_comment',
        '神コメいいね数': 'god_comment_likes',
        '神コメ_感情分類_改善': 'emotion_classification',
        '神コメ_感情信頼度': 'emotion_confidence',
        '感情_カテゴリ_改善': 'emotion_category',
        '分類_統合_改善': 'category_integrated',
        '神コメ_AI分類_全件': 'ai_classification',
        '神コメ_AI信頼度_全件': 'ai_confidence',
        '辞書_大分類': 'dict_category',
        'AI_大分類': 'ai_category',
        '役割_上位': 'role_upper',
        '役割_細分類': 'role_detail'
    }
    
    # カラム名を変換
    df_renamed = df.rename(columns=column_mapping)
    
    # 存在するカラムのみ選択
    valid_columns = [col for col in column_mapping.values() if col in df_renamed.columns]
    df_selected = df_renamed[valid_columns].copy()
    
    # 日付型の変換
    if 'post_date' in df_selected.columns:
        df_selected['post_date'] = pd.to_datetime(df_selected['post_date']).dt.date
    
    print(f"📝 変換完了: {len(df_selected)} レコード")
    return df_selected


def create_dataset_if_not_exists(client: bigquery.Client):
    """データセットがなければ作成"""
    dataset_id = f"{GOOGLE_PROJECT_ID}.{BIGQUERY_DATASET}"
    
    try:
        client.get_dataset(dataset_id)
        print(f"✅ データセット '{BIGQUERY_DATASET}' は既に存在します")
    except Exception:
        dataset = bigquery.Dataset(dataset_id)
        dataset.location = "asia-northeast1"  # 東京リージョン
        client.create_dataset(dataset, exists_ok=True)
        print(f"✅ データセット '{BIGQUERY_DATASET}' を作成しました")


def upload_to_bigquery(client: bigquery.Client, df: pd.DataFrame):
    """BigQueryにデータをアップロード"""
    
    table_id = f"{GOOGLE_PROJECT_ID}.{BIGQUERY_DATASET}.{BIGQUERY_TABLE}"
    
    print(f"🚀 BigQueryへアップロード開始...")
    print(f"   テーブル: {table_id}")
    
    # テーブル設定
    job_config = bigquery.LoadJobConfig(
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,  # 既存データを置き換え
        autodetect=True  # スキーマ自動検出
    )
    
    # アップロード
    job = client.load_table_from_dataframe(df, table_id, job_config=job_config)
    job.result()  # 完了まで待機
    
    # 結果確認
    table = client.get_table(table_id)
    print(f"✅ アップロード完了: {table.num_rows} 行")


def verify_upload(client: bigquery.Client):
    """アップロード結果を確認"""
    print("\n📊 アップロード結果確認...")
    
    # 総レコード数
    query = f"""
    SELECT COUNT(*) as total_count
    FROM `{GOOGLE_PROJECT_ID}.{BIGQUERY_DATASET}.{BIGQUERY_TABLE}`
    """
    result = client.query(query).to_dataframe()
    print(f"   総レコード数: {result['total_count'].values[0]}")
    
    # AI分類別の件数
    query = f"""
    SELECT ai_category, COUNT(*) as count
    FROM `{GOOGLE_PROJECT_ID}.{BIGQUERY_DATASET}.{BIGQUERY_TABLE}`
    GROUP BY ai_category
    """
    result = client.query(query).to_dataframe()
    print("   AI分類別件数:")
    for _, row in result.iterrows():
        print(f"      {row['ai_category']}: {row['count']}")


def main():
    """メイン処理"""
    print("=" * 50)
    print("📤 神コメントデータ BigQuery アップロード")
    print("=" * 50)
    
    if not GOOGLE_PROJECT_ID:
        print("❌ 環境変数 GOOGLE_PROJECT_ID が設定されていません")
        print("\n設定方法:")
        print("  1. .envファイルに GOOGLE_PROJECT_ID=your-project-id を追加")
        print("  2. gcloud auth application-default login を実行")
        sys.exit(1)
    
    try:
        # BigQueryクライアント作成
        client = get_bigquery_client()
        print(f"✅ BigQuery接続成功 (プロジェクト: {GOOGLE_PROJECT_ID})")
        
        # データセット作成
        create_dataset_if_not_exists(client)
        
        # Excelデータ読み込み
        df = load_excel_data()
        
        # データ変換
        df_transformed = transform_data(df)
        
        # アップロード
        upload_to_bigquery(client, df_transformed)
        
        # 確認
        verify_upload(client)
        
        print("\n🎉 全ての処理が完了しました！")
        
    except Exception as e:
        print(f"\n❌ エラー: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

