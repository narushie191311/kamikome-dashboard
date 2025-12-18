"""
Engagement ページ - 相関分析、散布図
"""

import dash
from dash import html, dcc, callback, Output, Input
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from database import get_all_data

dash.register_page(__name__, path='/engagement', name='Engagement')

# 数値カラムの定義
NUMERIC_COLS = ['views', 'favorites', 'shares', 'comments_count', 'saves', 'god_comment_likes']
COL_LABELS = {
    'views': '再生数',
    'favorites': 'お気に入り',
    'shares': '共有',
    'comments_count': 'コメント数',
    'saves': '保存',
    'god_comment_likes': '神コメいいね数'
}

layout = html.Div([
    html.H2([
        html.I(className="fas fa-chart-line me-2"),
        "Engagement Analysis"
    ], className="mb-4"),
    
    # フィルター
    dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Label("X軸"),
                    dcc.Dropdown(
                        id="engagement-x-axis",
                        options=[{"label": COL_LABELS.get(c, c), "value": c} for c in NUMERIC_COLS],
                        value="views",
                        clearable=False
                    )
                ], md=3),
                dbc.Col([
                    html.Label("Y軸"),
                    dcc.Dropdown(
                        id="engagement-y-axis",
                        options=[{"label": COL_LABELS.get(c, c), "value": c} for c in NUMERIC_COLS],
                        value="god_comment_likes",
                        clearable=False
                    )
                ], md=3),
                dbc.Col([
                    html.Label("色分け"),
                    dcc.Dropdown(
                        id="engagement-color",
                        options=[
                            {"label": "感情分類", "value": "ai_category"},
                            {"label": "役割", "value": "role_upper"},
                            {"label": "なし", "value": None}
                        ],
                        value="ai_category",
                        clearable=True
                    )
                ], md=3),
                dbc.Col([
                    html.Label("トレンドライン"),
                    dcc.Dropdown(
                        id="engagement-trendline",
                        options=[
                            {"label": "なし", "value": None},
                            {"label": "線形回帰", "value": "ols"},
                            {"label": "LOWESS", "value": "lowess"}
                        ],
                        value=None,
                        clearable=True
                    )
                ], md=3),
            ])
        ])
    ], className="mb-4"),
    
    # グラフ
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("散布図"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="engagement-scatter"))
                ])
            ])
        ], md=8),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("相関係数"),
                dbc.CardBody([
                    html.Div(id="engagement-correlation")
                ])
            ])
        ], md=4),
    ], className="mb-4"),
    
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("相関ヒートマップ"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="engagement-heatmap"))
                ])
            ])
        ], md=12),
    ], className="mb-4"),
    
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("散布図マトリックス"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="engagement-scatter-matrix"))
                ])
            ])
        ], md=12),
    ]),
])


@callback(
    Output("engagement-scatter", "figure"),
    [Input("engagement-x-axis", "value"),
     Input("engagement-y-axis", "value"),
     Input("engagement-color", "value"),
     Input("engagement-trendline", "value")]
)
def update_scatter(x_col, y_col, color_col, trendline):
    """散布図を更新"""
    try:
        df = get_all_data()
        
        if df.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        # NaN除外
        df_plot = df[[x_col, y_col]].dropna()
        if color_col and color_col in df.columns:
            df_plot[color_col] = df.loc[df_plot.index, color_col]
        
        fig = px.scatter(
            df_plot,
            x=x_col,
            y=y_col,
            color=color_col if color_col else None,
            trendline=trendline,
            labels={x_col: COL_LABELS.get(x_col, x_col), y_col: COL_LABELS.get(y_col, y_col)},
            opacity=0.7,
            color_discrete_map={
                'ポジティブ系': '#2ecc71',
                'ネガティブ系': '#e74c3c',
                'ニュートラル系': '#3498db'
            } if color_col == 'ai_category' else None
        )
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=400
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("engagement-correlation", "children"),
    [Input("engagement-x-axis", "value"),
     Input("engagement-y-axis", "value")]
)
def update_correlation(x_col, y_col):
    """相関係数を表示"""
    try:
        df = get_all_data()
        
        if df.empty:
            return html.P("データなし")
        
        corr = df[x_col].corr(df[y_col])
        
        # 相関の強さを判定
        if abs(corr) >= 0.7:
            strength = "強い"
            color = "#2ecc71"
        elif abs(corr) >= 0.4:
            strength = "中程度の"
            color = "#f39c12"
        elif abs(corr) >= 0.2:
            strength = "弱い"
            color = "#e74c3c"
        else:
            strength = "ほぼ無い"
            color = "#95a5a6"
        
        direction = "正の" if corr > 0 else "負の"
        
        return html.Div([
            html.H2(f"{corr:.3f}", style={"color": color, "textAlign": "center"}),
            html.P(f"{strength}{direction}相関", className="text-center text-muted"),
            html.Hr(),
            html.P([
                html.Strong(COL_LABELS.get(x_col, x_col)),
                " と ",
                html.Strong(COL_LABELS.get(y_col, y_col)),
                " の関係"
            ], className="text-center")
        ])
    except Exception as e:
        return html.P(f"エラー: {str(e)}")


@callback(
    Output("engagement-heatmap", "figure"),
    Input("engagement-x-axis", "value")  # ダミー入力
)
def update_heatmap(_):
    """相関ヒートマップを更新"""
    try:
        df = get_all_data()
        
        if df.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        # 存在するカラムのみ選択
        cols = [c for c in NUMERIC_COLS if c in df.columns]
        corr_matrix = df[cols].corr()
        
        # ラベル変換
        labels = [COL_LABELS.get(c, c) for c in cols]
        
        fig = px.imshow(
            corr_matrix.values,
            x=labels,
            y=labels,
            color_continuous_scale='RdBu_r',
            zmin=-1, zmax=1,
            text_auto='.2f'
        )
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=400
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("engagement-scatter-matrix", "figure"),
    Input("engagement-color", "value")
)
def update_scatter_matrix(color_col):
    """散布図マトリックスを更新"""
    try:
        df = get_all_data()
        
        if df.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        # 存在するカラムのみ選択（4つに絞る）
        cols = [c for c in ['views', 'favorites', 'saves', 'god_comment_likes'] if c in df.columns]
        
        fig = px.scatter_matrix(
            df,
            dimensions=cols,
            color=color_col if color_col and color_col in df.columns else None,
            labels={c: COL_LABELS.get(c, c) for c in cols},
            opacity=0.5,
            color_discrete_map={
                'ポジティブ系': '#2ecc71',
                'ネガティブ系': '#e74c3c',
                'ニュートラル系': '#3498db'
            } if color_col == 'ai_category' else None
        )
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=600
        )
        fig.update_traces(diagonal_visible=False)
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)

