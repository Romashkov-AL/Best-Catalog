from __future__ import annotations

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import verify_api_key
from app.core.exceptions import NotFoundError
from app.domains.activity.schemas import (
    Activity,
    ActivityCreate,
    ActivityTree,
    ActivityUpdate,
    ActivityWithOrganizations,
)
from app.domains.activity.service import ActivityService


router = APIRouter(
    prefix="/activities",
    tags=["activities"],
    dependencies=[Depends(verify_api_key)],
)


@router.get("/", response_model=list[Activity])
async def get_activities(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    service = ActivityService(db)
    return await service.get_all(skip=skip, limit=limit)


@router.post("/", response_model=Activity, status_code=status.HTTP_201_CREATED)
async def create_activity(
    activity_data: ActivityCreate,
    db: AsyncSession = Depends(get_db),
):
    service = ActivityService(db)
    return await service.create(activity_data)


@router.get("/tree", response_model=list[ActivityTree])
async def get_activity_tree(
    db: AsyncSession = Depends(get_db),
):
    service = ActivityService(db)
    return await service.get_tree()


@router.get("/{activity_id}", response_model=ActivityWithOrganizations)
async def get_activity(
    activity_id: str = Path(
        ...,
        description="UUID вида деятельности",
        json_schema_extra={"example": "11111111-aaaa-1111-aaaa-111111111111"},
    ),
    db: AsyncSession = Depends(get_db),
):
    service = ActivityService(db)
    activity = await service.get_with_organizations(activity_id)

    if not activity:
        raise NotFoundError(detail="Вид деятельности не найден")

    return activity


@router.put("/{activity_id}", response_model=Activity)
async def update_activity(
    activity_data: ActivityUpdate,
    activity_id: str = Path(
        ...,
        description="UUID вида деятельности",
        json_schema_extra={"example": "11111111-aaaa-1111-aaaa-111111111111"},
    ),
    db: AsyncSession = Depends(get_db)
):
    service = ActivityService(db)
    activity = await service.update(activity_id, activity_data)

    if not activity:
        raise NotFoundError(detail="Вид деятельности не найден")

    return activity


@router.delete("/{activity_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_activity(
    activity_id: str = Path(
        ...,
        description="UUID вида деятельности",
        json_schema_extra={"example": "11111111-aaaa-1111-aaaa-111111111111"},
    ),
    db: AsyncSession = Depends(get_db)
):
    service = ActivityService(db)
    success = await service.delete(activity_id)

    if not success:
        raise NotFoundError(detail="Вид деятельности не найден")
