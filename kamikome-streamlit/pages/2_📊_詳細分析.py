# -*- coding: utf-8 -*-
"""
詳細分析ページ
=============
インタラクティブな詳細分析機能
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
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
    st.title("📊 詳細分析")
    st.markdown("データを様々な角度から分析します。")
    
    # データ読み込み
    with st.spinner('データを読み込み中...'):
        df = load_data()
    
    if df.empty:
        st.error("データがありません")
        return
    
    # 分析タイプ選択
    analysis_type = st.selectbox(
        "分析タイプを選択",
        ["散布図分析", "ヒートマップ", "パラレル座標", "サンキーダイアグラム", "カスタムクエリ"]
    )
    
    if analysis_type == "散布図分析":
        show_scatter_analysis(df)
    elif analysis_type == "ヒートマップ":
        show_heatmap_analysis(df)
    elif analysis_type == "パラレル座標":
        show_parallel_coordinates(df)
    elif analysis_type == "サンキーダイアグラム":
        show_sankey(df)
    else:
        show_custom_query(df)


def show_scatter_analysis(df: pd.DataFrame):
    """散布図分析"""
    st.subheader("🔵 散布図分析")
    
    # 数値列を取得
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    
    if len(numeric_cols) < 2:
        st.warning("数値列が2つ以上必要です")
        return
    
    col1, col2 = st.columns(2)
    with col1:
        x_col = st.selectbox("X軸", numeric_cols, index=0)
    with col2:
        y_col = st.selectbox("Y軸", numeric_cols, index=min(1, len(numeric_cols)-1))
    
    # カテゴリ列を取得
    cat_cols = df.select_dtypes(include=['object']).columns.tolist()
    color_col = st.selectbox("色分け（オプション）", ['なし'] + cat_cols)
    
    if color_col == 'なし':
        fig = px.scatter(
            df, x=x_col, y=y_col,
            title=f"{x_col} vs {y_col}",
            trendline="ols"
        )
    else:
        fig = px.scatter(
            df, x=x_col, y=y_col, color=color_col,
            title=f"{x_col} vs {y_col}（{color_col}別）",
            trendline="ols"
        )
    
    fig.update_layout(height=600)
    st.plotly_chart(fig, use_container_width=True)
    
    # 相関係数を表示
    corr = df[[x_col, y_col]].corr().iloc[0, 1]
    st.metric("相関係数", f"{corr:.3f}")


def show_heatmap_analysis(df: pd.DataFrame):
    """ヒートマップ分析"""
    st.subheader("🔥 ヒートマップ分析")
    
    heatmap_type = st.radio(
        "ヒートマップタイプ",
        ["相関行列", "クロス集計"],
        horizontal=True
    )
    
    if heatmap_type == "相関行列":
        # 数値列のみ
        numeric_df = df.select_dtypes(include=['int64', 'float64'])
        
        if numeric_df.empty:
            st.warning("数値データがありません")
            return
        
        corr_matrix = numeric_df.corr()
        
        fig = px.imshow(
            corr_matrix,
            title="数値変数の相関行列",
            labels=dict(color="相関係数"),
            aspect="auto",
            color_continuous_scale="RdBu_r",
            zmin=-1, zmax=1
        )
        fig.update_layout(height=600)
        st.plotly_chart(fig, use_container_width=True)
    
    else:
        # クロス集計
        cat_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        if len(cat_cols) < 2:
            st.warning("カテゴリ列が2つ以上必要です")
            return
        
        col1, col2 = st.columns(2)
        with col1:
            row_col = st.selectbox("行", cat_cols, index=0)
        with col2:
            col_col = st.selectbox("列", cat_cols, index=min(1, len(cat_cols)-1))
        
        cross_tab = pd.crosstab(df[row_col], df[col_col])
        
        fig = px.imshow(
            cross_tab,
            title=f"{row_col} × {col_col}",
            labels=dict(color="件数"),
            aspect="auto",
            color_continuous_scale="YlOrRd"
        )
        fig.update_layout(height=600)
        st.plotly_chart(fig, use_container_width=True)


def show_parallel_coordinates(df: pd.DataFrame):
    """パラレル座標図"""
    st.subheader("📈 パラレル座標図")
    
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    cat_cols = df.select_dtypes(include=['object']).columns.tolist()
    
    if not numeric_cols:
        st.warning("数値データがありません")
        return
    
    # 表示する列を選択
    selected_cols = st.multiselect(
        "表示する数値列",
        numeric_cols,
        default=numeric_cols[:min(5, len(numeric_cols))]
    )
    
    if len(selected_cols) < 2:
        st.warning("2つ以上の列を選択してください")
        return
    
    color_col = st.selectbox("色分け", ['なし'] + cat_cols)
    
    if color_col != 'なし':
        # カテゴリを数値にエンコード
        df_plot = df.copy()
        df_plot['color_code'] = pd.Categorical(df[color_col]).codes
        
        fig = px.parallel_coordinates(
            df_plot,
            dimensions=selected_cols,
            color='color_code',
            title="パラレル座標図",
            color_continuous_scale='Viridis'
        )
    else:
        fig = px.parallel_coordinates(
            df,
            dimensions=selected_cols,
            title="パラレル座標図"
        )
    
    fig.update_layout(height=600)
    st.plotly_chart(fig, use_container_width=True)


def show_sankey(df: pd.DataFrame):
    """サンキーダイアグラム"""
    st.subheader("🌊 サンキーダイアグラム")
    
    cat_cols = df.select_dtypes(include=['object']).columns.tolist()
    
    if len(cat_cols) < 2:
        st.warning("カテゴリ列が2つ以上必要です")
        return
    
    col1, col2 = st.columns(2)
    with col1:
        source_col = st.selectbox("ソース（左側）", cat_cols, index=0)
    with col2:
        target_col = st.selectbox("ターゲット（右側）", cat_cols, index=min(1, len(cat_cols)-1))
    
    # データ準備
    flow_data = df.groupby([source_col, target_col]).size().reset_index(name='count')
    
    # ノードリスト作成
    all_nodes = list(set(flow_data[source_col].tolist() + flow_data[target_col].tolist()))
    node_dict = {node: i for i, node in enumerate(all_nodes)}
    
    # Sankey用データ
    fig = go.Figure(data=[go.Sankey(
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color="black", width=0.5),
            label=all_nodes,
            color=[px.colors.qualitative.Plotly[i % len(px.colors.qualitative.Plotly)] 
                   for i in range(len(all_nodes))]
        ),
        link=dict(
            source=[node_dict[s] for s in flow_data[source_col]],
            target=[node_dict[t] for t in flow_data[target_col]],
            value=flow_data['count'].tolist()
        )
    )])
    
    fig.update_layout(
        title=f"{source_col} → {target_col} のフロー",
        height=600
    )
    st.plotly_chart(fig, use_container_width=True)


def show_custom_query(df: pd.DataFrame):
    """カスタムクエリ"""
    st.subheader("🔍 カスタムクエリ")
    
    st.markdown("""
    Pandasのクエリ構文でデータをフィルタリングできます。
    
    例:
    - `神コメいいね数 > 100`
    - `AI_大分類 == "Positive"`
    - `役割_上位.str.contains("ファン")`
    """)
    
    query = st.text_input("クエリを入力", "神コメいいね数 > 0")
    
    if st.button("実行"):
        try:
            result = df.query(query)
            st.success(f"結果: {len(result)}件")
            st.dataframe(result, use_container_width=True)
            
            # ダウンロードボタン
            csv = result.to_csv(index=False, encoding='utf-8-sig')
            st.download_button(
                label="CSVダウンロード",
                data=csv,
                file_name="query_result.csv",
                mime="text/csv"
            )
        except Exception as e:
            st.error(f"クエリエラー: {e}")
    
    # 列情報表示
    with st.expander("📋 列情報"):
        col_info = pd.DataFrame({
            '列名': df.columns,
            'データ型': df.dtypes.astype(str).values,
            '欠損数': df.isnull().sum().values,
            'ユニーク数': df.nunique().values
        })
        st.dataframe(col_info, use_container_width=True)


if __name__ == "__main__":
    main()

