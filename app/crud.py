"""Операции с БД: создание ссылки, поиск, счётчик переходов."""

import secrets
import string

from sqlalchemy.orm import Session

from . import models

ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 6


def generate_code(db: Session) -> str:
    """Генерирует уникальный короткий код."""
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))
        exists = db.query(models.Link).filter(models.Link.code == code).first()
        if not exists:
            return code


def create_link(db: Session, original_url: str) -> models.Link:
    link = models.Link(code=generate_code(db), original_url=original_url)
    db.add(link)
    db.commit()
    db.refresh(link)
    return link


def get_link(db: Session, code: str) -> models.Link | None:
    return db.query(models.Link).filter(models.Link.code == code).first()


def increment_clicks(db: Session, link: models.Link) -> None:
    link.clicks += 1
    db.commit()
