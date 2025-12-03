# alembic/versions/0001_create_core_tables.py
"""create core tables

Revision ID: 0001
Revises:
Create Date: 2025-12-03 00:00:00
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enum для статуса контакта
    contact_status = sa.Enum("open", "closed", name="contact_status")

    # Таблица operators
    op.create_table(
        "operators",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(length=120), nullable=False, unique=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        sa.Column("load_limit", sa.Integer(), nullable=False, server_default=sa.text("10")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.CheckConstraint("load_limit >= 0", name="ck_operator_load_limit_nonneg"),
    )

    # Таблица leads
    op.create_table(
        "leads",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("external_key", sa.String(length=128), nullable=True, unique=True),
        sa.Column("email", sa.String(length=320), nullable=True, unique=True),
        sa.Column("phone", sa.String(length=32), nullable=True, unique=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
    )

    # Таблица sources
    op.create_table(
        "sources",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(length=120), nullable=False, unique=True),
    )

    # Таблица contacts
    op.create_table(
        "contacts",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("lead_id", sa.Integer(), sa.ForeignKey("leads.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("operator_id", sa.Integer(), sa.ForeignKey("operators.id", ondelete="SET NULL"), nullable=True),
        sa.Column("status", contact_status, nullable=False, server_default=sa.text("'open'")),
        sa.Column("payload", sa.JSON(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_contacts_status_created_at", "contacts", ["status", "created_at"])
    op.create_index(op.f("ix_contacts_lead_id"), "contacts", ["lead_id"])
    op.create_index(op.f("ix_contacts_source_id"), "contacts", ["source_id"])
    op.create_index(op.f("ix_contacts_operator_id"), "contacts", ["operator_id"])

    # Таблица распределения весов
    op.create_table(
        "source_operator_weights",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id", ondelete="CASCADE"), nullable=False),
        sa.Column("operator_id", sa.Integer(), sa.ForeignKey("operators.id", ondelete="CASCADE"), nullable=False),
        sa.Column("weight", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.UniqueConstraint("source_id", "operator_id", name="uq_weight_source_operator"),
        sa.CheckConstraint("weight >= 0", name="ck_weight_nonneg"),
    )
    op.create_index(op.f("ix_source_operator_weights_source_id"), "source_operator_weights", ["source_id"])
    op.create_index(op.f("ix_source_operator_weights_operator_id"), "source_operator_weights", ["operator_id"])


def downgrade() -> None:
    op.drop_index(op.f("ix_source_operator_weights_operator_id"), table_name="source_operator_weights")
    op.drop_index(op.f("ix_source_operator_weights_source_id"), table_name="source_operator_weights")
    op.drop_table("source_operator_weights")

    op.drop_index(op.f("ix_contacts_operator_id"), table_name="contacts")
    op.drop_index(op.f("ix_contacts_source_id"), table_name="contacts")
    op.drop_index(op.f("ix_contacts_lead_id"), table_name="contacts")
    op.drop_index("ix_contacts_status_created_at", table_name="contacts")
    op.drop_table("contacts")

    op.drop_table("sources")
    op.drop_table("leads")
    op.drop_table("operators")

    # Тип enum удалится автоматически в SQLite; в Postgres его можно удалить явно при необходимости.
    try:
        sa.Enum(name="contact_status").drop(op.get_bind(), checkfirst=True)
    except Exception:
        pass
