# tests/test_contacts.py
from __future__ import annotations

from typing import Generator, Optional

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.base import Base
from app.models.contact import ContactStatus
from app.models.operator import Operator
from app.models.source import Source
from app.repositories.contact_repo import ContactRepository
from app.repositories.source_repo import SourceRepository
from app.services.contact_service import register_contact


@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False}, future=True)
    Base.metadata.create_all(engine)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_register_contact_creates_lead_and_contact(db_session: Session) -> None:
    # Подготовим источник и одного активного оператора
    with db_session.begin():
        src = Source(name="site")
        op = Operator(name="alice", is_active=True, load_limit=10)
        db_session.add_all([src, op])
    db_session.refresh(src); db_session.refresh(op)

    # Назначим вес
    with db_session.begin():
        SourceRepository.set_weights(db_session, src.id, [(op.id, 1)])

    # Регистрируем обращение по lead_ref
    contact = register_contact(
        db_session,
        lead_ref={"email": "user@example.com"},
        source_id=src.id,
        payload={"text": "Hello"},
    )
    db_session.refresh(contact)

    assert contact.id is not None
    assert contact.lead_id is not None
    assert contact.source_id == src.id
    assert contact.operator_id == op.id
    assert contact.status == ContactStatus.open


def test_register_contact_without_operator_when_all_inactive(db_session: Session) -> None:
    with db_session.begin():
        src = Source(name="tg")
        op = Operator(name="bob", is_active=False, load_limit=10)
        db_session.add_all([src, op])
    db_session.refresh(src); db_session.refresh(op)

    with db_session.begin():
        SourceRepository.set_weights(db_session, src.id, [(op.id, 5)])

    # Поскольку оператор неактивен, assign_operator вернёт None, а контакт создастся без оператора
    contact = register_contact(
        db_session,
        lead_ref={"external_key": "ext-1"},
        source_id=src.id,
        payload={"msg": "ping"},
    )
    db_session.refresh(contact)
    assert contact.operator_id is None


def test_contact_status_close_and_reopen(db_session: Session) -> None:
    with db_session.begin():
        src = Source(name="vk")
        op = Operator(name="carol", is_active=True, load_limit=1)
        db_session.add_all([src, op])
    db_session.refresh(src); db_session.refresh(op)

    with db_session.begin():
        SourceRepository.set_weights(db_session, src.id, [(op.id, 1)])

    # Создадим одно обращение
    contact = register_contact(
        db_session,
        lead_ref={"phone": "12345"},
        source_id=src.id,
        payload=None,
    )
    db_session.refresh(contact)
    assert contact.status == ContactStatus.open
    assert contact.closed_at is None

    # Закрываем
    closed = ContactRepository.set_status(db_session, contact.id, ContactStatus.closed)
    db_session.commit()
    db_session.refresh(closed)
    assert closed.status == ContactStatus.closed
    assert closed.closed_at is not None

    # Переоткрываем
    reopened = ContactRepository.set_status(db_session, contact.id, ContactStatus.open)
    db_session.commit()
    db_session.refresh(reopened)
    assert reopened.status == ContactStatus.open
    assert reopened.closed_at is None
