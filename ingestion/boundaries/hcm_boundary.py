from __future__ import annotations

import json
from dataclasses import dataclass

import httpx
from shapely.geometry import Point, shape
from shapely.geometry.base import BaseGeometry

from ingestion.config import (
    BOUNDARY_FILE,
    HCM_BBOX,
    NOMINATIM_URL,
    USER_AGENT,
)


@dataclass
class Boundary:
    method: str
    geometry: BaseGeometry | None = None
    warning: str = ""

    def contains(self, longitude: float, latitude: float) -> bool:
        if self.geometry is not None:
            return bool(self.geometry.covers(Point(longitude, latitude)))
        xmin, ymin, xmax, ymax = HCM_BBOX
        return xmin <= longitude <= xmax and ymin <= latitude <= ymax

    @classmethod
    def load(cls, refresh: bool = False) -> Boundary:
        try:
            if BOUNDARY_FILE.exists() and not refresh:
                feature = json.loads(BOUNDARY_FILE.read_text(encoding="utf-8"))
            else:
                response = httpx.get(
                    NOMINATIM_URL,
                    params={
                        "q": "Thành phố Hồ Chí Minh, Việt Nam",
                        "format": "geojson",
                        "polygon_geojson": 1,
                        "limit": 1,
                    },
                    headers={"User-Agent": USER_AGENT},
                    timeout=60,
                    follow_redirects=True,
                )
                response.raise_for_status()
                features = response.json().get("features", [])
                if not features:
                    raise RuntimeError("No HCM administrative feature returned")
                feature = features[0]
                BOUNDARY_FILE.parent.mkdir(parents=True, exist_ok=True)
                BOUNDARY_FILE.write_text(
                    json.dumps(feature, ensure_ascii=False), encoding="utf-8"
                )
            geometry = shape(feature["geometry"])
            if geometry.is_empty or not geometry.is_valid:
                raise ValueError("Cached HCM boundary is empty or invalid")
            return cls(method="osm_admin_polygon", geometry=geometry)
        except (
            httpx.HTTPError,
            KeyError,
            TypeError,
            ValueError,
            RuntimeError,
        ) as error:
            return cls(
                method="bbox_fallback",
                warning=f"Không tải được polygon hành chính: {error}",
            )
