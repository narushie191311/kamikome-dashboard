"""
Account ページ - アカウント分析（レーダーチャート、散布図）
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

dash.register_page(__name__, path='/account', name='Account')

layout = html.Div([
    html.H2([
        html.I(className="fas fa-user me-2"),
        "Account Analysis"
    ], className="mb-4"),
    
    # フィルター
    dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Label("表示するアカウント数"),
                    dcc.Slider(
                        id="account-top-n",
                        min=5, max=20, step=1, value=10,
                        marks={i: str(i) for i in [5, 10, 15, 20]}
                    )
                ], md=6),
            ])
        ])
    ], className="mb-4"),
    
    # TOP N アカウント
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("神コメ数 TOP アカウント"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="account-top-bar"))
                ])
            ])
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("アカウント別パフォーマンス"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="account-scatter"))
                ])
            ])
        ], md=6),
    ], className="mb-4"),
    
    # レーダーチャート
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("TOP5 アカウント多軸評価（レーダーチャート）"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="account-radar"))
                ])
            ])
        ], md=12),
    ]),
])


@callback(
    Output("account-top-bar", "figure"),
    Input("account-top-n", "value")
)
def update_top_bar(top_n):
    """TOP Nアカウント棒グラフ"""
    try:
        df = get_all_data()
        
        if df.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        account_counts = df['account_name'].value_counts().head(top_n).reset_index()
        account_counts.columns = ['account_name', 'count']
        account_counts = account_counts.sort_values('count', ascending=True)
        
        fig = px.bar(
            account_counts,
            x='count',
            y='account_name',
            orientation='h',
            color='count',
            color_continuous_scale='Viridis',
            labels={'count': '神コメ数', 'account_name': 'アカウント'}
        )
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=400,
            showlegend=False
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("account-scatter", "figure"),
    Input("account-top-n", "value")
)
def update_scatter(top_n):
    """アカウント散布図"""
    try:
        df = get_all_data()
        
        if df.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        # アカウント別集計
        account_stats = df.groupby('account_name').agg({
            'god_comment_likes': ['mean', 'sum', 'count'],
            'views': 'mean'
        }).reset_index()
        account_stats.columns = ['account_name', 'avg_likes', 'total_likes', 'count', 'avg_views']
        
        # 件数が少ないアカウントを除外
        account_stats = account_stats[account_stats['count'] >= 3].head(top_n)
        
        fig = px.scatter(
            account_stats,
            x='count',
            y='avg_likes',
            size='total_likes',
            color='avg_views',
            hover_name='account_name',
            color_continuous_scale='Viridis',
            labels={
                'count': '神コメ件数',
                'avg_likes': '平均いいね数',
                'total_likes': '総いいね数',
                'avg_views': '平均再生数'
            }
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
    Output("account-radar", "figure"),
    Input("account-top-n", "value")
)
def update_radar(_):
    """TOP5アカウントレーダーチャート"""
    try:
        df = get_all_data()
        
        if df.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        # アカウント別集計
        account_stats = df.groupby('account_name').agg({
            'god_comment_likes': ['mean', 'count'],
            'views': 'mean',
            'favorites': 'mean'
        }).reset_index()
        account_stats.columns = ['account_name', 'avg_likes', 'count', 'avg_views', 'avg_favorites']
        
        # 件数が多いアカウントのみ
        account_stats = account_stats[account_stats['count'] >= 5].nlargest(5, 'count')
        
        if account_stats.empty:
            return go.Figure().add_annotation(text="対象アカウントなし", showarrow=False)
        
        # 正規化関数
        def normalize(series):
            min_val = series.min()
            max_val = series.max()
            if max_val == min_val:
                return pd.Series([50] * len(series), index=series.index)
            return (series - min_val) / (max_val - min_val) * 100
        
        account_stats['件数_norm'] = normalize(account_stats['count'])
        account_stats['いいね_norm'] = normalize(account_stats['avg_likes'])
        account_stats['再生数_norm'] = normalize(account_stats['avg_views'])
        account_stats['お気に入り_norm'] = normalize(account_stats['avg_favorites'])
        
        categories = ['件数', '平均いいね', '平均再生数', '平均お気に入り']
        
        fig = go.Figure()
        
        colors_rgba = [
            'rgba(231, 76, 60, 0.2)',
            'rgba(52, 152, 219, 0.2)',
            'rgba(46, 204, 113, 0.2)',
            'rgba(243, 156, 18, 0.2)',
            'rgba(155, 89, 182, 0.2)'
        ]
        colors_line = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6']
        
        for idx, (_, row) in enumerate(account_stats.iterrows()):
            values = [
                row['件数_norm'],
                row['いいね_norm'],
                row['再生数_norm'],
                row['お気に入り_norm']
            ]
            values.append(values[0])  # 閉じる
            
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=categories + [categories[0]],
                fill='toself',
                fillcolor=colors_rgba[idx % len(colors_rgba)],
                line=dict(color=colors_line[idx % len(colors_line)], width=2),
                name=row['account_name'][:15]
            ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 100])
            ),
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            height=500,
            legend=dict(orientation='h', y=-0.15)
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)

