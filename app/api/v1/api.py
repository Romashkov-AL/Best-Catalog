from fastapi import APIRouter

from app.domains.activity.router import router as activities_router
from app.domains.building.router import router as buildings_router
from app.domains.organization.router import router as organizations_router


api_router = APIRouter()

api_router.include_router(buildings_router)
api_router.include_router(activities_router)
api_router.include_router(organizations_router)
