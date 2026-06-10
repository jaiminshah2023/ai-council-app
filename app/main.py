from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select
from pathlib import Path

from app.db import init_db, get_session
from app.models import Expert, AgendaItem, BOARD_COLUMNS, COLUMN_DOT

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="AI Innovation Council", version="1.0.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request, "home.html", {"active": "home"})


@app.get("/agenda", response_class=HTMLResponse)
def agenda(request: Request, session: Session = Depends(get_session)):
    items = session.exec(select(AgendaItem).order_by(AgendaItem.position)).all()
    columns = {col: [] for col in BOARD_COLUMNS}
    for it in items:
        columns.setdefault(it.status, []).append(it)
    return templates.TemplateResponse(
        request, "agenda.html",
        {"active": "agenda", "columns": columns, "order": BOARD_COLUMNS, "dot": COLUMN_DOT},
    )


@app.get("/experts", response_class=HTMLResponse)
def experts(request: Request, session: Session = Depends(get_session)):
    all_experts = session.exec(select(Expert)).all()
    featured = [e for e in all_experts if e.featured]
    return templates.TemplateResponse(
        request, "experts.html",
        {"active": "experts", "featured": featured, "experts": all_experts},
    )


@app.get("/api/experts")
def api_experts(q: str = "", availability: str = "All", org: str = "All",
                session: Session = Depends(get_session)):
    rows = session.exec(select(Expert)).all()
    out = []
    for e in rows:
        if q and q.lower() not in e.name.lower():
            continue
        if availability != "All" and e.availability != availability:
            continue
        if org != "All" and e.org_type != org:
            continue
        out.append({
            "id": e.id, "name": e.name, "title": e.title, "initials": e.initials,
            "org_type": e.org_type, "location": e.location,
            "availability": e.availability, "expertise": e.expertise_list,
            "featured": e.featured,
        })
    return out


@app.get("/api/agenda")
def api_agenda(session: Session = Depends(get_session)):
    items = session.exec(select(AgendaItem).order_by(AgendaItem.position)).all()
    grouped = {col: [] for col in BOARD_COLUMNS}
    for it in items:
        grouped.setdefault(it.status, []).append({
            "id": it.id, "title": it.title, "company": it.company,
            "owner": it.owner_initials, "votes": it.votes, "comments": it.comments,
        })
    return grouped


@app.post("/api/agenda/{item_id}/vote")
def vote(item_id: int, session: Session = Depends(get_session)):
    item = session.get(AgendaItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Agenda item not found")
    item.votes += 1
    session.add(item)
    session.commit()
    session.refresh(item)
    return {"id": item.id, "votes": item.votes}


@app.post("/api/experts")
def add_expert(data: dict, session: Session = Depends(get_session)):
    expert = Expert(
        name=data.get("name", ""),
        title=data.get("title", ""),
        initials=data.get("initials", "")[:3].upper(),
        org_type=data.get("org_type", "Internal"),
        location=data.get("location", ""),
        availability=data.get("availability", "Available"),
        expertise=data.get("expertise", ""),
        featured=False,
    )
    session.add(expert)
    session.commit()
    session.refresh(expert)
    return {"id": expert.id, "name": expert.name}


@app.get("/healthz")
def healthz():
    return JSONResponse({"status": "ok"})
