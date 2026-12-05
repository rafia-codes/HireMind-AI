from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy import select
from .database import Base, engine, SessionLocal
from .models import Job, Candidate, ChatMessage
from .schemas import JobCreate, CandidateInput, ChatInput
from .services.embeddings import embed_text
from .services.search import recommend_jobs
from .services.agent import answer_with_agent
import json

BASE_DIR = Path(__file__).resolve().parent.parent
app = FastAPI(title="HireMind AI", version="0.1.0",
              description="Semantic job matching and recruitment assistant MVP")

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    seed_jobs()

def seed_jobs():
    samples = [
        ("Python Backend Intern", "Build REST APIs using Python, FastAPI, PostgreSQL and write tests.", "Remote", "Internship", "Python, FastAPI, SQL, PostgreSQL"),
        ("Junior Backend Developer", "Develop scalable backend services, database queries and API integrations.", "Bengaluru", "Entry level", "Python, SQL, APIs, Docker"),
        ("Frontend React Developer", "Create responsive web interfaces using React, TypeScript and modern CSS.", "Gurugram", "Entry level", "React, JavaScript, TypeScript, CSS"),
        ("Machine Learning Intern", "Prepare datasets, train basic machine learning models and evaluate experiments.", "Remote", "Internship", "Python, pandas, scikit-learn, ML"),
        ("AI Application Engineer Intern", "Build LLM-powered applications with prompts, tool calling, embeddings and retrieval.", "Gurugram", "Internship", "Python, LLM, embeddings, FastAPI"),
        ("Full Stack Developer", "Build web applications using React, Node.js, REST APIs and relational databases.", "Hyderabad", "Entry level", "React, Node.js, JavaScript, SQL"),
        ("Data Analyst Intern", "Query datasets, create reports and communicate insights using SQL and Python.", "Pune", "Internship", "SQL, Python, analytics, Excel"),
        ("DevOps Intern", "Work with CI/CD pipelines, containers, cloud deployments and monitoring.", "Remote", "Internship", "Docker, Linux, CI/CD, cloud"),
        ("Java Backend Engineer", "Develop backend applications and services using Java, Spring and SQL.", "Noida", "Entry level", "Java, Spring Boot, SQL, APIs"),
        ("Software Engineer - Platform", "Design reliable services, debug production issues and improve backend performance.", "Bengaluru", "Entry level", "Backend, Python, databases, distributed systems"),
        ("NLP Research Intern", "Experiment with text processing, transformer models and semantic similarity.", "Remote", "Internship", "Python, NLP, transformers, embeddings"),
        ("QA Automation Intern", "Write automated API and UI tests and report software defects.", "Gurugram", "Internship", "Python, testing, APIs, automation"),
    ]
    with SessionLocal() as db:
        if db.scalar(select(Job.id).limit(1)) is not None:
            return
        for title, description, location, experience, skills in samples:
            content = f"{title}. {description}. Skills: {skills}. Location: {location}. Experience: {experience}"
            db.add(Job(title=title, description=description, location=location,
                       experience=experience, skills=skills,
                       embedding=json.dumps(embed_text(content))))
        db.commit()

@app.get("/")
def home():
    return FileResponse(BASE_DIR / "frontend" / "index.html")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/jobs")
def list_jobs():
    with SessionLocal() as db:
        jobs = db.scalars(select(Job).order_by(Job.id)).all()
        return [j.to_dict() for j in jobs]

@app.post("/api/jobs")
def create_job(payload: JobCreate):
    content = f"{payload.title}. {payload.description}. Skills: {payload.skills}. Location: {payload.location}. Experience: {payload.experience}"
    with SessionLocal() as db:
        job = Job(**payload.model_dump(), embedding=json.dumps(embed_text(content)))
        db.add(job)
        db.commit()
        db.refresh(job)
        return job.to_dict()

@app.post("/api/recommend")
def recommend(payload: CandidateInput):
    profile = f"Skills: {payload.skills}. Experience: {payload.experience}. Preferred role: {payload.preferred_role}. Interests: {payload.interests}. Location: {payload.location}"
    with SessionLocal() as db:
        candidate = db.scalar(select(Candidate).where(Candidate.email == payload.email))
        if candidate is None:
            candidate = Candidate(email=payload.email, skills=payload.skills,
                                  experience=payload.experience,
                                  preferred_role=payload.preferred_role,
                                  interests=payload.interests, location=payload.location)
            db.add(candidate)
        else:
            candidate.skills, candidate.experience = payload.skills, payload.experience
            candidate.preferred_role, candidate.interests = payload.preferred_role, payload.interests
            candidate.location = payload.location
        db.commit()
        jobs = db.scalars(select(Job)).all()
        results = recommend_jobs(profile, jobs, payload.location)
        return {"candidate": payload.model_dump(), "recommendations": results}

@app.post("/api/chat")
def chat(payload: ChatInput):
    with SessionLocal() as db:
        candidate = db.scalar(select(Candidate).where(Candidate.email == payload.email))
        if not candidate:
            raise HTTPException(404, "Create a candidate profile first.")
        db.add(ChatMessage(email=payload.email, role="user", content=payload.message))
        db.commit()
        history = db.scalars(select(ChatMessage).where(
            ChatMessage.email == payload.email).order_by(ChatMessage.id.desc()).limit(8)).all()
        history = list(reversed(history))
        jobs = db.scalars(select(Job)).all()
        response = answer_with_agent(payload.message, candidate, jobs, history)
        db.add(ChatMessage(email=payload.email, role="assistant", content=response["answer"]))
        db.commit()
        return response

@app.get("/api/profile/{email}")
def get_profile(email: str):
    with SessionLocal() as db:
        candidate = db.scalar(select(Candidate).where(Candidate.email == email))
        if not candidate:
            raise HTTPException(404, "Profile not found")
        return candidate.to_dict()

app.mount("/static", StaticFiles(directory=BASE_DIR / "frontend"), name="static")
