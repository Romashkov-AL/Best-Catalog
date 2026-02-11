from __future__ import annotations

import asyncio
from math import asin, cos, degrees, radians, sin, sqrt


class GeoSpatialService:
    """Сервис для геопространственных расчетов."""

    EARTH_RADIUS_KM = 6371

    @staticmethod
    async def calculate_distance_async(
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float,
    ) -> float:
        return await asyncio.to_thread(
            GeoSpatialService.calculate_distance,
            lat1,
            lon1,
            lat2,
            lon2,
        )

    @staticmethod
    def calculate_distance(
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float,
    ) -> float:
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
        c = 2 * asin(sqrt(a))

        return c * GeoSpatialService.EARTH_RADIUS_KM

    @staticmethod
    def get_bounding_box(
        center_lat: float,
        center_lon: float,
        radius_km: float,
    ) -> tuple[float, float, float, float]:
        lat_delta = degrees(radius_km / GeoSpatialService.EARTH_RADIUS_KM)
        lon_delta = degrees(
            radius_km
            / (GeoSpatialService.EARTH_RADIUS_KM * cos(radians(center_lat)))
        )

        return (
            center_lat - lat_delta,
            center_lon - lon_delta,
            center_lat + lat_delta,
            center_lon + lon_delta,
        )

    @staticmethod
    def is_point_in_rectangle(
        point_lat: float,
        point_lon: float,
        rect_lat1: float,
        rect_lon1: float,
        rect_lat2: float,
        rect_lon2: float,
    ) -> bool:
        min_lat = min(rect_lat1, rect_lat2)
        max_lat = max(rect_lat1, rect_lat2)
        min_lon = min(rect_lon1, rect_lon2)
        max_lon = max(rect_lon1, rect_lon2)

        return (
            min_lat <= point_lat <= max_lat
            and min_lon <= point_lon <= max_lon
        )
