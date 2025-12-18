"""
Timeline ページ - 時系列分析（月別推移、曜日パターン）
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
from database import get_all_data

dash.register_page(__name__, path='/timeline', name='Timeline')

layout = html.Div([
    html.H2([
        html.I(className="fas fa-calendar me-2"),
        "Timeline Analysis"
    ], className="mb-4"),
    
    # 月別推移
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("月別投稿数推移"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="timeline-monthly-posts"))
                ])
            ])
        ], md=12),
    ], className="mb-4"),
    
    # 曜日パターン
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("曜日別パターン"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="timeline-weekday"))
                ])
            ])
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("曜日別 平均神コメいいね数"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="timeline-weekday-likes"))
                ])
            ])
        ], md=6),
    ], className="mb-4"),
    
    # 月別エンゲージメント
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("月別エンゲージメント推移"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="timeline-monthly-engagement"))
                ])
            ])
        ], md=12),
    ]),
    
    # 隠しトリガー
    dcc.Interval(id='timeline-interval', interval=1000, max_intervals=1)
])


@callback(
    Output("timeline-monthly-posts", "figure"),
    Input("timeline-interval", "n_intervals")
)
def update_monthly_posts(_):
    """月別投稿数推移"""
    try:
        df = get_all_data()
        
        if df.empty or 'post_date' not in df.columns:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        # 月別集計
        df['year_month'] = df['post_date'].dt.to_period('M').astype(str)
        monthly = df.groupby('year_month').size().reset_index(name='count')
        monthly = monthly.sort_values('year_month')
        
        fig = px.line(
            monthly,
            x='year_month',
            y='count',
            markers=True,
            labels={'year_month': '年月', 'count': '投稿数'}
        )
        
        fig.update_traces(fill='tozeroy', fillcolor='rgba(52, 152, 219, 0.3)')
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=300
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("timeline-weekday", "figure"),
    Input("timeline-interval", "n_intervals")
)
def update_weekday(_):
    """曜日別パターン"""
    try:
        df = get_all_data()
        
        if df.empty or 'post_date' not in df.columns:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        # 曜日を抽出
        weekday_names = ['月', '火', '水', '木', '金', '土', '日']
        df['weekday'] = df['post_date'].dt.dayofweek
        df['weekday_name'] = df['weekday'].map(lambda x: weekday_names[x])
        
        weekday_counts = df.groupby(['weekday', 'weekday_name']).size().reset_index(name='count')
        weekday_counts = weekday_counts.sort_values('weekday')
        
        fig = px.bar(
            weekday_counts,
            x='weekday_name',
            y='count',
            color='count',
            color_continuous_scale='Viridis',
            labels={'weekday_name': '曜日', 'count': '投稿数'}
        )
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=300,
            showlegend=False
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("timeline-weekday-likes", "figure"),
    Input("timeline-interval", "n_intervals")
)
def update_weekday_likes(_):
    """曜日別平均いいね数"""
    try:
        df = get_all_data()
        
        if df.empty or 'post_date' not in df.columns:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        weekday_names = ['月', '火', '水', '木', '金', '土', '日']
        df['weekday'] = df['post_date'].dt.dayofweek
        df['weekday_name'] = df['weekday'].map(lambda x: weekday_names[x])
        
        weekday_likes = df.groupby(['weekday', 'weekday_name'])['god_comment_likes'].mean().reset_index()
        weekday_likes = weekday_likes.sort_values('weekday')
        
        fig = px.bar(
            weekday_likes,
            x='weekday_name',
            y='god_comment_likes',
            color='god_comment_likes',
            color_continuous_scale='YlOrRd',
            labels={'weekday_name': '曜日', 'god_comment_likes': '平均いいね数'}
        )
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=300,
            showlegend=False
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("timeline-monthly-engagement", "figure"),
    Input("timeline-interval", "n_intervals")
)
def update_monthly_engagement(_):
    """月別エンゲージメント推移"""
    try:
        df = get_all_data()
        
        if df.empty or 'post_date' not in df.columns:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        df['year_month'] = df['post_date'].dt.to_period('M').astype(str)
        
        monthly = df.groupby('year_month').agg({
            'views': 'mean',
            'favorites': 'mean',
            'god_comment_likes': 'mean'
        }).reset_index()
        monthly = monthly.sort_values('year_month')
        
        # 2軸グラフ
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Scatter(x=monthly['year_month'], y=monthly['views'], 
                      name='平均再生数', line=dict(color='#3498db')),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(x=monthly['year_month'], y=monthly['favorites'],
                      name='平均お気に入り', line=dict(color='#2ecc71')),
            secondary_y=True
        )
        
        fig.add_trace(
            go.Scatter(x=monthly['year_month'], y=monthly['god_comment_likes'],
                      name='平均神コメいいね', line=dict(color='#e74c3c')),
            secondary_y=True
        )
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=400,
            legend=dict(orientation='h', y=-0.15)
        )
        
        fig.update_yaxes(title_text="平均再生数", secondary_y=False)
        fig.update_yaxes(title_text="平均いいね/お気に入り", secondary_y=True)
        
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)

