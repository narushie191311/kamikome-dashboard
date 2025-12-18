"""
Excel データを Supabase にアップロードするスクリプト
"""

import os
import sys
from pathlib import Path

# 親ディレクトリをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from dotenv import load_dotenv
from supabase import create_client, Client

# .envファイルから環境変数を読み込み
load_dotenv()

# Supabase接続情報
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

# Excelファイルのパス
EXCEL_PATH = Path(__file__).parent.parent.parent / "kamikome" / "god_comments_with_roles.xlsx"


def create_supabase_client() -> Client:
    """Supabaseクライアントを作成"""
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError(
            "環境変数 SUPABASE_URL と SUPABASE_KEY を設定してください。\n"
            ".envファイルを作成するか、環境変数を直接設定してください。"
        )
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def load_excel_data() -> pd.DataFrame:
    """Excelファイルを読み込み"""
    print(f"📂 Excelファイル読み込み中: {EXCEL_PATH}")
    
    if not EXCEL_PATH.exists():
        raise FileNotFoundError(f"Excelファイルが見つかりません: {EXCEL_PATH}")
    
    df = pd.read_excel(EXCEL_PATH)
    print(f"   行数: {len(df)}, 列数: {len(df.columns)}")
    return df


def transform_data(df: pd.DataFrame) -> list[dict]:
    """DataFrameをSupabase用の形式に変換"""
    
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
        df_selected['post_date'] = pd.to_datetime(df_selected['post_date']).dt.strftime('%Y-%m-%d')
    
    # NaN を None に変換
    df_selected = df_selected.where(pd.notna(df_selected), None)
    
    # 辞書のリストに変換
    records = df_selected.to_dict(orient='records')
    
    print(f"📝 変換完了: {len(records)} レコード")
    return records


def upload_to_supabase(client: Client, records: list[dict], batch_size: int = 100):
    """Supabaseにデータをアップロード"""
    
    print(f"🚀 Supabaseへアップロード開始...")
    
    # 既存データを削除（オプション）
    print("   既存データを削除中...")
    client.table("god_comments").delete().neq("id", 0).execute()
    
    # バッチでアップロード
    total = len(records)
    uploaded = 0
    
    for i in range(0, total, batch_size):
        batch = records[i:i + batch_size]
        
        try:
            response = client.table("god_comments").insert(batch).execute()
            uploaded += len(batch)
            print(f"   進捗: {uploaded}/{total} ({uploaded/total*100:.1f}%)")
        except Exception as e:
            print(f"   エラー発生（バッチ {i//batch_size + 1}）: {e}")
            # エラーがあっても続行
            continue
    
    print(f"✅ アップロード完了: {uploaded}/{total} レコード")


def verify_upload(client: Client):
    """アップロード結果を確認"""
    print("\n📊 アップロード結果確認...")
    
    # 総レコード数
    response = client.table("god_comments").select("id", count="exact").execute()
    print(f"   総レコード数: {response.count}")
    
    # AI分類別の件数
    response = client.table("god_comments").select("ai_category").execute()
    df = pd.DataFrame(response.data)
    if not df.empty:
        counts = df['ai_category'].value_counts()
        print("   AI分類別件数:")
        for cat, count in counts.items():
            print(f"      {cat}: {count}")


def main():
    """メイン処理"""
    print("=" * 50)
    print("📤 神コメントデータ Supabase アップロード")
    print("=" * 50)
    
    try:
        # Supabaseクライアント作成
        client = create_supabase_client()
        print("✅ Supabase接続成功")
        
        # Excelデータ読み込み
        df = load_excel_data()
        
        # データ変換
        records = transform_data(df)
        
        # アップロード
        upload_to_supabase(client, records)
        
        # 確認
        verify_upload(client)
        
        print("\n🎉 全ての処理が完了しました！")
        
    except Exception as e:
        print(f"\n❌ エラー: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

