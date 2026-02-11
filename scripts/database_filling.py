import asyncio
import sys
from pathlib import Path


project_root = str(Path(__file__).parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)


from sqlalchemy import select

from app.core.database import db_manager
from app.domains.activity.schemas import ActivityCreate
from app.domains.activity.service import ActivityService
from app.domains.building.models import Building
from app.domains.building.schemas import BuildingCreate
from app.domains.building.service import BuildingService
from app.domains.organization.schemas import OrganizationCreate, PhoneNumberCreate
from app.domains.organization.service import OrganizationService


async def database_filling():
    """Наполнение базы данных тестовыми данными."""
    async for session in db_manager.get_session():
        existing = await session.execute(select(Building).limit(1))
        if existing.scalar():
            print("\nБаза уже содержит тестовые данные.\n")
            return

        building_service = BuildingService(session)
        buildings_data = [
            BuildingCreate(
                address="г. Москва, ул. Ленина 1, офис 3",
                latitude=55.7558,
                longitude=37.6173,
            ),
            BuildingCreate(
                address="г. Москва, ул. Тверская 10",
                latitude=55.7617,
                longitude=37.6085,
            ),
            BuildingCreate(
                address="г. Санкт-Петербург, Невский проспект 28",
                latitude=59.9343,
                longitude=30.3351,
            ),
        ]

        buildings = []
        for data in buildings_data:
            building = await building_service.create(data)
            buildings.append(building)
            print(f"- Создано здание: {building.address}")

        activity_service = ActivityService(session)
        root_activities = [
            ActivityCreate(name="Еда"),
            ActivityCreate(name="Автомобили"),
            ActivityCreate(name="IT-услуги"),
        ]

        root_activity_objects = []
        for data in root_activities:
            activity = await activity_service.create(data)
            root_activity_objects.append(activity)
            print(f"- Создана деятельность: {activity.name}")

        child_activities = [
            ActivityCreate(
                name="Мясная продукция",
                parent_id=root_activity_objects[0].id,
            ),
            ActivityCreate(
                name="Молочная продукция",
                parent_id=root_activity_objects[0].id,
            ),
            ActivityCreate(
                name="Грузовые автомобили",
                parent_id=root_activity_objects[1].id,
            ),
            ActivityCreate(
                name="Легковые автомобили",
                parent_id=root_activity_objects[1].id,
            ),
            ActivityCreate(
                name="Запчасти",
                parent_id=root_activity_objects[1].id,
            ),
            ActivityCreate(
                name="Веб-разработка",
                parent_id=root_activity_objects[2].id,
            ),
        ]

        child_activity_objects = []
        for data in child_activities:
            activity = await activity_service.create(data)
            child_activity_objects.append(activity)
            print(
                f"- Создана подкатегория: {activity.name} "
                f"(родитель: {activity.parent.name})."
            )

        org_service = OrganizationService(session)
        organizations_data = [
            OrganizationCreate(
                name='ООО "Рога и Копыта"',
                description='Производство мясной и молочной продукции',
                building_id=buildings[0].id,
                phone_numbers=[
                    PhoneNumberCreate(number="+7-495-111-22-33"),
                    PhoneNumberCreate(number="+7-495-222-33-44"),
                ],
                activity_ids=[
                    child_activity_objects[0].id,
                    child_activity_objects[1].id,
                ],
            ),
            OrganizationCreate(
                name='Автоцентр "Волга"',
                description='Продажа легковых автомобилей и запчастей',
                building_id=buildings[1].id,
                phone_numbers=[
                    PhoneNumberCreate(number="+7-495-333-44-55"),
                ],
                activity_ids=[
                    child_activity_objects[3].id,
                    child_activity_objects[4].id,
                ],
            ),
            OrganizationCreate(
                name='IT Solutions Inc.',
                description='Разработка веб-приложений',
                building_id=buildings[2].id,
                phone_numbers=[
                    PhoneNumberCreate(number="+7-812-555-66-77"),
                ],
                activity_ids=[child_activity_objects[5].id],
            ),
        ]

        for data in organizations_data:
            org = await org_service.create(data)
            print(f"- Создана организация: {org.name}")

        await session.commit()
        print("\nБаза данных успешно наполнена тестовыми данными!\n")


if __name__ == "__main__":
    asyncio.run(database_filling())
