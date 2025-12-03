# tests/test_allocation.py
from __future__ import annotations

import random
from typing import Generator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.base import Base
from app.models.contact import Contact, ContactStatus
from app.models.lead import Lead
from app.models.operator import Operator
from app.models.source import Source
from app.models.source_operator_weight import SourceOperatorWeight
from app.repositories.contact_repo import ContactRepository
from app.repositories.source_repo import SourceRepository
from app.services.allocation import assign_operator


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


def _bootstrap_two_ops(db: Session) -> tuple[Source, Operator, Operator]:
    with db.begin():
        op1 = Operator(name="op1", is_active=True, load_limit=100)
        op2 = Operator(name="op2", is_active=True, load_limit=100)
        src = Source(name="web")
        db.add_all([op1, op2, src])
    db.refresh(op1); db.refresh(op2); db.refresh(src)

    # веса: задаём через репозиторий, как в боевом коде
    with db.begin():
        SourceRepository.set_weights(db, src.id, [(op1.id, 1), (op2.id, 9)])
    return src, op1, op2


def test_weighted_selection(db_session: Session) -> None:
    src, op1, op2 = _bootstrap_two_ops(db_session)

    # детерминируем случайность
    random.seed(123)
    picks = {op1.id: 0, op2.id: 0}
    trials = 1000
    for _ in range(trials):
        chosen = assign_operator(db_session, src.id)
        assert chosen in (op1.id, op2.id)
        picks[chosen] += 1

    ratio_op2 = picks[op2.id] / trials
    # ожидаем около 0.9 с допуском
    assert 0.85 <= ratio_op2 <= 0.95


def test_no_candidate_when_all_weights_zero(db_session: Session) -> None:
    with db_session.begin():
        op1 = Operator(name="op1", is_active=True, load_limit=5)
        op2 = Operator(name="op2", is_active=True, load_limit=5)
        src = Source(name="bot")
        db_session.add_all([op1, op2, src])
    db_session.refresh(op1); db_session.refresh(op2); db_session.refresh(src)

    with db_session.begin():
        SourceRepository.set_weights(db_session, src.id, [(op1.id, 0), (op2.id, 0)])

    assert assign_operator(db_session, src.id) is None


def test_no_candidate_when_overloaded(db_session: Session) -> None:
    with db_session.begin():
        op1 = Operator(name="op1", is_active=True, load_limit=1)
        op2 = Operator(name="op2", is_active=True, load_limit=1)
        src = Source(name="chat")
        lead = Lead(external_key="lead1")
        db_session.add_all([op1, op2, src, lead])
    db_session.refresh(op1); db_session.refresh(op2); db_session.refresh(src); db_session.refresh(lead)

    with db_session.begin():
        SourceRepository.set_weights(db_session, src.id, [(op1.id, 1), (op2.id, 1)])

    # Заполним лимит открытыми контактами по каждому оператору
    with db_session.begin():
        ContactRepository.create(db_session, lead_id=lead.id, source_id=src.id, operator_id=op1.id, payload=None, status=ContactStatus.open)
        ContactRepository.create(db_session, lead_id=lead.id, source_id=src.id, operator_id=op2.id, payload=None, status=ContactStatus.open)

    assert assign_operator(db_session, src.id) is None
