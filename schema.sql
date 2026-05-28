-- Run this in your Supabase SQL editor

-- Sessions table (stores each challenge session)
CREATE TABLE sessions (
  id UUID PRIMARY KEY,
  skill TEXT NOT NULL,
  challenge JSONB NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Results table (stores scores)
CREATE TABLE results (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  session_id UUID REFERENCES sessions(id),
  skill TEXT NOT NULL,
  score INTEGER NOT NULL,
  grade TEXT NOT NULL,
  answer TEXT,
  scoring JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for leaderboard queries
CREATE INDEX results_skill_score ON results(skill, score DESC);

-- Enable Row Level Security (anonymous read for leaderboard)
ALTER TABLE results ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Anyone can read scores"
  ON results FOR SELECT
  USING (true);

CREATE POLICY "Anyone can insert scores"
  ON results FOR INSERT
  WITH CHECK (true);

ALTER TABLE sessions ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Anyone can insert sessions"
  ON sessions FOR INSERT
  WITH CHECK (true);

CREATE POLICY "Anyone can read their session"
  ON sessions FOR SELECT
  USING (true);
