"""
Seed the database with mock data matching the BuildMe screenshots.
Run:  python -m scripts.seed
Safe to re-run — clears existing rows first.
"""
from sqlmodel import Session, delete
from app.db import engine, init_db
from app.models import Expert, AgendaItem

EXPERTS = [
    dict(name="Dr. Sarah Chen", title="Principal Data Scientist", initials="DS",
         org_type="Internal", location="New York, NY", availability="Available",
         expertise="Machine Learning,Drug Discovery", featured=True),
    dict(name="Dr. Michael Rodriguez", title="AI Research Director", initials="DM",
         org_type="Internal", location="San Francisco, CA", availability="Limited",
         expertise="Natural Language Processing,Large Language Models", featured=True),
    dict(name="Dr. Emily Watson", title="Senior ML Engineer", initials="DE",
         org_type="Internal", location="Boston, MA", availability="Available",
         expertise="Computer Vision,Medical Imaging,Deep Learning", featured=True),
    dict(name="Dr. Robert Kim", title="AI Ethics Researcher", initials="DR",
         org_type="Internal", location="Chicago, IL", availability="Available",
         expertise="AI Ethics,Bias Detection", featured=True),
    dict(name="David Thompson", title="Senior Software Architect", initials="DT",
         org_type="External", location="Austin, TX", availability="Available",
         expertise="System Architecture,Cloud Architecture,AI Security", featured=False),
    dict(name="Dr. Amanda Foster", title="Computational Biology Director", initials="DA",
         org_type="Internal", location="Cambridge, MA", availability="Unavailable",
         expertise="Genomics,Bioinformatics,Machine Learning", featured=False),
    dict(name="Dr. Carlos Martinez", title="AI Regulatory Expert", initials="DC",
         org_type="External", location="Bethesda, MD", availability="Available",
         expertise="Regulatory Compliance,FDA Guidelines,AI Validation", featured=False),
]

AGENDA = [
    dict(title="AI-Powered Drug Discovery Pipeline", company="Pfizer",
         status="Backlog", owner_initials="MT", votes=7, comments=1, position=0),
    dict(title="LLM Integration for Clinical Trials", company="Microsoft",
         status="Backlog", owner_initials="", votes=0, comments=0, position=1),
    dict(title="AI Ethics & Governance Framework", company="Pfizer",
         status="Backlog", owner_initials="RK", votes=3, comments=2, position=2),
    dict(title="Chatbot for Internal Knowledge Base", company="OpenAI",
         status="Working", owner_initials="JK", votes=1, comments=1, position=0),
    dict(title="Computer Vision for Lab Automation", company="Google",
         status="Working", owner_initials="EW", votes=2, comments=0, position=1),
    dict(title="NLP for Adverse Event Detection", company="",
         status="Ready", owner_initials="SC", votes=1, comments=1, position=0),
    dict(title="AI Ethics Guidelines Review", company="",
         status="Ready", owner_initials="EW", votes=1, comments=0, position=1),
    dict(title="Q3 AI Initiatives Roadmap", company="",
         status="Scheduled", owner_initials="SC", votes=0, comments=0, position=0),
]


def run():
    init_db()
    with Session(engine) as s:
        s.exec(delete(AgendaItem))
        s.exec(delete(Expert))
        for e in EXPERTS:
            s.add(Expert(**e))
        for a in AGENDA:
            s.add(AgendaItem(**a))
        s.commit()
    print(f"Seeded {len(EXPERTS)} experts and {len(AGENDA)} agenda items.")


if __name__ == "__main__":
    run()
