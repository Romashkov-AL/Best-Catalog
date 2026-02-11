from __future__ import annotations

from sqlalchemy import delete, func, insert, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.domains.activity.models import Activity
from app.domains.activity.service import ActivityService
from app.domains.building.service import BuildingService
from app.domains.organization.models import (
    ActivityOrganization,
    Organization,
    PhoneNumber,
)
from app.domains.organization.schemas import (
    OrganizationCreate,
    OrganizationUpdate,
)


class OrganizationService:
    """Сервис для работы с организациями"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Organization]:
        query = (
            select(Organization)
            .offset(skip)
            .limit(limit)
            .options(
                selectinload(Organization.phone_numbers),
                selectinload(Organization.activities),
                joinedload(Organization.building),
            )
            .order_by(Organization.name)
        )

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_by_id(self, organization_id: str) -> Organization | None:
        query = (
            select(Organization)
            .where(Organization.id == organization_id)
            .options(
                selectinload(Organization.phone_numbers),
                selectinload(Organization.activities),
                joinedload(Organization.building),
            )
        )
    
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_by_building(self, building_id: str) -> list[Organization]:
        query = (
            select(Organization)
            .where(Organization.building_id == building_id)
            .options(
                selectinload(Organization.phone_numbers),
                selectinload(Organization.activities),
                joinedload(Organization.building),
            )
            .order_by(Organization.name)
        )

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_by_activities(
        self,
        activity_ids: set[str],
    ) -> list[Organization]:
        subquery = (
            select(ActivityOrganization.organization_id)
            .where(ActivityOrganization.activity_id.in_(activity_ids))
            .distinct()
        )

        query = (
            select(Organization)
            .where(Organization.id.in_(subquery))
            .options(
                selectinload(Organization.phone_numbers),
                selectinload(Organization.activities),
                joinedload(Organization.building),
            )
            .order_by(Organization.name)
        )

        result = await self.db.execute(query)
        return result.scalars().all()

    async def search_by_name(self, name: str) -> list[Organization]:
        query = (
            select(Organization)
            .where(Organization.name.ilike(f"%{name}%"))
            .options(
                selectinload(Organization.phone_numbers),
                selectinload(Organization.activities),
                joinedload(Organization.building),
            )
            .order_by(Organization.name)
            .limit(50)
        )

        result = await self.db.execute(query)
        return result.scalars().all()

    async def search_by_activity_tree(
        self,
        activity_name: str,
    ) -> list[Organization | None]:
        query = (
            select(Activity.id)
            .where(Activity.name.ilike(f"%{activity_name}%"))
        )
        result = await self.db.execute(query)
        activity_ids = result.scalars().all()

        if not activity_ids:
            return []

        activity_service = ActivityService(self.db)

        all_activity_ids = set()
        for activity_id in activity_ids:
            descendants = await activity_service.get_all_descendant_ids(
                activity_id,
            )
            all_activity_ids.update(descendants)
            all_activity_ids.add(activity_id)

        return await self.get_by_activities(all_activity_ids)

    async def get_in_radius(
        self, 
        latitude: float, 
        longitude: float, 
        radius_km: float
    ) -> list[Organization | None]:
        building_service = BuildingService(self.db)
        buildings = await building_service.get_in_radius(
            latitude,
            longitude,
            radius_km,
        )

        if not buildings:
            return []

        building_ids = [building.id for building in buildings]

        query = (
            select(Organization)
            .where(Organization.building_id.in_(building_ids))
            .options(
                selectinload(Organization.phone_numbers),
                selectinload(Organization.activities),
                joinedload(Organization.building),
            )
            .order_by(Organization.name)
        )

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_in_rectangle(
        self,
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float,
    ) -> list[Organization | None]:
        building_service = BuildingService(self.db)
        buildings = await building_service.get_in_rectangle(
            lat1,
            lon1,
            lat2,
            lon2,
        )

        if not buildings:
            return []

        building_ids = [building.id for building in buildings]

        query = (
            select(Organization)
            .where(Organization.building_id.in_(building_ids))
            .options(
                selectinload(Organization.phone_numbers),
                selectinload(Organization.activities),
                joinedload(Organization.building),
            )
            .order_by(Organization.name)
        )

        result = await self.db.execute(query)
        return result.scalars().all()

    async def create(
        self,
        organization_data: OrganizationCreate,
    ) -> Organization:
        org_dict = organization_data.model_dump(
            exclude={"phone_numbers", "activity_ids"},
        )
        organization = Organization(**org_dict)

        self.db.add(organization)
        await self.db.flush()

        if organization_data.phone_numbers:
            for phone_data in organization_data.phone_numbers:
                phone = PhoneNumber(
                    number=phone_data.number,
                    organization_id=organization.id,
                )
                self.db.add(phone)

        if organization_data.activity_ids:
            new_links = [ActivityOrganization(
                organization_id=organization.id,
                activity_id=act_id,
                is_primary=False,
            ) for act_id in organization_data.activity_ids]
            self.db.add_all(new_links)

        await self.db.commit()
        await self.db.refresh(organization)

        organization = await self.get_by_id(organization.id)
        return organization

    async def update(
        self, 
        organization_id: str, 
        organization_data: OrganizationUpdate
    ) -> Organization | None:
        organization = await self.get_by_id(organization_id)
        if not organization:
            return

        update_data = organization_data.model_dump(
            exclude_unset=True, 
            exclude={"phone_numbers", "activity_ids"},
        )

        for field, value in update_data.items():
            setattr(organization, field, value)

        if organization_data.phone_numbers is not None:
            await self.db.execute(
                delete(PhoneNumber)
                .where(PhoneNumber.organization_id == organization_id)
            )

            for phone_data in organization_data.phone_numbers:
                phone = PhoneNumber(
                    number=phone_data.number,
                    organization_id=organization.id,
                )
                self.db.add(phone)

        if organization_data.activity_ids is not None:
            await self.db.execute(
                delete(ActivityOrganization)
                .where(ActivityOrganization.organization_id == organization_id)
            )

            stmt = insert(ActivityOrganization).values([
                {"organization_id": organization_id, "activity_id": act_id}
                for act_id in organization_data.activity_ids
            ])
            await self.db.execute(stmt)

        await self.db.commit()
        await self.db.refresh(organization)

        return await self.get_by_id(organization_id)

    async def delete(self, organization_id: str) -> bool:
        organization = await self.get_by_id(organization_id)
        if not organization:
            return False

        await self.db.delete(organization)
        await self.db.commit()
        return True

    async def get_statistics(self) -> dict:
        total = await self.db.scalar(select(func.count(Organization.id)))

        buildings_query = (
            select(Organization.building_id, func.count(Organization.id))
            .group_by(Organization.building_id)
        )
        buildings_result = await self.db.execute(buildings_query)
        by_building = dict(buildings_result.all())

        activities_query = (
            select(
                ActivityOrganization.activity_id, 
                func.count(ActivityOrganization.organization_id)
            )
            .group_by(ActivityOrganization.activity_id)
        )
        activities_result = await self.db.execute(activities_query)
        by_activity = dict(activities_result.all())

        return {
            "total_organizations": total,
            "organizations_by_building": by_building,
            "organizations_by_activity": by_activity,
        }
