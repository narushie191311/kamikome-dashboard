-- ============================================================
-- Supabase テーブル定義
-- 神コメント分析ダッシュボード用
-- ============================================================

-- メインテーブル: god_comments
CREATE TABLE IF NOT EXISTS god_comments (
    id SERIAL PRIMARY KEY,
    t TEXT,                           -- T列
    detail TEXT,                      -- 詳細
    views BIGINT,                     -- 再生数
    favorites BIGINT,                 -- お気に入り
    shares BIGINT,                    -- 共有
    comments_count BIGINT,            -- コメント数
    saves BIGINT,                     -- 保存
    post_date DATE,                   -- 日付
    account_name TEXT,                -- アカウント名
    male_ratio FLOAT,                 -- 男性比率
    female_ratio FLOAT,               -- 女性比率
    summary TEXT,                     -- 要約
    category TEXT,                    -- 分類
    emotion TEXT,                     -- 感情
    god_comment TEXT,                 -- 神コメント本文
    god_comment_likes BIGINT,         -- 神コメいいね数
    emotion_classification TEXT,      -- 神コメ_感情分類_改善
    emotion_confidence FLOAT,         -- 神コメ_感情信頼度
    emotion_category TEXT,            -- 感情_カテゴリ_改善
    category_integrated TEXT,         -- 分類_統合_改善
    ai_classification TEXT,           -- 神コメ_AI分類_全件
    ai_confidence FLOAT,              -- 神コメ_AI信頼度_全件
    dict_category TEXT,               -- 辞書_大分類
    ai_category TEXT,                 -- AI_大分類
    role_upper TEXT,                  -- 役割_上位
    role_detail TEXT,                 -- 役割_細分類
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- インデックス作成（検索高速化）
CREATE INDEX IF NOT EXISTS idx_god_comments_ai_category ON god_comments(ai_category);
CREATE INDEX IF NOT EXISTS idx_god_comments_role_upper ON god_comments(role_upper);
CREATE INDEX IF NOT EXISTS idx_god_comments_post_date ON god_comments(post_date);
CREATE INDEX IF NOT EXISTS idx_god_comments_account_name ON god_comments(account_name);

-- Row Level Security（RLS）を有効化
ALTER TABLE god_comments ENABLE ROW LEVEL SECURITY;

-- 読み取り専用ポリシー（認証なしでも読み取り可能）
CREATE POLICY "Allow public read access" ON god_comments
    FOR SELECT USING (true);

-- 挿入ポリシー（認証ユーザーのみ）
CREATE POLICY "Allow authenticated insert" ON god_comments
    FOR INSERT WITH CHECK (true);

-- コメント追加
COMMENT ON TABLE god_comments IS 'TikTok神コメント分析データ';
COMMENT ON COLUMN god_comments.god_comment IS 'いいね1000以上の神コメント本文';
COMMENT ON COLUMN god_comments.ai_category IS 'AI感情分類（ポジティブ系/ネガティブ系/ニュートラル系）';
COMMENT ON COLUMN god_comments.role_upper IS 'コメント役割の上位分類';

