"""
WordCloud ページ - テキスト分析（ワードクラウド、ペアプロット）
"""

import dash
from dash import html, dcc, callback, Output, Input, State
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import base64
from io import BytesIO
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from database import get_all_data

dash.register_page(__name__, path='/wordcloud', name='WordCloud')

# ワードクラウド用のライブラリ（遅延インポート）
def create_wordcloud_image(text, max_words=100, colormap='viridis'):
    """ワードクラウド画像を生成してbase64エンコード"""
    try:
        from wordcloud import WordCloud
        from janome.tokenizer import Tokenizer
        import matplotlib.pyplot as plt
        import matplotlib
        matplotlib.use('Agg')  # 非GUIバックエンド
        
        # フォントパス
        font_path = 'C:/Windows/Fonts/yugothb.ttc'
        
        # 形態素解析
        tokenizer = Tokenizer()
        
        # ストップワード
        stop_words = {
            'の', 'に', 'は', 'を', 'た', 'が', 'で', 'て', 'と', 'し', 'れ', 'さ',
            'ある', 'いる', 'も', 'する', 'から', 'な', 'こと', 'として', 'い', 'や',
            'です', 'ます', 'でし', 'まし', 'ん', 'www', 'ww', 'w', '笑'
        }
        
        # 単語抽出
        words = []
        for token in tokenizer.tokenize(text):
            pos = token.part_of_speech.split(',')[0]
            word = token.surface
            if pos in ['名詞', '動詞', '形容詞'] and word not in stop_words:
                if len(word) > 1 and not word.isdigit():
                    words.append(word)
        
        if not words:
            return None
        
        word_text = ' '.join(words)
        
        # ワードクラウド生成
        wc = WordCloud(
            font_path=font_path,
            width=600,
            height=400,
            background_color='#1a1a2e',
            colormap=colormap,
            max_words=max_words
        ).generate(word_text)
        
        # 画像をbase64エンコード
        img_buffer = BytesIO()
        plt.figure(figsize=(10, 6))
        plt.imshow(wc, interpolation='bilinear')
        plt.axis('off')
        plt.tight_layout(pad=0)
        plt.savefig(img_buffer, format='png', facecolor='#1a1a2e', bbox_inches='tight', pad_inches=0)
        plt.close()
        
        img_buffer.seek(0)
        img_base64 = base64.b64encode(img_buffer.read()).decode()
        
        return f"data:image/png;base64,{img_base64}"
    except Exception as e:
        print(f"ワードクラウド生成エラー: {e}")
        return None


layout = html.Div([
    html.H2([
        html.I(className="fas fa-cloud me-2"),
        "WordCloud Analysis"
    ], className="mb-4"),
    
    # フィルター
    dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Label("最大単語数"),
                    dcc.Slider(
                        id="wc-max-words",
                        min=30, max=200, step=10, value=100,
                        marks={30: '30', 100: '100', 200: '200'}
                    )
                ], md=4),
                dbc.Col([
                    html.Label("カテゴリ"),
                    dcc.Dropdown(
                        id="wc-category",
                        options=[
                            {"label": "全体", "value": "all"},
                            {"label": "ポジティブ系", "value": "ポジティブ系"},
                            {"label": "ネガティブ系", "value": "ネガティブ系"},
                            {"label": "ニュートラル系", "value": "ニュートラル系"}
                        ],
                        value="all",
                        clearable=False
                    )
                ], md=4),
                dbc.Col([
                    html.Label("カラーマップ"),
                    dcc.Dropdown(
                        id="wc-colormap",
                        options=[
                            {"label": "Viridis", "value": "viridis"},
                            {"label": "Plasma", "value": "plasma"},
                            {"label": "Inferno", "value": "inferno"},
                            {"label": "Coolwarm", "value": "coolwarm"}
                        ],
                        value="viridis",
                        clearable=False
                    )
                ], md=4),
            ]),
            dbc.Row([
                dbc.Col([
                    dbc.Button([
                        html.I(className="fas fa-sync me-2"),
                        "ワードクラウド生成"
                    ], id="wc-generate-btn", color="primary", className="mt-3")
                ], width="auto")
            ])
        ])
    ], className="mb-4"),
    
    # ワードクラウド表示
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("ワードクラウド"),
                dbc.CardBody([
                    dcc.Loading(
                        html.Div(id="wc-image-container", className="text-center"),
                        type="circle"
                    )
                ])
            ])
        ], md=8),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("頻出単語 TOP20"),
                dbc.CardBody([
                    dcc.Loading(html.Div(id="wc-top-words"))
                ])
            ])
        ], md=4),
    ], className="mb-4"),
    
    # 感情分類別比較
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("感情分類別 頻出単語比較"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="wc-emotion-comparison"))
                ])
            ])
        ], md=12),
    ], className="mb-4"),
    
    # 役割別頻出単語
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("役割別 頻出単語"),
                dbc.CardBody([
                    dcc.Loading(dcc.Graph(id="wc-role-words"))
                ])
            ])
        ], md=12),
    ]),
])


