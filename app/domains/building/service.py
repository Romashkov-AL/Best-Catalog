from __future__ import annotations

import asyncio

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domains.building.models import Building
from app.domains.building.schemas import BuildingCreate, BuildingUpdate
from app.services.geospatial import GeoSpatialService


class BuildingService:
    """Сервис для работы со зданиями с пространственными запросами."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, building_data: BuildingCreate) -> Building:
        building = Building(**building_data.model_dump())
        self.db.add(building)
        await self.db.commit()
        await self.db.refresh(building)
        return building

    async def get_by_id(
        self,
        building_id: str,
        load_organizations: bool = False,
    ) -> Building | None:
        query = select(Building).where(Building.id == building_id)

        if load_organizations:
            query = query.options(selectinload(Building.organizations))

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def update(
        self,
        building_id: str,
        building_data: BuildingUpdate,
    ) -> Building | None:
        building = await self.get_by_id(building_id)
        if not building:
            return

        update_data = building_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(building, field, value)

        await self.db.commit()
        await self.db.refresh(building)
        return building

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Building]:
        query = (
            select(Building)
            .offset(skip)
            .limit(limit)
            .order_by(Building.address)
        )

        result = await self.db.execute(query)
        return result.scalars().all()

    async def delete(self, building_id: str) -> bool:
        building = await self.get_by_id(building_id)
        if not building:
            return False

        await self.db.delete(building)
        await self.db.commit()
        return True

    async def get_in_radius(
        self, 
        latitude: float, 
        longitude: float, 
        radius_km: float,
        skip: int = 0,
        limit: int = 100
    ) -> list[Building]:
        bbox = await asyncio.to_thread(
            GeoSpatialService.get_bounding_box,
            latitude,
            longitude,
            radius_km,
        )
        query = (
            select(Building)
            .where(and_(
                Building.latitude.between(bbox[0], bbox[2]),
                Building.longitude.between(bbox[1], bbox[3]),
            ))
            .offset(skip)
            .limit(limit)
            .options(selectinload(Building.organizations))
        )

        result = await self.db.execute(query)
        buildings = result.scalars().all()

        filtered_buildings = []
        for building in buildings:
            distance = await asyncio.to_thread(
                GeoSpatialService.calculate_distance,
                latitude,
                longitude,
                building.latitude,
                building.longitude,
            )

            if distance <= radius_km:
                filtered_buildings.append((building, distance))

        filtered_buildings.sort(key=lambda x: x[1])

        return [building for building, _ in filtered_buildings]

    async def get_in_rectangle(
        self,
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float,
        skip: int = 0,
        limit: int = 100
    ) -> list[Building]:
        min_lat = min(lat1, lat2)
        max_lat = max(lat1, lat2)
        min_lon = min(lon1, lon2)
        max_lon = max(lon1, lon2)

        query = (
            select(Building)
            .where(and_(
                Building.latitude.between(min_lat, max_lat),
                Building.longitude.between(min_lon, max_lon),
            ))
            .offset(skip)
            .limit(limit)
            .options(selectinload(Building.organizations))
        )

        result = await self.db.execute(query)

        return result.scalars().all()
