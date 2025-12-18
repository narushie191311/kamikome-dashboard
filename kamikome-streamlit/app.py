# -*- coding: utf-8 -*-
"""
神コメ分析ダッシュボード - Streamlit版
======================================
TikTokの「神コメント」データを可視化・分析するStreamlitアプリ

起動方法:
    streamlit run app.py

機能:
    - データ概要とKPI表示
    - エンゲージメント分析
    - 感情分類分析
    - 役割分析
    - ワードクラウド
    - 時系列分析
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from database import get_data

# ページ設定
st.set_page_config(
    page_title="神コメ分析ダッシュボード",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# カスタムCSS
st.markdown("""
<style>
    /* ダークテーマ風のカスタマイズ */
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1rem 0;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
        padding: 1rem;
        color: white;
    }
    
    .stMetric {
        background-color: rgba(255,255,255,0.05);
        border-radius: 10px;
        padding: 10px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=3600)  # 1時間キャッシュ
def load_data():
    """データを読み込み（キャッシュ付き）"""
    return get_data(use_local=True)  # デフォルトはローカル、クラウド設定時は自動切替


def main():
    """メインアプリケーション"""
    
    # ヘッダー
    st.markdown('<h1 class="main-header">💬 神コメ分析ダッシュボード</h1>', unsafe_allow_html=True)
    
    # データ読み込み
    with st.spinner('データを読み込み中...'):
        df = load_data()
    
    if df.empty:
        st.error("データを読み込めませんでした。データベース接続を確認してください。")
        return
    
    # サイドバー
    st.sidebar.title("🔧 フィルター設定")
    
    # 感情フィルター
    if 'AI_大分類' in df.columns:
        emotions = ['すべて'] + list(df['AI_大分類'].dropna().unique())
        selected_emotion = st.sidebar.selectbox('感情分類', emotions)
        if selected_emotion != 'すべて':
            df = df[df['AI_大分類'] == selected_emotion]
    
    # 役割フィルター
    if '役割_上位' in df.columns:
        roles = ['すべて'] + list(df['役割_上位'].dropna().unique())
        selected_role = st.sidebar.selectbox('役割', roles)
        if selected_role != 'すべて':
            df = df[df['役割_上位'] == selected_role]
    
    # いいね数フィルター
    if '神コメいいね数' in df.columns:
        min_likes = int(df['神コメいいね数'].min())
        max_likes = int(df['神コメいいね数'].max())
        likes_range = st.sidebar.slider(
            'いいね数の範囲',
            min_likes, max_likes,
            (min_likes, max_likes)
        )
        df = df[(df['神コメいいね数'] >= likes_range[0]) & (df['神コメいいね数'] <= likes_range[1])]
    
    st.sidebar.markdown("---")
    st.sidebar.info(f"📊 フィルター後: **{len(df):,}件**")
    
    # ===== メインコンテンツ =====
    
    # KPI セクション
    st.subheader("📈 主要指標")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("総コメント数", f"{len(df):,}")
    with col2:
        unique_accounts = df['アカウント'].nunique() if 'アカウント' in df.columns else 0
        st.metric("ユニークアカウント", f"{unique_accounts:,}")
    with col3:
        avg_likes = df['神コメいいね数'].mean() if '神コメいいね数' in df.columns else 0
        st.metric("平均いいね数", f"{avg_likes:,.1f}")
    with col4:
        total_likes = df['神コメいいね数'].sum() if '神コメいいね数' in df.columns else 0
        st.metric("合計いいね数", f"{total_likes:,}")
    
    st.markdown("---")
    
    # タブで各分析を切り替え
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 概要", "❤️ エンゲージメント", "😊 感情分析", "👤 役割分析", "📅 時系列"
    ])
    
    with tab1:
        show_overview(df)
    
    with tab2:
        show_engagement(df)
    
    with tab3:
        show_emotion_analysis(df)
    
    with tab4:
        show_role_analysis(df)
    
    with tab5:
        show_timeline(df)
    
    # フッター
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: gray;'>"
        "Powered by Streamlit & Plotly | 神コメ分析ダッシュボード"
        "</div>",
        unsafe_allow_html=True
    )