@callback(
    [Output("wc-image-container", "children"),
     Output("wc-top-words", "children")],
    [Input("wc-generate-btn", "n_clicks")],
    [State("wc-max-words", "value"),
     State("wc-category", "value"),
     State("wc-colormap", "value")]
)
def update_wordcloud(n_clicks, max_words, category, colormap):
    """ワードクラウドを更新"""
    if not n_clicks:
        return html.P("「ワードクラウド生成」ボタンをクリックしてください", className="text-muted"), html.P("")
    
    try:
        df = get_all_data()
        
        if df.empty or 'god_comment' not in df.columns:
            return html.P("データなし", className="text-danger"), html.P("")
        
        # カテゴリフィルタ
        if category != "all":
            df = df[df['ai_category'] == category]
        
        # コメントを結合
        all_text = ' '.join(df['god_comment'].dropna().astype(str))
        
        # ワードクラウド生成
        img_src = create_wordcloud_image(all_text, max_words, colormap)
        
        if img_src:
            img_element = html.Img(src=img_src, style={"maxWidth": "100%", "height": "auto"})
        else:
            img_element = html.P("ワードクラウド生成に失敗しました", className="text-danger")
        
        # TOP20単語
        from collections import Counter
        from janome.tokenizer import Tokenizer
        
        tokenizer = Tokenizer()
        stop_words = {'の', 'に', 'は', 'を', 'た', 'が', 'で', 'て', 'と', 'し', 'です', 'ます', 'ん'}
        
        words = []
        for token in tokenizer.tokenize(all_text):
            pos = token.part_of_speech.split(',')[0]
            word = token.surface
            if pos in ['名詞', '動詞', '形容詞'] and word not in stop_words and len(word) > 1:
                words.append(word)
        
        word_counts = Counter(words).most_common(20)
        
        top_words_list = html.Ol([
            html.Li(f"{word}: {count}回") for word, count in word_counts
        ], style={"fontSize": "0.9rem"})
        
        return img_element, top_words_list
    except Exception as e:
        return html.P(f"エラー: {str(e)}", className="text-danger"), html.P("")


@callback(
    Output("wc-emotion-comparison", "figure"),
    Input("wc-generate-btn", "n_clicks")
)
def update_emotion_comparison(n_clicks):
    """感情分類別頻出単語比較"""
    try:
        df = get_all_data()
        
        if df.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        from collections import Counter
        from janome.tokenizer import Tokenizer
        
        tokenizer = Tokenizer()
        stop_words = {'の', 'に', 'は', 'を', 'た', 'が', 'で', 'て', 'と', 'し', 'です', 'ます', 'ん'}
        
        emotion_words = {}
        
        for emotion in df['ai_category'].dropna().unique():
            text = ' '.join(df[df['ai_category'] == emotion]['god_comment'].dropna().astype(str))
            
            words = []
            for token in tokenizer.tokenize(text):
                pos = token.part_of_speech.split(',')[0]
                word = token.surface
                if pos in ['名詞', '動詞', '形容詞'] and word not in stop_words and len(word) > 1:
                    words.append(word)
            
            emotion_words[emotion] = Counter(words).most_common(10)
        
        # 横棒グラフで表示
        fig = go.Figure()
        
        colors = {'ポジティブ系': '#2ecc71', 'ネガティブ系': '#e74c3c', 'ニュートラル系': '#3498db'}
        
        for emotion, word_counts in emotion_words.items():
            if word_counts:
                words, counts = zip(*word_counts)
                fig.add_trace(go.Bar(
                    y=[f"{w} ({emotion[:3]})" for w in words],
                    x=counts,
                    orientation='h',
                    name=emotion,
                    marker_color=colors.get(emotion, '#888')
                ))
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=500,
            barmode='group',
            legend=dict(orientation='h', y=-0.1)
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)


@callback(
    Output("wc-role-words", "figure"),
    Input("wc-generate-btn", "n_clicks")
)
def update_role_words(n_clicks):
    """役割別頻出単語"""
    try:
        df = get_all_data()
        
        if df.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        from collections import Counter
        from janome.tokenizer import Tokenizer
        
        tokenizer = Tokenizer()
        stop_words = {'の', 'に', 'は', 'を', 'た', 'が', 'で', 'て', 'と', 'し', 'です', 'ます', 'ん'}
        
        # 上位4役割
        top_roles = df['role_upper'].value_counts().head(4).index.tolist()
        
        data = []
        
        for role in top_roles:
            text = ' '.join(df[df['role_upper'] == role]['god_comment'].dropna().astype(str))
            
            words = []
            for token in tokenizer.tokenize(text):
                pos = token.part_of_speech.split(',')[0]
                word = token.surface
                if pos in ['名詞', '動詞', '形容詞'] and word not in stop_words and len(word) > 1:
                    words.append(word)
            
            for word, count in Counter(words).most_common(8):
                data.append({'role': role[:10], 'word': word, 'count': count})
        
        df_plot = pd.DataFrame(data)
        
        if df_plot.empty:
            return go.Figure().add_annotation(text="データなし", showarrow=False)
        
        fig = px.bar(
            df_plot,
            x='word',
            y='count',
            color='role',
            barmode='group',
            labels={'word': '単語', 'count': '出現回数', 'role': '役割'}
        )
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=400,
            legend=dict(orientation='h', y=-0.15),
            xaxis_tickangle=-30
        )
        return fig
    except Exception as e:
        return go.Figure().add_annotation(text=f"エラー: {str(e)}", showarrow=False)

