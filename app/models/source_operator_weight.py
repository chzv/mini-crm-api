# app/models/source_operator_weight.py
from __future__ import annotations

from sqlalchemy import CheckConstraint, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class SourceOperatorWeight(Base):
    __tablename__ = "source_operator_weights"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    source_id: Mapped[int] = mapped_column(
        ForeignKey("sources.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    operator_id: Mapped[int] = mapped_column(
        ForeignKey("operators.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    weight: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")

    # Связи
    source = relationship("Source", back_populates="source_weights")
    operator = relationship("Operator", back_populates="source_weights")

    __table_args__ = (
        UniqueConstraint("source_id", "operator_id", name="uq_weight_source_operator"),
        CheckConstraint("weight >= 0", name="ck_weight_nonneg"),
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<SOW id={self.id} source={self.source_id} operator={self.operator_id} weight={self.weight}>"
