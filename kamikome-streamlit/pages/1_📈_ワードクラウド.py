# -*- coding: utf-8 -*-
"""
ワードクラウド分析ページ
=======================
コメントテキストからワードクラウドを生成
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from collections import Counter
import re
import os
import sys

# 親ディレクトリをパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import get_data

# 日本語フォント設定
FONT_PATH = None
for font in ['C:/Windows/Fonts/yugothb.ttc', 'C:/Windows/Fonts/msgothic.ttc', 
             '/usr/share/fonts/truetype/fonts-japanese-gothic.ttf']:
    if os.path.exists(font):
        FONT_PATH = font
        break

# Matplotlib日本語フォント設定
plt.rcParams['font.family'] = 'Yu Gothic' if 'yugothb' in str(FONT_PATH) else 'MS Gothic'

# ストップワード
STOP_WORDS = {
    'の', 'に', 'は', 'を', 'た', 'が', 'で', 'て', 'と', 'し', 'れ', 'さ',
    'ある', 'いる', 'も', 'する', 'から', 'な', 'こと', 'として', 'い', 'や',
    'など', 'なっ', 'ない', 'この', 'ため', 'その', 'あっ', 'よう', 'また',
    'もの', 'という', 'あり', 'まで', 'られ', 'なる', 'へ', 'か', 'だ', 'これ',
    'によって', 'により', 'ん', 'www', 'ー', '笑', 'って', 'てる', 'ます',
    'です', 'よ', 'ね', 'わ', 'けど', 'それ', 'あの', 'この', 'その', 'どの'
}


@st.cache_data(ttl=3600)
def load_data():
    """データ読み込み"""
    return get_data(use_local=True)


def extract_words(text: str) -> list:
    """
    テキストから単語を抽出
    janomeがない場合は簡易的な分割を使用
    """
    try:
        from janome.tokenizer import Tokenizer
        t = Tokenizer()
        words = []
        for token in t.tokenize(str(text)):
            pos = token.part_of_speech.split(',')[0]
            if pos in ['名詞', '動詞', '形容詞']:
                word = token.base_form
                if len(word) > 1 and word not in STOP_WORDS:
                    words.append(word)
        return words
    except ImportError:
        # janomeがない場合は正規表現で分割
        words = re.findall(r'[ぁ-んァ-ン一-龥]+', str(text))
        return [w for w in words if len(w) > 1 and w not in STOP_WORDS]


def create_wordcloud(words: list, title: str = "ワードクラウド"):
    """ワードクラウドを生成"""
    if not words:
        return None
    
    word_freq = Counter(words)
    
    if FONT_PATH:
        wc = WordCloud(
            font_path=FONT_PATH,
            width=800,
            height=400,
            background_color='white',
            max_words=100,
            colormap='viridis'
        )
    else:
        wc = WordCloud(
            width=800,
            height=400,
            background_color='white',
            max_words=100,
            colormap='viridis'
        )
    
    wc.generate_from_frequencies(word_freq)
    
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(wc, interpolation='bilinear')
    ax.axis('off')
    ax.set_title(title, fontsize=14, fontweight='bold')
    plt.tight_layout()
    
    return fig


def main():
    st.title("☁️ ワードクラウド分析")
    st.markdown("コメントテキストからワードクラウドを生成します。")
    
    # データ読み込み
    with st.spinner('データを読み込み中...'):
        df = load_data()
    
    if df.empty or 'コメント内容' not in df.columns:
        st.error("コメントデータがありません")
        return
    
    # サイドバー設定
    st.sidebar.title("⚙️ ワードクラウド設定")
    
    max_words = st.sidebar.slider("最大単語数", 50, 200, 100)
    
    analysis_type = st.sidebar.radio(
        "分析タイプ",
        ["全体", "感情別", "役割別", "感情×役割マトリックス"]
    )
    
    # 全体ワードクラウド
    if analysis_type == "全体":
        st.subheader("📊 全体のワードクラウド")
        
        with st.spinner('単語を抽出中...'):
            all_words = []
            for text in df['コメント内容'].dropna():
                all_words.extend(extract_words(text))
        
        fig = create_wordcloud(all_words, "全コメントのワードクラウド")
        if fig:
            st.pyplot(fig)
            plt.close(fig)
        
        # 頻出単語ランキング
        st.subheader("📈 頻出単語トップ30")
        word_freq = Counter(all_words).most_common(30)
        freq_df = pd.DataFrame(word_freq, columns=['単語', '出現回数'])
        st.dataframe(freq_df, use_container_width=True)
    
    # 感情別ワードクラウド
    elif analysis_type == "感情別":
        st.subheader("😊 感情別ワードクラウド")
        
        if 'AI_大分類' not in df.columns:
            st.warning("感情分類データがありません")
            return
        
        emotions = df['AI_大分類'].dropna().unique()
        
        cols = st.columns(len(emotions))
        for i, emotion in enumerate(emotions):
            with cols[i]:
                st.markdown(f"**{emotion}**")
                emotion_df = df[df['AI_大分類'] == emotion]
                words = []
                for text in emotion_df['コメント内容'].dropna():
                    words.extend(extract_words(text))
                
                fig = create_wordcloud(words, emotion)
                if fig:
                    st.pyplot(fig)
                    plt.close(fig)
    
    # 役割別ワードクラウド
    elif analysis_type == "役割別":
        st.subheader("👤 役割別ワードクラウド")
        
        if '役割_上位' not in df.columns:
            st.warning("役割データがありません")
            return
        
        top_n = st.sidebar.slider("表示する役割数", 3, 10, 6)
        top_roles = df['役割_上位'].value_counts().head(top_n).index.tolist()
        
        n_cols = 3
        n_rows = (top_n + n_cols - 1) // n_cols
        
        for row in range(n_rows):
            cols = st.columns(n_cols)
            for col_idx in range(n_cols):
                role_idx = row * n_cols + col_idx
                if role_idx < len(top_roles):
                    role = top_roles[role_idx]
                    with cols[col_idx]:
                        st.markdown(f"**{role}**")
                        role_df = df[df['役割_上位'] == role]
                        words = []
                        for text in role_df['コメント内容'].dropna():
                            words.extend(extract_words(text))
                        
                        fig = create_wordcloud(words, role)
                        if fig:
                            st.pyplot(fig)
                            plt.close(fig)
    
    # 感情×役割マトリックス
    else:
        st.subheader("🔢 感情×役割 ワードクラウドマトリックス")
        
        if 'AI_大分類' not in df.columns or '役割_上位' not in df.columns:
            st.warning("感情・役割データがありません")
            return
        
        n_emotions = st.sidebar.slider("感情カテゴリ数", 2, 5, 3)
        n_roles = st.sidebar.slider("役割カテゴリ数", 2, 6, 4)
        
        emotions = df['AI_大分類'].dropna().unique()[:n_emotions]
        top_roles = df['役割_上位'].value_counts().head(n_roles).index.tolist()
        
        # マトリックス表示
        st.markdown("**行: 役割、列: 感情**")
        
        for role in top_roles:
            st.markdown(f"### {role}")
            cols = st.columns(len(emotions))
            
            for i, emotion in enumerate(emotions):
                with cols[i]:
                    st.caption(emotion)
                    subset = df[(df['役割_上位'] == role) & (df['AI_大分類'] == emotion)]
                    
                    if len(subset) > 0:
                        words = []
                        for text in subset['コメント内容'].dropna():
                            words.extend(extract_words(text))
                        
                        if words:
                            fig = create_wordcloud(words[:max_words], f"{role}×{emotion}")
                            if fig:
                                st.pyplot(fig)
                                plt.close(fig)
                        else:
                            st.info("単語なし")
                    else:
                        st.info("データなし")
            
            st.markdown("---")


if __name__ == "__main__":
    main()

