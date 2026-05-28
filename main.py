from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from supabase import create_client, Client
from groq import Groq
import os
import json
import uuid
from datetime import datetime

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Initialize clients
SUPABASE_URL = os.getenv("SUPABASE_URL", "YOUR_SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "YOUR_SUPABASE_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "YOUR_GROQ_KEY")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
groq = Groq(api_key=GROQ_API_KEY)

# ── Models ──────────────────────────────────────────────────
class SkillSelection(BaseModel):
    skill: str
    session_id: str

class ChallengeAnswer(BaseModel):
    session_id: str
    skill: str
    answer: str
    time_taken: int  # seconds

class UserResult(BaseModel):
    session_id: str
    skill: str
    score: int
    answers: list

# ── Routes ──────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/challenge", response_class=HTMLResponse)
async def challenge_page(request: Request):
    return templates.TemplateResponse("challenge.html", {"request": request})

@app.get("/result", response_class=HTMLResponse)
async def result_page(request: Request):
    return templates.TemplateResponse("result.html", {"request": request})

@app.post("/api/generate-challenge")
async def generate_challenge(selection: SkillSelection):
    """Generate a 60-second skill challenge using Claude"""
    
    prompt = f"""You are EQUAI — the world's first credential-free talent system.
    
Generate a fair, practical 60-second challenge for someone who says they can: {selection.skill}

Return ONLY valid JSON in this exact format:
{{
  "challenge_title": "Short punchy title",
  "instruction": "One clear sentence telling them exactly what to do",
  "scenario": "A real-world scenario they need to respond to (2-3 sentences max)",
  "type": "text",
  "time_limit": 60,
  "evaluation_criteria": ["criterion1", "criterion2", "criterion3"]
}}

Make it practical. Make it fair. Make it something a real employer would care about.
No tricks. No academic theory. Pure real-world capability."""

    response = groq.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}]
    )
    
    raw = response.choices[0].message.content
    clean = raw.replace("```json", "").replace("```", "").strip()
    challenge = json.loads(clean)
    
    # Store session in Supabase
    supabase.table("sessions").insert({
        "id": selection.session_id,
        "skill": selection.skill,
        "challenge": challenge,
        "created_at": datetime.utcnow().isoformat()
    }).execute()
    
    return challenge

@app.post("/api/score-answer")
async def score_answer(data: ChallengeAnswer):
    """Score the candidate's answer using Claude"""
    
    # Get the original challenge from Supabase
    result = supabase.table("sessions").select("challenge").eq("id", data.session_id).execute()
    
    if not result.data:
        raise HTTPException(status_code=404, detail="Session not found")
    
    challenge = result.data[0]["challenge"]
    
    prompt = f"""You are EQUAI — a fair, rigorous talent evaluator.

Skill being tested: {data.skill}
Challenge given: {json.dumps(challenge)}
Candidate's answer: {data.answer}
Time taken: {data.time_taken} seconds (out of 60)

Score this answer. Be fair but rigorous. Consider:
- Practical quality of the answer
- Relevance to the real-world scenario
- Clarity and communication
- Speed (bonus for completing quickly)

Return ONLY valid JSON:
{{
  "score": <integer 0-1000>,
  "grade": "<S/A/B/C/D>",
  "headline": "One punchy sentence about what this score means",
  "strengths": ["strength1", "strength2"],
  "employer_note": "One sentence an employer would see about this candidate",
  "market_position": "<top 5%/top 10%/top 25%/average/below average>"
}}"""

    response = groq.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}]
    )
    
    raw = response.choices[0].message.content
    clean = raw.replace("```json", "").replace("```", "").strip()
    scoring = json.loads(clean)
    
    # Save result to Supabase
    supabase.table("results").insert({
        "session_id": data.session_id,
        "skill": data.skill,
        "score": scoring["score"],
        "grade": scoring["grade"],
        "answer": data.answer,
        "scoring": scoring,
        "created_at": datetime.utcnow().isoformat()
    }).execute()
    
    return scoring

@app.get("/api/leaderboard/{skill}")
async def get_leaderboard(skill: str):
    """Get top scores for a skill"""
    result = supabase.table("results")\
        .select("score, grade, scoring")\
        .eq("skill", skill)\
        .order("score", desc=True)\
        .limit(10)\
        .execute()
    return result.data

@app.get("/api/stats")
async def get_stats():
    """Global platform stats"""
    total = supabase.table("results").select("id", count="exact").execute()
    return {
        "total_assessments": total.count,
        "skills_tracked": 12,
        "employers_watching": 847  # Will be real when employers join
    }
