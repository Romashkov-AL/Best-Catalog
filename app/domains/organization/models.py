from __future__ import annotations

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ActivityOrganization(Base):
    """Связующая модель организаций и видов деятельности."""

    __tablename__ = "activity_organizations"

    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
    )
    activity_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("activities.id", ondelete="CASCADE"),
    )
    is_primary: Mapped[bool] = mapped_column(
        default=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "activity_id",
            name="uq_org_activity",
        ),
    )

    organization: Mapped["Organization"] = relationship(
        back_populates="activity_links",
    )
    activity: Mapped["Activity"] = relationship(
        back_populates="organization_links",
    )


class PhoneNumber(Base):
    """Модель телефонного номера."""

    __tablename__ = "phone_numbers"

    number: Mapped[str] = mapped_column(
        String(15), 
        nullable=False,
        index=True,
        doc="Номер телефона",
    )
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )

    organization: Mapped["Organization"] = relationship(
        back_populates="phone_numbers",
    )

    def __str__(self) -> str:
        return f"PhoneNumber (id={self.id}, number={self.number})."


class Organization(Base):
    """Модель организации."""

    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(
        String(255), 
        nullable=False, 
        index=True,
        doc="Название организации",
    )
    description: Mapped[str | None] = mapped_column(
        String(3000), 
        nullable=True,
        doc="Описание организации",
    )
    building_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("buildings.id", ondelete="CASCADE"),
        nullable=False,
    )

    building: Mapped["Building"] = relationship(
        back_populates="organizations",
        lazy="joined",
    )
    phone_numbers: Mapped[list["PhoneNumber"]] = relationship(
        back_populates="organization",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    activity_links: Mapped[list["ActivityOrganization"]] = relationship(
        back_populates="organization",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    activities: Mapped[list["Activity"]] = relationship(
        secondary="activity_organizations",
        back_populates="organizations",
        viewonly=True,
        lazy="selectin",
    )

    def __str__(self) -> str:
        return f"Organization (id={self.id}, name={self.name})."
