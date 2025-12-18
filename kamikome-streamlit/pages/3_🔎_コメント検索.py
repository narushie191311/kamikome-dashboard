# -*- coding: utf-8 -*-
"""
コメント検索ページ
=================
コメントを検索・フィルタリング
"""

import streamlit as st
import pandas as pd
import os
import sys

# 親ディレクトリをパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import get_data


@st.cache_data(ttl=3600)
def load_data():
    """データ読み込み"""
    return get_data(use_local=True)


def main():
    st.title("🔎 コメント検索")
    st.markdown("キーワードや条件でコメントを検索できます。")
    
    # データ読み込み
    with st.spinner('データを読み込み中...'):
        df = load_data()
    
    if df.empty:
        st.error("データがありません")
        return
    
    # 検索条件
    st.sidebar.title("🔧 検索条件")
    
    # キーワード検索
    keyword = st.sidebar.text_input("キーワード検索", "")
    
    # 感情フィルター
    if 'AI_大分類' in df.columns:
        emotions = ['すべて'] + list(df['AI_大分類'].dropna().unique())
        selected_emotion = st.sidebar.selectbox('感情分類', emotions)
    else:
        selected_emotion = 'すべて'
    
    # 役割フィルター
    if '役割_上位' in df.columns:
        roles = ['すべて'] + list(df['役割_上位'].dropna().unique())
        selected_role = st.sidebar.selectbox('役割', roles)
    else:
        selected_role = 'すべて'
    
    # いいね数フィルター
    if '神コメいいね数' in df.columns:
        min_likes = int(df['神コメいいね数'].min())
        max_likes = int(df['神コメいいね数'].max())
        likes_range = st.sidebar.slider(
            'いいね数の範囲',
            min_likes, max_likes,
            (min_likes, max_likes)
        )
    else:
        likes_range = None
    
    # フィルタリング実行
    filtered_df = df.copy()
    
    if keyword:
        if 'コメント内容' in filtered_df.columns:
            filtered_df = filtered_df[
                filtered_df['コメント内容'].str.contains(keyword, na=False, case=False)
            ]
    
    if selected_emotion != 'すべて':
        filtered_df = filtered_df[filtered_df['AI_大分類'] == selected_emotion]
    
    if selected_role != 'すべて':
        filtered_df = filtered_df[filtered_df['役割_上位'] == selected_role]
    
    if likes_range and '神コメいいね数' in filtered_df.columns:
        filtered_df = filtered_df[
            (filtered_df['神コメいいね数'] >= likes_range[0]) &
            (filtered_df['神コメいいね数'] <= likes_range[1])
        ]
    
    # 結果表示
    st.subheader(f"📋 検索結果: {len(filtered_df):,}件")
    
    # ソート
    sort_options = {
        'いいね数（降順）': ('神コメいいね数', False),
        'いいね数（昇順）': ('神コメいいね数', True),
    }
    
    if '神コメいいね数' in filtered_df.columns:
        sort_by = st.selectbox("並び替え", list(sort_options.keys()))
        sort_col, ascending = sort_options[sort_by]
        filtered_df = filtered_df.sort_values(sort_col, ascending=ascending)
    
    # ページネーション
    page_size = st.selectbox("表示件数", [10, 25, 50, 100], index=1)
    total_pages = max(1, (len(filtered_df) - 1) // page_size + 1)
    page = st.number_input("ページ", min_value=1, max_value=total_pages, value=1)
    
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    
    # 表示列
    display_cols = ['コメント内容', 'AI_大分類', 'AI_細分類', '役割_上位', '役割_細分類', '神コメいいね数', 'アカウント']
    display_cols = [c for c in display_cols if c in filtered_df.columns]
    
    # カード形式で表示
    for idx, row in filtered_df.iloc[start_idx:end_idx].iterrows():
        with st.container():
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**{row.get('コメント内容', 'N/A')}**")
                
                tags = []
                if 'AI_大分類' in row and pd.notna(row['AI_大分類']):
                    emotion = row['AI_大分類']
                    emoji = {'Positive': '😊', 'Negative': '😢', 'Neutral': '😐'}.get(emotion, '📝')
                    tags.append(f"{emoji} {emotion}")
                
                if '役割_上位' in row and pd.notna(row['役割_上位']):
                    tags.append(f"👤 {row['役割_上位']}")
                
                if 'AI_細分類' in row and pd.notna(row['AI_細分類']):
                    tags.append(f"🏷️ {row['AI_細分類']}")
                
                st.markdown(" | ".join(tags))
            
            with col2:
                if '神コメいいね数' in row:
                    st.metric("いいね", f"{int(row['神コメいいね数']):,}")
                if 'アカウント' in row and pd.notna(row['アカウント']):
                    st.caption(f"@{row['アカウント']}")
            
            st.markdown("---")
    
    # ページネーション情報
    st.caption(f"ページ {page} / {total_pages} （{len(filtered_df):,}件中 {start_idx+1}-{min(end_idx, len(filtered_df))}件表示）")
    
    # エクスポート
    st.sidebar.markdown("---")
    if st.sidebar.button("📥 CSVエクスポート"):
        csv = filtered_df.to_csv(index=False, encoding='utf-8-sig')
        st.sidebar.download_button(
            label="ダウンロード",
            data=csv,
            file_name="search_results.csv",
            mime="text/csv"
        )


if __name__ == "__main__":
    main()