def show_overview(df: pd.DataFrame):
    """概要タブの内容"""
    st.subheader("📊 データ概要")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 感情分布
        if 'AI_大分類' in df.columns:
            emotion_counts = df['AI_大分類'].value_counts()
            fig = px.pie(
                values=emotion_counts.values,
                names=emotion_counts.index,
                title="感情分類の分布",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # 役割分布
        if '役割_上位' in df.columns:
            role_counts = df['役割_上位'].value_counts().head(10)
            fig = px.bar(
                x=role_counts.values,
                y=role_counts.index,
                orientation='h',
                title="役割トップ10",
                labels={'x': 'コメント数', 'y': '役割'},
                color=role_counts.values,
                color_continuous_scale='Viridis'
            )
            fig.update_layout(showlegend=False, yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig, use_container_width=True)
    
    # データサンプル表示
    st.subheader("📋 データサンプル")
    display_cols = ['コメント内容', 'AI_大分類', '役割_上位', '神コメいいね数', 'アカウント']
    display_cols = [c for c in display_cols if c in df.columns]
    st.dataframe(df[display_cols].head(20), use_container_width=True)


def show_engagement(df: pd.DataFrame):
    """エンゲージメント分析タブ"""
    st.subheader("❤️ エンゲージメント分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # いいね数の分布
        if '神コメいいね数' in df.columns:
            fig = px.histogram(
                df,
                x='神コメいいね数',
                nbins=50,
                title="いいね数の分布",
                labels={'神コメいいね数': 'いいね数', 'count': '件数'},
                color_discrete_sequence=['#FF6B6B']
            )
            fig.update_layout(bargap=0.1)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # 役割別いいね数
        if '役割_上位' in df.columns and '神コメいいね数' in df.columns:
            role_likes = df.groupby('役割_上位')['神コメいいね数'].mean().sort_values(ascending=True).tail(10)
            fig = px.bar(
                x=role_likes.values,
                y=role_likes.index,
                orientation='h',
                title="役割別 平均いいね数（トップ10）",
                labels={'x': '平均いいね数', 'y': '役割'},
                color=role_likes.values,
                color_continuous_scale='RdYlGn'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # 感情別いいね数
    if 'AI_大分類' in df.columns and '神コメいいね数' in df.columns:
        fig = px.box(
            df,
            x='AI_大分類',
            y='神コメいいね数',
            title="感情分類別 いいね数の分布",
            color='AI_大分類',
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        st.plotly_chart(fig, use_container_width=True)


def show_emotion_analysis(df: pd.DataFrame):
    """感情分析タブ"""
    st.subheader("😊 感情分類分析")
    
    if 'AI_大分類' not in df.columns:
        st.warning("感情分類データがありません")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        # サンバーストチャート（大分類→細分類）
        if 'AI_細分類' in df.columns:
            emotion_detail = df.groupby(['AI_大分類', 'AI_細分類']).size().reset_index(name='count')
            fig = px.sunburst(
                emotion_detail,
                path=['AI_大分類', 'AI_細分類'],
                values='count',
                title="感情分類の階層構造",
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            # 大分類のみ
            emotion_counts = df['AI_大分類'].value_counts()
            fig = px.pie(
                values=emotion_counts.values,
                names=emotion_counts.index,
                title="感情分類の分布",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # 感情別コメント数トレンド（TreeMap）
        if 'AI_細分類' in df.columns:
            treemap_data = df.groupby(['AI_大分類', 'AI_細分類']).size().reset_index(name='count')
            fig = px.treemap(
                treemap_data,
                path=['AI_大分類', 'AI_細分類'],
                values='count',
                title="感情分類ツリーマップ",
                color='count',
                color_continuous_scale='RdYlGn'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # 感情別コメント例
    st.subheader("💬 感情別コメント例")
    selected_emotion_detail = st.selectbox(
        "感情を選択",
        df['AI_大分類'].unique()
    )
    emotion_comments = df[df['AI_大分類'] == selected_emotion_detail]
    display_cols = ['コメント内容', 'AI_細分類', '神コメいいね数']
    display_cols = [c for c in display_cols if c in emotion_comments.columns]
    st.dataframe(
        emotion_comments[display_cols].head(10),
        use_container_width=True
    )


def show_role_analysis(df: pd.DataFrame):
    """役割分析タブ"""
    st.subheader("👤 役割分析")
    
    if '役割_上位' not in df.columns:
        st.warning("役割データがありません")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 役割サンバースト
        if '役割_細分類' in df.columns:
            role_detail = df.groupby(['役割_上位', '役割_細分類']).size().reset_index(name='count')
            fig = px.sunburst(
                role_detail,
                path=['役割_上位', '役割_細分類'],
                values='count',
                title="役割の階層構造",
                color_discrete_sequence=px.colors.qualitative.Bold
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # 役割×感情のヒートマップ
        if 'AI_大分類' in df.columns:
            cross_tab = pd.crosstab(df['役割_上位'], df['AI_大分類'])
            fig = px.imshow(
                cross_tab,
                title="役割 × 感情 ヒートマップ",
                labels=dict(x="感情分類", y="役割", color="件数"),
                aspect="auto",
                color_continuous_scale="YlOrRd"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # 役割別統計
    st.subheader("📊 役割別統計")
    if '神コメいいね数' in df.columns:
        role_stats = df.groupby('役割_上位').agg({
            '神コメいいね数': ['count', 'mean', 'sum', 'max']
        }).round(1)
        role_stats.columns = ['コメント数', '平均いいね', '合計いいね', '最大いいね']
        role_stats = role_stats.sort_values('コメント数', ascending=False)
        st.dataframe(role_stats, use_container_width=True)


def show_timeline(df: pd.DataFrame):
    """時系列分析タブ"""
    st.subheader("📅 時系列分析")
    
    # 日付列を探す
    date_cols = [c for c in df.columns if '日' in c or '時' in c or 'date' in c.lower()]
    
    if not date_cols:
        st.warning("日付データがありません")
        
        # 代わりにデータの並び順での累積を表示
        st.subheader("📈 累積コメント数")
        df_sorted = df.reset_index(drop=True)
        df_sorted['累積'] = range(1, len(df_sorted) + 1)
        fig = px.line(
            df_sorted,
            y='累積',
            title="累積コメント数の推移",
            labels={'累積': '累積コメント数', 'index': 'コメントID'}
        )
        st.plotly_chart(fig, use_container_width=True)
        return
    
    # 日付でグループ化
    date_col = date_cols[0]
    try:
        df['date'] = pd.to_datetime(df[date_col], errors='coerce')
        daily_counts = df.groupby(df['date'].dt.date).size()
        
        fig = px.line(
            x=daily_counts.index,
            y=daily_counts.values,
            title="日別コメント数推移",
            labels={'x': '日付', 'y': 'コメント数'}
        )
        fig.update_traces(mode='lines+markers')
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"日付処理エラー: {e}")


if __name__ == "__main__":
    main()

