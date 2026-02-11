from __future__ import annotations

from sqlalchemy import Float, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Building(Base):
    """Модель здания."""

    __tablename__ = "buildings"

    address: Mapped[str] = mapped_column(
        String(500), 
        nullable=False, 
        index=True,
        doc="Полный адрес здания",
    )
    latitude: Mapped[float] = mapped_column(
        Float, 
        nullable=False,
        doc="Географическая широта",
    )
    longitude: Mapped[float] = mapped_column(
        Float, 
        nullable=False,
        doc="Географическая долгота",
    )

    organizations: Mapped[list["Organization"]] = relationship(
        back_populates="building", 
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def __str__(self) -> str:
        return f"Building (id={self.id}, address={self.address})."
