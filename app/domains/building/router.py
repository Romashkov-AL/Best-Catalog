from __future__ import annotations

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import verify_api_key
from app.core.exceptions import NotFoundError
from app.domains.building.schemas import (
    Building,
    BuildingCreate,
    BuildingUpdate,
    BuildingWithOrganizations,
)
from app.domains.building.service import BuildingService


router = APIRouter(
    prefix="/buildings",
    tags=["buildings"],
    dependencies=[Depends(verify_api_key)],
)


@router.get("/", response_model=list[Building])
async def get_buildings(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    service = BuildingService(db)
    return await service.get_all(skip=skip, limit=limit)


@router.post("/", response_model=Building, status_code=status.HTTP_201_CREATED)
async def create_building(
    building_data: BuildingCreate,
    db: AsyncSession = Depends(get_db),
):
    service = BuildingService(db)
    return await service.create(building_data)


@router.get("/{building_id}", response_model=BuildingWithOrganizations)
async def get_building(
    building_id: str = Path(
        ...,
        description="UUID здания",
        json_schema_extra={"example": "11111111-aaaa-1111-aaaa-111111111111"},
    ),
    db: AsyncSession = Depends(get_db),
):
    service = BuildingService(db)
    building = await service.get_by_id(building_id, load_organizations=True)

    if not building:
        raise NotFoundError(detail="Здание не найдено")

    return building


@router.put("/{building_id}", response_model=Building)
async def update_building(
    building_data: BuildingUpdate,
    building_id: str = Path(
        ...,
        description="UUID здания",
        json_schema_extra={"example": "11111111-aaaa-1111-aaaa-111111111111"},
    ),
    db: AsyncSession = Depends(get_db)
):
    service = BuildingService(db)
    building = await service.update(building_id, building_data)

    if not building:
        raise NotFoundError(detail="Здание не найдено")

    return building


@router.delete("/{building_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_building(
    building_id: str = Path(
        ...,
        description="UUID здания",
        json_schema_extra={"example": "11111111-aaaa-1111-aaaa-111111111111"},
    ),
    db: AsyncSession = Depends(get_db),
):
    service = BuildingService(db)
    success = await service.delete(building_id)
    
    if not success:
        raise NotFoundError(detail="Здание не найдено")


@router.get("/search/nearby/", response_model=list[Building])
async def search_nearby_buildings(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(1.0, gt=0, le=100),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    service = BuildingService(db)
    return await service.get_in_radius(
        latitude,
        longitude,
        radius_km,
        skip,
        limit,
    )
