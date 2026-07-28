BEGIN;

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user'
        CHECK (role IN ('user', 'admin')),
    avatar_url TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE cafes (
    cafe_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_by UUID REFERENCES users(user_id) ON DELETE SET NULL,
    name VARCHAR(200) NOT NULL,
    slug VARCHAR(220) NOT NULL UNIQUE,
    description TEXT,
    address TEXT NOT NULL,
    ward VARCHAR(100),
    district VARCHAR(100),
    city VARCHAR(100) NOT NULL DEFAULT 'TP. Hồ Chí Minh',
    location GEOGRAPHY(POINT, 4326) NOT NULL,
    price_min INTEGER CHECK (price_min >= 0),
    price_max INTEGER CHECK (price_max >= price_min),
    avg_rating NUMERIC(2,1) NOT NULL DEFAULT 0
        CHECK (avg_rating BETWEEN 0 AND 5),
    cover_image_url TEXT,
    google_maps_url TEXT,
    status VARCHAR(30) NOT NULL DEFAULT 'draft'
        CHECK (status IN ('draft', 'active', 'inactive', 'closed')),
    last_verified_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT cafes_location_bounds CHECK (
        ST_Y(location::geometry) BETWEEN -90 AND 90
        AND ST_X(location::geometry) BETWEEN -180 AND 180
    )
);
COMMENT ON COLUMN cafes.location IS
    'WGS84 point stored as longitude then latitude.';
CREATE INDEX IF NOT EXISTS idx_cafes_location
    ON cafes USING GIST (location);
CREATE INDEX idx_cafes_status ON cafes (status);
CREATE INDEX idx_cafes_district ON cafes (district);

CREATE TABLE cafe_images (
    image_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    cafe_id UUID NOT NULL REFERENCES cafes(cafe_id) ON DELETE CASCADE,
    image_url TEXT NOT NULL,
    source_type VARCHAR(30) NOT NULL DEFAULT 'external'
        CHECK (source_type IN ('external', 'owner', 'community')),
    caption VARCHAR(255),
    is_cover BOOLEAN NOT NULL DEFAULT false,
    sort_order INTEGER NOT NULL DEFAULT 0 CHECK (sort_order >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_cafe_images_cafe ON cafe_images (cafe_id, sort_order);
CREATE UNIQUE INDEX uq_cafe_single_cover ON cafe_images (cafe_id)
    WHERE is_cover;

CREATE TABLE cafe_social_links (
    social_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    cafe_id UUID NOT NULL REFERENCES cafes(cafe_id) ON DELETE CASCADE,
    platform VARCHAR(30) NOT NULL
        CHECK (platform IN ('facebook', 'instagram', 'tiktok', 'website')),
    url TEXT NOT NULL,
    is_official BOOLEAN NOT NULL DEFAULT false,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (cafe_id, platform)
);

CREATE TABLE opening_hours (
    opening_hour_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    cafe_id UUID NOT NULL REFERENCES cafes(cafe_id) ON DELETE CASCADE,
    day_of_week SMALLINT NOT NULL CHECK (day_of_week BETWEEN 0 AND 6),
    open_time TIME,
    close_time TIME,
    is_closed BOOLEAN NOT NULL DEFAULT false,
    CONSTRAINT opening_time_pair CHECK (
        (is_closed AND open_time IS NULL AND close_time IS NULL)
        OR (NOT is_closed AND open_time IS NOT NULL AND close_time IS NOT NULL)
    ),
    UNIQUE (cafe_id, day_of_week)
);

CREATE TABLE amenities (
    amenity_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL UNIQUE,
    icon VARCHAR(100),
    description TEXT
);

CREATE TABLE cafe_amenities (
    cafe_id UUID NOT NULL REFERENCES cafes(cafe_id) ON DELETE CASCADE,
    amenity_id UUID NOT NULL REFERENCES amenities(amenity_id) ON DELETE RESTRICT,
    available BOOLEAN NOT NULL DEFAULT true,
    notes TEXT,
    PRIMARY KEY (cafe_id, amenity_id)
);

CREATE TABLE vibe_tags (
    vibe_tag_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    description TEXT
);

CREATE TABLE cafe_vibe_scores (
    cafe_id UUID NOT NULL REFERENCES cafes(cafe_id) ON DELETE CASCADE,
    vibe_tag_id UUID NOT NULL REFERENCES vibe_tags(vibe_tag_id) ON DELETE RESTRICT,
    score NUMERIC(4,3) NOT NULL CHECK (score BETWEEN 0 AND 1),
    source VARCHAR(30) NOT NULL DEFAULT 'editorial'
        CHECK (source IN ('editorial', 'community', 'model')),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (cafe_id, vibe_tag_id)
);
CREATE INDEX idx_cafe_vibe_lookup
    ON cafe_vibe_scores (vibe_tag_id, score DESC);

CREATE TABLE reviews (
    review_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE RESTRICT,
    cafe_id UUID NOT NULL REFERENCES cafes(cafe_id) ON DELETE CASCADE,
    rating SMALLINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    visit_purpose VARCHAR(50),
    status VARCHAR(30) NOT NULL DEFAULT 'published'
        CHECK (status IN ('pending', 'published', 'hidden')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, cafe_id)
);
CREATE INDEX idx_reviews_cafe_status ON reviews (cafe_id, status);

CREATE TABLE favorites (
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    cafe_id UUID NOT NULL REFERENCES cafes(cafe_id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, cafe_id)
);

CREATE TABLE reports (
    report_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE RESTRICT,
    cafe_id UUID NOT NULL REFERENCES cafes(cafe_id) ON DELETE CASCADE,
    handled_by UUID REFERENCES users(user_id) ON DELETE SET NULL,
    report_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'reviewing', 'resolved', 'rejected')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    handled_at TIMESTAMPTZ,
    CONSTRAINT handled_state_consistent CHECK (
        (status IN ('pending', 'reviewing') AND handled_at IS NULL)
        OR (status IN ('resolved', 'rejected') AND handled_at IS NOT NULL)
    )
);
CREATE INDEX idx_reports_status_created ON reports (status, created_at);

COMMIT;
