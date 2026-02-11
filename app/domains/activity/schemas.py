from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ActivityBase(BaseModel):
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        json_schema_extra={"example": "Молочная продукция"},
    )
    parent_id: str | None = Field(
        default=None,
        min_length=36,
        max_length=36,
    )


class ActivityCreate(ActivityBase):
    pass


class ActivityUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    parent_id: str | None = Field(
        default=None,
        min_length=36,
        max_length=36,
    )


class ActivityInDB(ActivityBase):
    id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Activity(ActivityInDB):
    pass


class ActivityTree(Activity):
    children: list['ActivityTree'] = []

    model_config = ConfigDict(from_attributes=True)


ActivityTree.model_rebuild()


class ActivityWithOrganizations(Activity):
    organizations: list["Organization"] = []

    model_config = ConfigDict(from_attributes=True)


from app.domains.organization.schemas import Organization


ActivityWithOrganizations.model_rebuild()
