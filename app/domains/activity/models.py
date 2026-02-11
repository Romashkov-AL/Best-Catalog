from __future__ import annotations

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.core.database import Base


class Activity(Base):
    """Модель вида деятельности."""

    __tablename__ = "activities"

    name: Mapped[str] = mapped_column(
        String(255), 
        nullable=False, 
        index=True,
        doc="Название вида деятельности",
    )
    parent_id: Mapped[str | None] = mapped_column(
        String(36), 
        ForeignKey("activities.id", ondelete="CASCADE"), 
        nullable=True,
        doc="Родительская категория",
    )

    parent: Mapped["Activity"] = relationship(
        remote_side="Activity.id",
        back_populates="children",
    )
    children: Mapped[list["Activity"]] = relationship(
        back_populates="parent",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    organization_links: Mapped[list["ActivityOrganization"]] = relationship(
        back_populates="activity",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    organizations: Mapped[list["Organization"]] = relationship(
        secondary="activity_organizations",
        back_populates="activities",
        viewonly=True,
        lazy="selectin",
    )

    def __str__(self) -> str:
        return f"Activity (id={self.id}, name={self.name})."

    @validates('parent_id')
    def validate_parent_depth(self, key, parent_id):
        if parent_id is not None and parent_id == self.id:
            raise ValueError(
                "Данный вид деятельности не может быть родителем сам себе!",
            )
        return parent_id
