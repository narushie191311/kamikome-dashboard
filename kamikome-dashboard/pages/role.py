"""
Role ページ - 役割分類分析（ツリーマップ、サンバースト）
"""

import dash
from dash import html, dcc, callback, Output, Input
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from database import get_all_data, get_category_counts

dash.register_page(__name__, path='/role', name='Role')

layout = html.Div([
    html.H2([
        html.I(className="fas fa-tags me-2"),
        "Role Classification Analysis"
    ], className="mb-4"),
    
    # フィルター
    dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Label("表示する役割数"),
                    dcc.Slider(
                        id="role-top-n",
                        min=3, max=10, step=1, value=6,
                        marks={i: str(i) for i in range(3, 11)}
                    )
                ], md=6),
            ])
        ])
    ], className="mb-4"),
    
    # ツリーマップとサンバースト
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("役割分類 ツリーマップ"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="role-treemap"))
                ])
            ])
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("役割階層 サンバースト"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="role-sunburst"))
                ])
            ])
        ], md=6),
    ], className="mb-4"),
    
    # 役割×感情ヒートマップ
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("役割 × 感情 クロス集計ヒートマップ"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="role-emotion-heatmap"))
                ])
            ])
        ], md=12),
    ], className="mb-4"),
    
    # 役割別いいね数
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("役割別 平均神コメいいね数"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="role-likes-bar"))
                ])
            ])
        ], md=12),
    ]),
])


@callback(
    Output("role-treemap", "figure"),
    Input("role-top-n", "value")
)
def update_treemap(top_n):
    """ツリーマップを更新"""
    try:
        counts = get_category_counts("role_upper")
        
        if counts.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        counts = counts.head(top_n)
        
        fig = px.treemap(
            counts,
            path=['role_upper'],
            values='count',
            color='count',
            color_continuous_scale='Viridis'
        )
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            height=400,
            margin=dict(l=10, r=10, t=10, b=10)
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("role-sunburst", "figure"),
    Input("role-top-n", "value")
)
def update_sunburst(top_n):
    """サンバースト図を更新"""
    try:
        df = get_all_data()
        
        if df.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        # 上位役割に絞る
        top_roles = df['role_upper'].value_counts().head(top_n).index.tolist()
        df_filtered = df[df['role_upper'].isin(top_roles)]
        
        # 階層データを作成
        hierarchy = df_filtered.groupby(['role_upper', 'role_detail']).size().reset_index(name='count')
        
        fig = px.sunburst(
            hierarchy,
            path=['role_upper', 'role_detail'],
            values='count',
            color='count',
            color_continuous_scale='Viridis'
        )
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            height=400,
            margin=dict(l=10, r=10, t=10, b=10)
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("role-emotion-heatmap", "figure"),
    Input("role-top-n", "value")
)
def update_heatmap(top_n):
    """役割×感情ヒートマップを更新"""
    try:
        df = get_all_data()
        
        if df.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        # 上位役割に絞る
        top_roles = df['role_upper'].value_counts().head(top_n).index.tolist()
        df_filtered = df[df['role_upper'].isin(top_roles)]
        
        # クロス集計
        cross = pd.crosstab(df_filtered['role_upper'], df_filtered['ai_category'])
        
        fig = px.imshow(
            cross.values,
            x=cross.columns.tolist(),
            y=cross.index.tolist(),
            color_continuous_scale='YlOrRd',
            text_auto=True,
            labels={'x': '感情分類', 'y': '役割', 'color': '件数'}
        )
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            height=400
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("role-likes-bar", "figure"),
    Input("role-top-n", "value")
)
def update_likes_bar(top_n):
    """役割別いいね数バーチャート"""
    try:
        df = get_all_data()
        
        if df.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        # 役割別の平均いいね数
        role_stats = df.groupby('role_upper').agg({
            'god_comment_likes': ['mean', 'count']
        }).reset_index()
        role_stats.columns = ['role_upper', 'avg_likes', 'count']
        role_stats = role_stats.sort_values('avg_likes', ascending=True).tail(top_n)
        
        fig = px.bar(
            role_stats,
            x='avg_likes',
            y='role_upper',
            orientation='h',
            color='avg_likes',
            color_continuous_scale='Viridis',
            text='count',
            labels={'avg_likes': '平均いいね数', 'role_upper': '役割', 'count': '件数'}
        )
        
        fig.update_traces(texttemplate='%{text}件', textposition='inside')
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            height=400,
            showlegend=False
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)

