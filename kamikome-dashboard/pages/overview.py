"""
Overview ページ - KPIカード、データ概要
"""

import dash
from dash import html, dcc, callback, Output, Input
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from database import get_all_data, get_summary_stats, get_category_counts

dash.register_page(__name__, path='/', name='Overview')


def create_kpi_card(title: str, value, icon: str, color: str):
    """KPIカードコンポーネントを作成"""
    return dbc.Card([
        dbc.CardBody([
            html.Div([
                html.I(className=f"fas {icon} fa-2x", style={"color": color}),
            ], className="float-end"),
            html.H6(title, className="text-muted"),
            html.H3(f"{value:,.0f}" if isinstance(value, (int, float)) else value, 
                   className="mb-0", style={"color": color}),
        ])
    ], className="mb-3 shadow-sm")


layout = html.Div([
    html.H2([
        html.I(className="fas fa-home me-2"),
        "Dashboard Overview"
    ], className="mb-4"),
    
    # KPIカード
    dbc.Row([
        dbc.Col(html.Div(id="kpi-total-comments"), md=4, lg=2),
        dbc.Col(html.Div(id="kpi-total-likes"), md=4, lg=2),
        dbc.Col(html.Div(id="kpi-avg-likes"), md=4, lg=2),
        dbc.Col(html.Div(id="kpi-max-likes"), md=4, lg=2),
        dbc.Col(html.Div(id="kpi-unique-accounts"), md=4, lg=2),
        dbc.Col(html.Div(id="kpi-avg-views"), md=4, lg=2),
    ], className="mb-4"),
    
    # グラフ
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("感情分類の分布"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="overview-emotion-pie"))
                ])
            ])
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("役割分類の分布"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="overview-role-pie"))
                ])
            ])
        ], md=6),
    ], className="mb-4"),
    
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("神コメいいね数の分布"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="overview-likes-hist"))
                ])
            ])
        ], md=12),
    ]),
    
    # データ更新ボタン
    dbc.Row([
        dbc.Col([
            dbc.Button([
                html.I(className="fas fa-sync me-2"),
                "データを更新"
            ], id="refresh-data-btn", color="primary", className="mt-3")
        ], width="auto")
    ], justify="end"),
    
    # 隠しコンポーネント（ページロード時のトリガー）
    dcc.Interval(id='overview-interval', interval=1000, max_intervals=1)
])


@callback(
    [Output("kpi-total-comments", "children"),
     Output("kpi-total-likes", "children"),
     Output("kpi-avg-likes", "children"),
     Output("kpi-max-likes", "children"),
     Output("kpi-unique-accounts", "children"),
     Output("kpi-avg-views", "children")],
    [Input("overview-interval", "n_intervals"),
     Input("refresh-data-btn", "n_clicks")]
)
def update_kpis(n_intervals, n_clicks):
    """KPIカードを更新"""
    try:
        stats = get_summary_stats()
        
        return (
            create_kpi_card("総コメント数", stats['total_comments'], "fa-comments", "#3498db"),
            create_kpi_card("総いいね数", stats['total_likes'], "fa-heart", "#e74c3c"),
            create_kpi_card("平均いいね", stats['avg_likes'], "fa-chart-line", "#2ecc71"),
            create_kpi_card("最大いいね", stats['max_likes'], "fa-trophy", "#f39c12"),
            create_kpi_card("アカウント数", stats['unique_accounts'], "fa-users", "#9b59b6"),
            create_kpi_card("平均再生数", stats['avg_views'], "fa-eye", "#1abc9c"),
        )
    except Exception as e:
        error_card = create_kpi_card("エラー", "N/A", "fa-exclamation-triangle", "#e74c3c")
        return (error_card,) * 6


@callback(
    Output("overview-emotion-pie", "figure"),
    [Input("overview-interval", "n_intervals"),
     Input("refresh-data-btn", "n_clicks")]
)
def update_emotion_pie(n_intervals, n_clicks):
    """感情分類パイチャート"""
    try:
        counts = get_category_counts("ai_category")
        
        if counts.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        fig = px.pie(
            counts,
            values='count',
            names='ai_category',
            color='ai_category',
            color_discrete_map={
                'ポジティブ系': '#2ecc71',
                'ネガティブ系': '#e74c3c',
                'ニュートラル系': '#3498db'
            },
            hole=0.4
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=20, r=20, t=20, b=20),
            height=300
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("overview-role-pie", "figure"),
    [Input("overview-interval", "n_intervals"),
     Input("refresh-data-btn", "n_clicks")]
)
def update_role_pie(n_intervals, n_clicks):
    """役割分類パイチャート"""
    try:
        counts = get_category_counts("role_upper")
        
        if counts.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        # 上位6つに絞る
        counts = counts.head(6)
        
        fig = px.pie(
            counts,
            values='count',
            names='role_upper',
            hole=0.4
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=20, r=20, t=20, b=20),
            height=300
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("overview-likes-hist", "figure"),
    [Input("overview-interval", "n_intervals"),
     Input("refresh-data-btn", "n_clicks")]
)
def update_likes_histogram(n_intervals, n_clicks):
    """いいね数ヒストグラム"""
    try:
        df = get_all_data()
        
        if df.empty or 'god_comment_likes' not in df.columns:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        fig = px.histogram(
            df,
            x='god_comment_likes',
            nbins=50,
            color='ai_category',
            color_discrete_map={
                'ポジティブ系': '#2ecc71',
                'ネガティブ系': '#e74c3c',
                'ニュートラル系': '#3498db'
            },
            marginal='box',
            labels={'god_comment_likes': '神コメいいね数', 'count': '件数'}
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=400,
            bargap=0.1
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)

