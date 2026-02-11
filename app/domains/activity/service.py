from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import ValidationError
from app.domains.activity.models import Activity
from app.domains.activity.schemas import (
    ActivityCreate,
    ActivityTree,
    ActivityUpdate,
)
from app.domains.organization.models import Organization


class ActivityService:
    """Сервис для работы с деревом деятельностей"""

    MAX_DEPTH = 3

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, activity_data: ActivityCreate) -> Activity:
        if activity_data.parent_id:
            parent_depth = await self.get_depth(activity_data.parent_id)
            if parent_depth >= self.MAX_DEPTH:
                raise ValidationError(
                    f"Превышена максимальная глубина: {self.MAX_DEPTH}!",
                )

        activity = Activity(**activity_data.model_dump())

        self.db.add(activity)
        await self.db.commit()
        await self.db.refresh(activity, ["parent", "children"])
        return activity

    async def get_tree(self) -> list[ActivityTree]:
        query = (
            select(Activity)
            .options(selectinload(Activity.children))
            .order_by(Activity.name)
        )
        result = await self.db.execute(query)
        all_activities = result.scalars().all()

        nodes = {}
        for activity in all_activities:
            node = ActivityTree.model_validate(activity)
            node.children = []
            nodes[node.id] = node

        tree = []
        for node in nodes.values():
            if node.parent_id is None:
                tree.append(node)
            else:
                parent = nodes.get(node.parent_id)
                if parent:
                    parent.children.append(node)

        return tree

    async def get_all_descendant_ids(self, activity_id: str) -> set[str]:
        descendant_ids = set()

        async def collect_children(parent_id: str):
            query = select(Activity.id).where(Activity.parent_id == parent_id)
            result = await self.db.execute(query)
            child_ids = result.scalars().all()

            for child_id in child_ids:
                descendant_ids.add(child_id)
                await collect_children(child_id)

        await collect_children(activity_id)
        return descendant_ids

    async def get_depth(self, activity_id: str) -> int:
        depth = 1
        current_id = activity_id

        while current_id:
            parent_id = await self.db.scalar(
                select(Activity.parent_id).where(Activity.id == current_id),
            )

            if parent_id:
                depth += 1
                current_id = parent_id
            else:
                break

        return depth

    async def get_with_organizations(
        self,
        activity_id: str,
    ) -> Activity | None:
        query = (
            select(Activity)
            .where(Activity.id == activity_id)
            .options(
                selectinload(Activity.organizations)
                    .selectinload(Organization.activities),
                selectinload(Activity.organizations)
                    .selectinload(Organization.phone_numbers),
                selectinload(Activity.organizations)
                    .joinedload(Organization.building),
                selectinload(Activity.children),
            )
        )

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Activity]:
        query = (
            select(Activity)
            .offset(skip)
            .limit(limit)
            .order_by(Activity.name)
        )

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_by_id(self, activity_id: str) -> Activity | None:
        query = select(Activity).where(Activity.id == activity_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def update(
        self,
        activity_id: str,
        activity_data: ActivityUpdate,
    ) -> Activity | None:
        activity = await self.get_by_id(activity_id)
        if not activity:
            return

        update_data = activity_data.model_dump(exclude_unset=True)

        if 'parent_id' in update_data and update_data['parent_id']:
            new_depth = await self.get_depth(update_data['parent_id']) + 1
            if new_depth > self.MAX_DEPTH:
                raise ValidationError(
                    f"Превышена максимальная глубина: {self.MAX_DEPTH}!",
                )

        for field, value in update_data.items():
            setattr(activity, field, value)

        await self.db.commit()
        await self.db.refresh(activity)

        return activity

    async def delete(self, activity_id: str) -> bool:
        activity = await self.get_by_id(activity_id)
        if not activity:
            return False

        await self.db.delete(activity)
        await self.db.commit()
        return True
