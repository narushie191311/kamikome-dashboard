"""
神コメント分析ダッシュボード - メインアプリケーション
Plotly Dash + Supabase
"""

import os
from dotenv import load_dotenv

# 環境変数を読み込み（.envファイルから）
load_dotenv()

import dash
from dash import Dash, html, dcc, page_container
import dash_bootstrap_components as dbc
import dash_auth

# アプリケーション作成
app = Dash(
    __name__,
    use_pages=True,
    external_stylesheets=[
        dbc.themes.CYBORG,  # ダークテーマ
        dbc.icons.FONT_AWESOME
    ],
    suppress_callback_exceptions=True,
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"}
    ]
)

# Basic認証設定
DASH_USER = os.environ.get("DASH_USER", "admin")
DASH_PASSWORD = os.environ.get("DASH_PASSWORD", "password")

VALID_USERNAME_PASSWORD_PAIRS = {
    DASH_USER: DASH_PASSWORD
}

auth = dash_auth.BasicAuth(app, VALID_USERNAME_PASSWORD_PAIRS)

# サーバー（Gunicorn用）
server = app.server

# ナビゲーションバー
navbar = dbc.Navbar(
    dbc.Container([
        dbc.Row([
            dbc.Col([
                html.I(className="fas fa-comments me-2"),
                dbc.NavbarBrand("神コメ分析ダッシュボード", className="ms-2")
            ], width="auto"),
        ], align="center", className="g-0"),
        dbc.NavbarToggler(id="navbar-toggler"),
        dbc.Collapse(
            dbc.Nav([
                dbc.NavItem(dbc.NavLink([
                    html.I(className="fas fa-home me-1"), "Overview"
                ], href="/", active="exact")),
                dbc.NavItem(dbc.NavLink([
                    html.I(className="fas fa-chart-line me-1"), "Engagement"
                ], href="/engagement", active="exact")),
                dbc.NavItem(dbc.NavLink([
                    html.I(className="fas fa-heart me-1"), "Emotion"
                ], href="/emotion", active="exact")),
                dbc.NavItem(dbc.NavLink([
                    html.I(className="fas fa-tags me-1"), "Role"
                ], href="/role", active="exact")),
                dbc.NavItem(dbc.NavLink([
                    html.I(className="fas fa-calendar me-1"), "Timeline"
                ], href="/timeline", active="exact")),
                dbc.NavItem(dbc.NavLink([
                    html.I(className="fas fa-user me-1"), "Account"
                ], href="/account", active="exact")),
                dbc.NavItem(dbc.NavLink([
                    html.I(className="fas fa-cloud me-1"), "WordCloud"
                ], href="/wordcloud", active="exact")),
            ], className="ms-auto", navbar=True),
            id="navbar-collapse",
            navbar=True,
        ),
    ], fluid=True),
    color="dark",
    dark=True,
    sticky="top",
    className="mb-4"
)

# フッター
footer = html.Footer(
    dbc.Container([
        html.Hr(),
        html.P([
            "© 2025 神コメ分析ダッシュボード | ",
            html.A("Powered by Dash", href="https://dash.plotly.com/", target="_blank"),
            " & ",
            html.A("Supabase", href="https://supabase.com/", target="_blank")
        ], className="text-center text-muted")
    ]),
    className="mt-5"
)

# レイアウト
app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    navbar,
    dbc.Container([
        page_container
    ], fluid=True, className="px-4"),
    footer
])


# ナビバー折りたたみコールバック
@app.callback(
    dash.Output("navbar-collapse", "is_open"),
    [dash.Input("navbar-toggler", "n_clicks")],
    [dash.State("navbar-collapse", "is_open")],
)
def toggle_navbar_collapse(n, is_open):
    if n:
        return not is_open
    return is_open


if __name__ == "__main__":
    # 開発サーバー起動
    app.run(debug=True, host="0.0.0.0", port=8050)

