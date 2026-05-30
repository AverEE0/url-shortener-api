"""URL Shortener API.

Небольшой, но полноценный REST-сервис сокращения ссылок на FastAPI:
создание короткой ссылки, редирект, статистика переходов.
Хранилище — SQLite через SQLAlchemy.
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from . import crud, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="URL Shortener API",
    description="Сервис сокращения ссылок: создать короткую ссылку, перейти по ней, посмотреть статистику.",
    version="1.0.0",
)


@app.get("/", tags=["health"])
def root():
    return {"service": "url-shortener", "status": "ok"}


@app.post("/links", response_model=schemas.LinkOut, status_code=201, tags=["links"])
def create_link(payload: schemas.LinkCreate, db: Session = Depends(get_db)):
    """Создать короткую ссылку для переданного URL."""
    link = crud.create_link(db, str(payload.url))
    return link


@app.get("/links/{code}/stats", response_model=schemas.LinkStats, tags=["links"])
def link_stats(code: str, db: Session = Depends(get_db)):
    """Статистика по короткой ссылке: оригинал и число переходов."""
    link = crud.get_link(db, code)
    if not link:
        raise HTTPException(status_code=404, detail="Ссылка не найдена")
    return link


@app.get("/{code}", tags=["redirect"])
def follow(code: str, db: Session = Depends(get_db)):
    """Редирект на оригинальный URL с инкрементом счётчика."""
    link = crud.get_link(db, code)
    if not link:
        raise HTTPException(status_code=404, detail="Ссылка не найдена")
    crud.increment_clicks(db, link)
    return RedirectResponse(url=link.original_url)
