# EQUAI EQUAL — Credential-Free Talent System

**60 seconds. No CV. No diploma. Your score speaks for you.**

---

## Architecture

```
equai-equal/
├── main.py              # FastAPI backend + all API routes
├── templates/
│   ├── index.html       # Skill selection (home)
│   ├── challenge.html   # 60-second challenge
│   └── result.html      # Score reveal + share
├── schema.sql           # Supabase database setup
├── requirements.txt     # Python dependencies
├── vercel.json          # Vercel deployment config
└── .env.example         # Environment variables template
```

## How It Works

1. User selects a skill (or types their own)
2. Claude generates a real-world 60-second challenge for that skill
3. User answers — timer counts down visibly
4. Claude scores the answer (0-1000) with grade, market position, employer note
5. Score is saved to Supabase — leaderboard updates live
6. User gets a shareable score card

---

## STEP 1 — Supabase Setup (5 minutes)

1. Go to https://supabase.com — create free account
2. Create new project (any name, any region)
3. Go to **SQL Editor** → paste the entire contents of `schema.sql` → Run
4. Go to **Project Settings → API**
5. Copy:
   - `Project URL` → this is your `SUPABASE_URL`
   - `anon public` key → this is your `SUPABASE_KEY`

---

## STEP 2 — Anthropic API Key (2 minutes)

1. Go to https://console.anthropic.com
2. Create API key
3. Copy it → this is your `ANTHROPIC_API_KEY`

---

## STEP 3 — Local Setup (3 minutes)

```bash
# Clone or create the project folder
cd equai-equal

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Mac/Linux
# OR
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Create your .env file
cp .env.example .env
# Open .env and fill in your three keys

# Run locally
uvicorn main:app --reload --port 8000
```

Open http://localhost:8000 — it's live.

---

## STEP 4 — Deploy to Vercel (free, 5 minutes)

```bash
# Install Vercel CLI
npm i -g vercel

# Login
vercel login

# Deploy from project folder
vercel

# Add environment variables
vercel env add SUPABASE_URL
vercel env add SUPABASE_KEY
vercel env add ANTHROPIC_API_KEY

# Deploy to production
vercel --prod
```

Your URL: `equai-equal.vercel.app` (or custom)

---

## STEP 5 — GitHub Setup

```bash
# In project folder
git init
git add .
git commit -m "EQUAI Equal — initial launch"

# Create repo on github.com then:
git remote add origin https://github.com/samuerukuchimoto/equai-equal
git push -u origin main
```

Vercel auto-deploys on every push to main.

---

## API Endpoints

| Method | Endpoint | What it does |
|--------|----------|-------------|
| GET | `/` | Home page |
| GET | `/challenge` | Challenge page |
| GET | `/result` | Result page |
| POST | `/api/generate-challenge` | Generates 60s challenge via Claude |
| POST | `/api/score-answer` | Scores answer via Claude, saves to Supabase |
| GET | `/api/leaderboard/{skill}` | Top 10 scores for a skill |
| GET | `/api/stats` | Platform-wide stats |

---

## The Viral Loop

1. User scores → gets shareable card
2. Card says: *"I scored 847 in UX. Beat me."*
3. Friend clicks link → lands on EQUAI → takes challenge
4. Score saved → leaderboard grows → employers notice
5. Employer searches skill → finds ranked candidates → reaches out

**The leaderboard IS the product moat.**
Every score makes the next score more valuable.

---

## Next Features (build in this order)

1. **Employer dashboard** — search candidates by skill + score
2. **Email capture** — optional, after score reveal ("employers can find you")
3. **Multi-skill profiles** — stack multiple scores into one profile
4. **Challenge sharing** — "I challenge you to beat my score in [skill]"
5. **Employer notifications** — "3 new top scorers in Python this week"

---

## Stack

- **Frontend**: Pure HTML/CSS/JS — no framework, loads instantly
- **Backend**: FastAPI (Python) — fast, clean, production-ready
- **AI**: Anthropic Claude (challenge generation + scoring)
- **Database**: Supabase (PostgreSQL) — free tier handles 50k rows
- **Deployment**: Vercel — free, global CDN, auto-deploy from GitHub

---

## Cost at Launch

- Supabase: **$0** (free tier)
- Vercel: **$0** (free tier)
- Anthropic: ~**$0.003 per user** (2 Claude calls per session)
- Domain: **$0** (use vercel.app subdomain)

**First 10,000 users cost: ~$30 in API calls.**

---

*Built by Samuel Louissaint | EQUAI | equalitorai.vercel.app*
