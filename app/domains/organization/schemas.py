from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.domains.organization.models import Organization as OrganizationModel


class PhoneNumberBase(BaseModel):
    number: str = Field(
        ...,
        min_length=1,
        max_length=50,
        json_schema_extra={"example": "+7-912-345-67-89"},
    )


class PhoneNumberCreate(PhoneNumberBase):
    pass


class PhoneNumberUpdate(PhoneNumberBase):
    pass


class PhoneNumberInDB(PhoneNumberBase):
    id: str
    organization_id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class OrganizationBase(BaseModel):
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        json_schema_extra={"example": "ООО Рога и Копыта"},
    )
    description: str | None = Field(default=None, max_length=2000)
    building_id: str = Field(..., min_length=36, max_length=36)


class OrganizationCreate(OrganizationBase):
    phone_numbers: list[PhoneNumberCreate] | None = []
    activity_ids: list[str] | None = []


class OrganizationUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        json_schema_extra={"example": "ООО Рога и Копыта"},
    )
    description: str | None = Field(default=None, max_length=3000)
    building_id: str | None = Field(
        default=None, 
        min_length=36, 
        max_length=36,
    )
    phone_numbers: list[PhoneNumberCreate] | None = None
    activity_ids: list[str] | None = None


class OrganizationInDB(OrganizationBase):
    id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Organization(OrganizationInDB):
    phone_numbers: list[PhoneNumberInDB] = []
    activity_ids: list[str] = []

    @model_validator(mode="before")
    @classmethod
    def extract_activity_ids(cls, data: "OrganizationModel"):
        if hasattr(data, "activities"):
            data.activity_ids = [activity.id for activity in data.activities]
        return data

    model_config = ConfigDict(from_attributes=True)


class OrganizationWithDetails(Organization):
    building: "Building" = None
    activities: list["Activity"] = []

    model_config = ConfigDict(from_attributes=True)


class OrganizationSearchResult(OrganizationInDB):
    building_address: str | None = None
    activity_names: list[str] = []

    model_config = ConfigDict(from_attributes=True)


from app.domains.building.schemas import Building
from app.domains.activity.schemas import Activity


OrganizationWithDetails.model_rebuild()
