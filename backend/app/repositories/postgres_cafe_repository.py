from sqlalchemy import text
from sqlalchemy.orm import Session

from app.repositories.cafe_repository import CafeRepository
from app.schemas.cafe import Cafe, CafeFilters

_SELECT = """
SELECT
    c.cafe_id AS id,
    c.name,
    c.slug,
    COALESCE(c.description, '') AS description,
    c.address,
    c.ward,
    COALESCE(c.district, '') AS district,
    c.city,
    ST_Y(c.location::geometry) AS latitude,
    ST_X(c.location::geometry) AS longitude,
    COALESCE(c.price_min, 0) AS price_min,
    COALESCE(c.price_max, 0) AS price_max,
    c.avg_rating::float AS avg_rating,
    COALESCE(c.cover_image_url, '') AS cover_image_url,
    COALESCE(
        (SELECT array_agg(ci.image_url ORDER BY ci.sort_order, ci.created_at)
         FROM cafe_images ci
         WHERE ci.cafe_id = c.cafe_id),
        CASE WHEN c.cover_image_url IS NULL THEN ARRAY[]::text[]
             ELSE ARRAY[c.cover_image_url]
        END
    ) AS images,
    COALESCE(c.google_maps_url, '') AS google_maps_url,
    c.status,
    COALESCE(
        (SELECT array_agg(v.code ORDER BY v.code)
         FROM cafe_vibe_scores cvs
         JOIN vibe_tags v ON v.vibe_tag_id = cvs.vibe_tag_id
         WHERE cvs.cafe_id = c.cafe_id),
        ARRAY[]::varchar[]
    ) AS vibes,
    COALESCE(
        (SELECT array_agg(a.name ORDER BY a.name)
         FROM cafe_amenities ca
         JOIN amenities a ON a.amenity_id = ca.amenity_id
         WHERE ca.cafe_id = c.cafe_id AND ca.available),
        ARRAY[]::varchar[]
    ) AS amenities,
    COALESCE(
        (SELECT jsonb_object_agg(
            oh.day_of_week::text,
            CASE WHEN oh.is_closed THEN 'Đóng cửa'
                 ELSE to_char(oh.open_time, 'HH24:MI') || ' - ' ||
                      to_char(oh.close_time, 'HH24:MI')
            END
         )
         FROM opening_hours oh
         WHERE oh.cafe_id = c.cafe_id),
        '{}'::jsonb
    ) AS opening_hours,
    COALESCE(
        (SELECT jsonb_object_agg(csl.platform, csl.url)
         FROM cafe_social_links csl
         WHERE csl.cafe_id = c.cafe_id),
        '{}'::jsonb
    ) AS social_links,
    COALESCE(c.last_verified_at, c.updated_at) AS last_verified_at
FROM cafes c
"""

_VIBE_FILTER = """
AND (
    :vibe_count = 0
    OR EXISTS (
        SELECT 1
        FROM cafe_vibe_scores cvs
        JOIN vibe_tags v ON v.vibe_tag_id = cvs.vibe_tag_id
        WHERE cvs.cafe_id = c.cafe_id
          AND v.code = ANY(CAST(:vibes AS varchar[]))
    )
)
"""

_VIBE_MATCHES = """
(
    SELECT count(DISTINCT v.code)
    FROM cafe_vibe_scores cvs
    JOIN vibe_tags v ON v.vibe_tag_id = cvs.vibe_tag_id
    WHERE cvs.cafe_id = c.cafe_id
      AND v.code = ANY(CAST(:vibes AS varchar[]))
)
"""


class PostgresCafeRepository(CafeRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def list(self, filters: CafeFilters) -> tuple[list[Cafe], int]:
        where = (
            """
        WHERE c.status = 'active'
          AND (
              CAST(:q AS text) IS NULL
              OR c.name ILIKE CAST(:q AS text)
              OR c.address ILIKE CAST(:q AS text)
          )
          AND (
              CAST(:min_rating AS numeric) IS NULL
              OR c.avg_rating >= CAST(:min_rating AS numeric)
          )
          AND (
              CAST(:max_price AS integer) IS NULL
              OR c.price_min <= CAST(:max_price AS integer)
          )
          AND (
              CAST(:district AS text) IS NULL
              OR lower(c.district) = lower(CAST(:district AS text))
          )
        """
            + _VIBE_FILTER
        )
        params = {
            "q": f"%{filters.q.strip()}%" if filters.q else None,
            "vibes": filters.vibes,
            "vibe_count": len(set(filters.vibes)),
            "min_rating": filters.min_rating,
            "max_price": filters.max_price,
            "district": filters.district,
            "limit": filters.limit,
            "offset": filters.offset,
        }
        total = (
            self._session.scalar(text(f"SELECT count(*) FROM cafes c {where}"), params)
            or 0
        )
        page_query = (
            f"{_SELECT} {where} ORDER BY {_VIBE_MATCHES} DESC, "
            "c.avg_rating DESC, c.name "
            "LIMIT :limit OFFSET :offset"
        )
        rows = self._session.execute(text(page_query), params).mappings()
        return [Cafe.model_validate(dict(row)) for row in rows], total

    def get_by_slug(self, slug: str) -> Cafe | None:
        row = (
            self._session.execute(
                text(f"{_SELECT} WHERE c.slug = :slug AND c.status = 'active'"),
                {"slug": slug},
            )
            .mappings()
            .one_or_none()
        )
        return Cafe.model_validate(dict(row)) if row else None
