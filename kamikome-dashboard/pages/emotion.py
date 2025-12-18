"""
Emotion ページ - 感情分類分析（パイチャート、サンキー図）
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

dash.register_page(__name__, path='/emotion', name='Emotion')

layout = html.Div([
    html.H2([
        html.I(className="fas fa-heart me-2"),
        "Emotion Classification Analysis"
    ], className="mb-4"),
    
    # パイチャート比較
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("辞書ベース分類"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="emotion-dict-pie"))
                ])
            ])
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("AI分類"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="emotion-ai-pie"))
                ])
            ])
        ], md=6),
    ], className="mb-4"),
    
    # サンキー図
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("辞書分類 → AI分類 フロー"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="emotion-sankey"))
                ])
            ])
        ], md=12),
    ], className="mb-4"),
    
    # AI信頼度分布
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("AI分類信頼度の分布"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="emotion-confidence-hist"))
                ])
            ])
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("感情分類別の神コメいいね数"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="emotion-likes-box"))
                ])
            ])
        ], md=6),
    ]),
    
    # 隠しトリガー
    dcc.Interval(id='emotion-interval', interval=1000, max_intervals=1)
])


@callback(
    Output("emotion-dict-pie", "figure"),
    Input("emotion-interval", "n_intervals")
)
def update_dict_pie(_):
    """辞書分類パイチャート"""
    try:
        counts = get_category_counts("dict_category")
        
        if counts.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        fig = px.pie(counts, values='count', names='dict_category', hole=0.4)
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            height=300,
            margin=dict(l=20, r=20, t=20, b=20)
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("emotion-ai-pie", "figure"),
    Input("emotion-interval", "n_intervals")
)
def update_ai_pie(_):
    """AI分類パイチャート"""
    try:
        counts = get_category_counts("ai_category")
        
        if counts.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        fig = px.pie(
            counts, 
            values='count', 
            names='ai_category', 
            hole=0.4,
            color='ai_category',
            color_discrete_map={
                'ポジティブ系': '#2ecc71',
                'ネガティブ系': '#e74c3c',
                'ニュートラル系': '#3498db'
            }
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            height=300,
            margin=dict(l=20, r=20, t=20, b=20)
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("emotion-sankey", "figure"),
    Input("emotion-interval", "n_intervals")
)
def update_sankey(_):
    """サンキー図"""
    try:
        df = get_all_data()
        
        if df.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        # クロス集計
        cross = pd.crosstab(df['dict_category'], df['ai_category'])
        
        # ノードラベル
        dict_cats = cross.index.tolist()
        ai_cats = cross.columns.tolist()
        all_nodes = dict_cats + ai_cats
        
        # ノードインデックス
        node_indices = {node: i for i, node in enumerate(all_nodes)}
        
        # リンクデータ
        sources = []
        targets = []
        values = []
        
        for dict_cat in dict_cats:
            for ai_cat in ai_cats:
                if cross.loc[dict_cat, ai_cat] > 0:
                    sources.append(node_indices[dict_cat])
                    targets.append(node_indices[ai_cat])
                    values.append(cross.loc[dict_cat, ai_cat])
        
        # 色設定
        node_colors = ['#9b59b6'] * len(dict_cats) + [
            '#2ecc71' if 'ポジティブ' in c else '#e74c3c' if 'ネガティブ' in c else '#3498db'
            for c in ai_cats
        ]
        
        fig = go.Figure(data=[go.Sankey(
            node=dict(
                pad=15,
                thickness=20,
                line=dict(color='black', width=0.5),
                label=all_nodes,
                color=node_colors
            ),
            link=dict(
                source=sources,
                target=targets,
                value=values,
                color='rgba(150,150,150,0.3)'
            )
        )])
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            height=400,
            margin=dict(l=20, r=20, t=20, b=20)
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("emotion-confidence-hist", "figure"),
    Input("emotion-interval", "n_intervals")
)
def update_confidence_hist(_):
    """AI信頼度ヒストグラム"""
    try:
        df = get_all_data()
        
        if df.empty or 'ai_confidence' not in df.columns:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        fig = px.histogram(
            df,
            x='ai_confidence',
            nbins=30,
            color='ai_category',
            color_discrete_map={
                'ポジティブ系': '#2ecc71',
                'ネガティブ系': '#e74c3c',
                'ニュートラル系': '#3498db'
            },
            labels={'ai_confidence': 'AI信頼度', 'count': '件数'}
        )
        
        # 平均線を追加
        mean_conf = df['ai_confidence'].mean()
        fig.add_vline(x=mean_conf, line_dash="dash", line_color="white",
                     annotation_text=f"平均: {mean_conf:.2f}")
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            height=300
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("emotion-likes-box", "figure"),
    Input("emotion-interval", "n_intervals")
)
def update_likes_box(_):
    """感情分類別いいね数ボックスプロット"""
    try:
        df = get_all_data()
        
        if df.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        fig = px.box(
            df,
            x='ai_category',
            y='god_comment_likes',
            color='ai_category',
            color_discrete_map={
                'ポジティブ系': '#2ecc71',
                'ネガティブ系': '#e74c3c',
                'ニュートラル系': '#3498db'
            },
            labels={'ai_category': '感情分類', 'god_comment_likes': '神コメいいね数'}
        )
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            height=300,
            showlegend=False
        )
        fig.update_yaxes(type='log')
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)

