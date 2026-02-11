from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BuildingBase(BaseModel):
    address: str = Field(
        ...,
        min_length=1,
        max_length=500,
        json_schema_extra={"example": "г. Москва, ул. Ленина 1, офис 1"},
    )
    latitude: float = Field(
        ...,
        ge=-90,
        le=90,
        json_schema_extra={"example": 55.7558},
    )
    longitude: float = Field(
        ...,
        ge=-180,
        le=180,
        json_schema_extra={"example": 37.6173},
    )

    @field_validator("latitude", "longitude")
    @classmethod
    def validate_coordinates(cls, value: float):
        return round(value, 6)


class BuildingCreate(BuildingBase):
    pass

class BuildingUpdate(BaseModel):
    address: str | None = Field(default=None, min_length=1, max_length=500)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)


class BuildingInDB(BuildingBase):
    id: str
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class Building(BuildingInDB):
    pass


class BuildingWithOrganizations(Building):
    organizations: list["Organization"] = []

    model_config = ConfigDict(from_attributes=True)


from app.domains.organization.schemas import Organization


BuildingWithOrganizations.model_rebuild()
