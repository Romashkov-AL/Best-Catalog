from __future__ import annotations

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import verify_api_key
from app.core.exceptions import NotFoundError
from app.domains.activity.service import ActivityService
from app.domains.building.service import BuildingService
from app.domains.organization.service import OrganizationService
from app.domains.organization.schemas import (
    Organization,
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationWithDetails,
)


router = APIRouter(
    prefix="/organizations",
    tags=["organizations"],
    dependencies=[Depends(verify_api_key)],
)


@router.get("/", response_model=list[Organization])
async def get_organizations(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    service = OrganizationService(db)
    return await service.get_all(skip=skip, limit=limit)


@router.post(
    "/",
    response_model=Organization,
    status_code=status.HTTP_201_CREATED,
)
async def create_organization(
    organization_data: OrganizationCreate,
    db: AsyncSession = Depends(get_db),
):
    service = OrganizationService(db)
    building_service = BuildingService(db)
    building = await building_service.get_by_id(organization_data.building_id)

    if not building:
        raise NotFoundError(detail="Здание не найдено")

    if organization_data.activity_ids:
        activity_service = ActivityService(db)

        for activity_id in organization_data.activity_ids:
            activity = await activity_service.get_by_id(activity_id)
            if not activity:
                raise NotFoundError(detail="Вид деятельности не найден")

    organization = await service.create(organization_data)
    return organization


@router.get("/{organization_id}", response_model=OrganizationWithDetails)
async def get_organization(
    organization_id: str = Path(
        ...,
        description="UUID организации",
        json_schema_extra={"example": "11111111-aaaa-1111-aaaa-111111111111"},
    ),
    db: AsyncSession = Depends(get_db),
):
    service = OrganizationService(db)
    organization = await service.get_by_id(organization_id)

    if not organization:
        raise NotFoundError(detail="Организация не найдена")

    return organization


@router.put("/{organization_id}", response_model=Organization)
async def update_organization(
    organization_data: OrganizationUpdate,
    organization_id: str = Path(
        ...,
        description="UUID организации",
        json_schema_extra={"example": "11111111-aaaa-1111-aaaa-111111111111"},
    ),
    db: AsyncSession = Depends(get_db),
):
    service = OrganizationService(db)

    organization = await service.update(organization_id, organization_data)
    if not organization:
        raise NotFoundError(detail="Организация не найдена")

    return organization


@router.delete("/{organization_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_organization(
    organization_id: str = Path(
        ...,
        description="UUID организации",
        json_schema_extra={"example": "11111111-aaaa-1111-aaaa-111111111111"},
    ),
    db: AsyncSession = Depends(get_db),
):
    service = OrganizationService(db)

    success = await service.delete(organization_id)
    if not success:
        raise NotFoundError(detail="Организация не найдена")


@router.get("/activity/{activity_id}", response_model=list[Organization])
async def get_organizations_by_activity(
    activity_id: str = Path(
        ...,
        description="UUID деятельности организации",
        json_schema_extra={"example": "11111111-aaaa-1111-aaaa-111111111111"},
    ),
    include_children: bool = Query(
        True,
        description="Флаг включения дочерних видов деятельности",
    ),
    db: AsyncSession = Depends(get_db),
):
    service = OrganizationService(db)

    if include_children:
        activity_service = ActivityService(db)
        activity_ids = await activity_service.get_all_descendant_ids(
            activity_id,
        )
        activity_ids.add(activity_id)
    else:
        activity_ids = {activity_id}

    organizations = await service.get_by_activities(activity_ids)
    return organizations


@router.get("/building/{building_id}", response_model=list[Organization])
async def get_organizations_by_building(
    building_id: str = Path(
        ...,
        description="UUID строения",
        json_schema_extra={"example": "11111111-aaaa-1111-aaaa-111111111111"},
    ),
    db: AsyncSession = Depends(get_db),
):
    service = OrganizationService(db)
    organizations = await service.get_by_building(building_id)

    if not organizations:
        raise NotFoundError(detail="Организация не найдена в данном здании")

    return organizations


@router.get("/search/by-activity-tree/", response_model=list[Organization])
async def search_by_activity_tree(
    activity_name: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
):
    service = OrganizationService(db)
    organizations = await service.search_by_activity_tree(activity_name)

    return organizations


@router.get("/search/by-name/", response_model=list[Organization])
async def search_organizations_by_name(
    name: str = Query(
        ...,
        min_length=1,
        description="Название или часть названия организации",
    ),
    db: AsyncSession = Depends(get_db),
):
    service = OrganizationService(db)
    organizations = await service.search_by_name(name)

    return organizations


@router.get("/search/nearby/", response_model=list[Organization])
async def search_nearby(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(1.0, gt=0, le=100),
    db: AsyncSession = Depends(get_db),
):
    service = OrganizationService(db)
    organizations = await service.get_in_radius(
        latitude,
        longitude,
        radius_km,
    )

    return organizations


@router.get("/search/in-rectangle/", response_model=list[Organization])
async def search_in_rectangle(
    lat1: float = Query(..., ge=-90, le=90),
    lon1: float = Query(..., ge=-180, le=180),
    lat2: float = Query(..., ge=-90, le=90),
    lon2: float = Query(..., ge=-180, le=180),
    db: AsyncSession = Depends(get_db),
):
    service = OrganizationService(db)
    organizations = await service.get_in_rectangle(lat1, lon1, lat2, lon2)

    return organizations
