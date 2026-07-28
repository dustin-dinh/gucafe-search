BEGIN;

-- UUIDs in this file are deterministic staging/sample identifiers. They are
-- not production identities and make relationships safe to seed repeatedly.

INSERT INTO vibe_tags (vibe_tag_id, code, name) VALUES
('10000000-0000-4000-8000-000000000001', 'study', 'Học bài'),
('10000000-0000-4000-8000-000000000002', 'drink_quality', 'Nước ngon'),
('10000000-0000-4000-8000-000000000003', 'photography', 'Chụp hình'),
('10000000-0000-4000-8000-000000000004', 'affordable', 'Giá rẻ')
ON CONFLICT (code) DO NOTHING;

INSERT INTO amenities (amenity_id, name) VALUES
('20000000-0000-4000-8000-000000000001', 'Wi-Fi'),
('20000000-0000-4000-8000-000000000002', 'Ổ cắm'),
('20000000-0000-4000-8000-000000000003', 'Máy lạnh'),
('20000000-0000-4000-8000-000000000004', 'Chỗ đậu xe'),
('20000000-0000-4000-8000-000000000005', 'Sân vườn'),
('20000000-0000-4000-8000-000000000006', 'Phòng yên tĩnh'),
('20000000-0000-4000-8000-000000000007', 'Rooftop'),
('20000000-0000-4000-8000-000000000008', 'Mở cửa muộn'),
('20000000-0000-4000-8000-000000000009', 'Quầy bar'),
('20000000-0000-4000-8000-000000000010', 'Bàn nhóm'),
('20000000-0000-4000-8000-000000000011', 'Kệ sách'),
('20000000-0000-4000-8000-000000000012', 'Mở cửa 24 giờ')
ON CONFLICT (name) DO NOTHING;

-- Coordinates and descriptions are simulated V0.1 seed data.
INSERT INTO cafes (
    cafe_id, name, slug, description, address, ward, district, city,
    location, price_min, price_max, avg_rating, cover_image_url,
    google_maps_url, status, last_verified_at
) VALUES
('8cc86ceb-9bd7-4fe2-8ed2-e4b7449bb201','Góc Nhỏ UIT','goc-nho-uit','Quán yên tĩnh gần UIT.','12 Hàn Thuyên','Linh Trung','Thủ Đức','TP. Hồ Chí Minh',ST_SetSRID(ST_MakePoint(106.80218,10.87036),4326)::geography,25000,49000,4.7,'https://placehold.co/900x600/4a2c20/f7efe5?text=Goc+Nho+UIT','https://www.google.com/maps/search/?api=1&query=10.87036,106.80218','active','2026-07-15T09:00:00+07:00'),
('9f38de4e-98df-4ca5-9054-d5d0556ac202','Mộc Miên Coffee','moc-mien-coffee','Không gian nhiều cây xanh.','28 đường số 4','Linh Chiểu','Thủ Đức','TP. Hồ Chí Minh',ST_SetSRID(ST_MakePoint(106.75542,10.85291),4326)::geography,35000,69000,4.6,'https://placehold.co/900x600/355b3e/f4ead7?text=Moc+Mien','https://www.google.com/maps/search/?api=1&query=10.85291,106.75542','active','2026-07-14T10:30:00+07:00'),
('c4d89d35-cf2b-44f5-a49f-cd8cc593c203','Trạm Học Bài','tram-hoc-bai','Study cafe có khu im lặng.','45 Võ Văn Ngân','Linh Chiểu','Thủ Đức','TP. Hồ Chí Minh',ST_SetSRID(ST_MakePoint(106.76531,10.85083),4326)::geography,30000,55000,4.8,'https://placehold.co/900x600/213547/edf2f4?text=Tram+Hoc+Bai','https://www.google.com/maps/search/?api=1&query=10.85083,106.76531','active','2026-07-18T08:15:00+07:00'),
('992fcbab-6329-4712-801f-907e08f04204','Nắng Rooftop','nang-rooftop','Sân thượng ngắm hoàng hôn.','81 Hoàng Diệu 2','Linh Trung','Thủ Đức','TP. Hồ Chí Minh',ST_SetSRID(ST_MakePoint(106.77371,10.86419),4326)::geography,39000,79000,4.5,'https://placehold.co/900x600/d78545/fff4e6?text=Nang+Rooftop','https://www.google.com/maps/search/?api=1&query=10.86419,106.77371','active','2026-07-16T17:00:00+07:00'),
('b10e97c3-c657-4b06-99e6-5cd8f6794205','Cà Phê Ký Túc','ca-phe-ky-tuc','Quán bình dân gần ký túc xá.','Khu phố 6','Linh Trung','Thủ Đức','TP. Hồ Chí Minh',ST_SetSRID(ST_MakePoint(106.80105,10.87642),4326)::geography,18000,39000,4.3,'https://placehold.co/900x600/704214/fff7df?text=Ca+Phe+Ky+Tuc','https://www.google.com/maps/search/?api=1&query=10.87642,106.80105','active','2026-07-11T20:00:00+07:00'),
('cc6abc42-fb62-423d-8cab-f3f39172d206','Lặng Specialty','lang-specialty','Specialty coffee rang Việt Nam.','16 Đặng Văn Bi','Bình Thọ','Thủ Đức','TP. Hồ Chí Minh',ST_SetSRID(ST_MakePoint(106.76041,10.84691),4326)::geography,45000,95000,4.9,'https://placehold.co/900x600/2b2118/f3e9dc?text=Lang+Specialty','https://www.google.com/maps/search/?api=1&query=10.84691,106.76041','active','2026-07-20T14:00:00+07:00'),
('747241eb-fc5b-4784-91f8-83dfe585c207','Nhà Kính Cafe','nha-kinh-cafe','Thiết kế nhà kính sáng thoáng.','112 đường số 2','Trường Thọ','Thủ Đức','TP. Hồ Chí Minh',ST_SetSRID(ST_MakePoint(106.76092,10.83117),4326)::geography,40000,85000,4.4,'https://placehold.co/900x600/718355/fbf8ee?text=Nha+Kinh','https://www.google.com/maps/search/?api=1&query=10.83117,106.76092','active','2026-07-12T11:00:00+07:00'),
('1f90c5b7-7eae-4ace-8059-ad0ff7165208','Bệt 24','bet-24','Điểm hẹn giá sinh viên.','24 Lê Văn Chí','Linh Trung','Thủ Đức','TP. Hồ Chí Minh',ST_SetSRID(ST_MakePoint(106.78358,10.86173),4326)::geography,20000,42000,4.2,'https://placehold.co/900x600/8c5b3d/fff2df?text=Bet+24','https://www.google.com/maps/search/?api=1&query=10.86173,106.78358','active','2026-07-10T09:30:00+07:00'),
('97f45276-e310-4631-814a-95bd3277e209','Hiên Mưa','hien-mua','Hiên rộng và nhạc nhẹ.','38 Tô Vĩnh Diện','Linh Chiểu','Thủ Đức','TP. Hồ Chí Minh',ST_SetSRID(ST_MakePoint(106.76368,10.85608),4326)::geography,32000,65000,4.6,'https://placehold.co/900x600/42566a/f1f4f6?text=Hien+Mua','https://www.google.com/maps/search/?api=1&query=10.85608,106.76368','active','2026-07-19T15:30:00+07:00'),
('1952bfbc-760c-49cd-ab2b-aa957ead2210','Rang Lab','rang-lab','Quầy rang mở.','9 đường số 6','Hiệp Bình Chánh','Thủ Đức','TP. Hồ Chí Minh',ST_SetSRID(ST_MakePoint(106.72549,10.83862),4326)::geography,45000,89000,4.8,'https://placehold.co/900x600/633c25/f9eee4?text=Rang+Lab','https://www.google.com/maps/search/?api=1&query=10.83862,106.72549','active','2026-07-21T10:00:00+07:00'),
('c07534f5-120e-432b-bffe-3fbb896d2211','Vườn Đất Nâu','vuon-dat-nau','Sân vườn mộc mạc.','67 Kha Vạn Cân','Linh Tây','Thủ Đức','TP. Hồ Chí Minh',ST_SetSRID(ST_MakePoint(106.75105,10.85916),4326)::geography,30000,62000,4.4,'https://placehold.co/900x600/6f694d/f9f1dc?text=Vuon+Dat+Nau','https://www.google.com/maps/search/?api=1&query=10.85916,106.75105','active','2026-07-13T16:00:00+07:00'),
('5f519450-45ca-4f05-a7b0-c8b4ac3fe212','Đêm Thức Coffee','dem-thuc-coffee','Quán mở 24 giờ.','130 Phạm Văn Đồng','Hiệp Bình Chánh','Thủ Đức','TP. Hồ Chí Minh',ST_SetSRID(ST_MakePoint(106.72185,10.82794),4326)::geography,29000,59000,4.5,'https://placehold.co/900x600/24212e/eee9f4?text=Dem+Thuc','https://www.google.com/maps/search/?api=1&query=10.82794,106.72185','active','2026-07-22T01:00:00+07:00')
ON CONFLICT (slug) DO UPDATE SET
    name = EXCLUDED.name,
    description = EXCLUDED.description,
    address = EXCLUDED.address,
    ward = EXCLUDED.ward,
    district = EXCLUDED.district,
    city = EXCLUDED.city,
    location = EXCLUDED.location,
    price_min = EXCLUDED.price_min,
    price_max = EXCLUDED.price_max,
    avg_rating = EXCLUDED.avg_rating,
    cover_image_url = EXCLUDED.cover_image_url,
    google_maps_url = EXCLUDED.google_maps_url,
    status = EXCLUDED.status,
    last_verified_at = EXCLUDED.last_verified_at,
    updated_at = now();

INSERT INTO cafe_images (
    image_id, cafe_id, image_url, source_type, caption, is_cover, sort_order
)
SELECT
    md5('image:' || c.slug)::uuid,
    c.cafe_id,
    c.cover_image_url,
    'external',
    'Ảnh placeholder cho dữ liệu staging',
    true,
    0
FROM cafes c
WHERE c.slug IN (
    'goc-nho-uit','moc-mien-coffee','tram-hoc-bai','nang-rooftop',
    'ca-phe-ky-tuc','lang-specialty','nha-kinh-cafe','bet-24',
    'hien-mua','rang-lab','vuon-dat-nau','dem-thuc-coffee'
)
ON CONFLICT DO NOTHING;

INSERT INTO opening_hours (
    opening_hour_id, cafe_id, day_of_week, open_time, close_time, is_closed
)
SELECT
    md5('hours:' || c.slug || ':' || hours.day_of_week)::uuid,
    c.cafe_id,
    hours.day_of_week,
    hours.open_time,
    hours.close_time,
    false
FROM cafes c
JOIN (
    VALUES
    ('goc-nho-uit',0,TIME '06:30',TIME '22:30'), ('goc-nho-uit',1,TIME '06:30',TIME '22:30'), ('goc-nho-uit',2,TIME '06:30',TIME '22:30'), ('goc-nho-uit',3,TIME '06:30',TIME '22:30'), ('goc-nho-uit',4,TIME '06:30',TIME '22:30'), ('goc-nho-uit',5,TIME '07:00',TIME '23:00'), ('goc-nho-uit',6,TIME '07:00',TIME '23:00'),
    ('moc-mien-coffee',0,TIME '07:00',TIME '22:30'), ('moc-mien-coffee',1,TIME '07:00',TIME '22:30'), ('moc-mien-coffee',2,TIME '07:00',TIME '22:30'), ('moc-mien-coffee',3,TIME '07:00',TIME '22:30'), ('moc-mien-coffee',4,TIME '07:00',TIME '22:30'), ('moc-mien-coffee',5,TIME '07:00',TIME '22:30'), ('moc-mien-coffee',6,TIME '07:00',TIME '22:30'),
    ('tram-hoc-bai',0,TIME '06:00',TIME '23:30'), ('tram-hoc-bai',1,TIME '06:00',TIME '23:30'), ('tram-hoc-bai',2,TIME '06:00',TIME '23:30'), ('tram-hoc-bai',3,TIME '06:00',TIME '23:30'), ('tram-hoc-bai',4,TIME '06:00',TIME '23:30'), ('tram-hoc-bai',5,TIME '06:00',TIME '23:30'), ('tram-hoc-bai',6,TIME '06:00',TIME '23:30'),
    ('nang-rooftop',0,TIME '08:00',TIME '23:30'), ('nang-rooftop',1,TIME '08:00',TIME '23:30'), ('nang-rooftop',2,TIME '08:00',TIME '23:30'), ('nang-rooftop',3,TIME '08:00',TIME '23:30'), ('nang-rooftop',4,TIME '08:00',TIME '23:30'), ('nang-rooftop',5,TIME '08:00',TIME '23:30'), ('nang-rooftop',6,TIME '08:00',TIME '23:30'),
    ('ca-phe-ky-tuc',0,TIME '06:00',TIME '00:00'), ('ca-phe-ky-tuc',1,TIME '06:00',TIME '00:00'), ('ca-phe-ky-tuc',2,TIME '06:00',TIME '00:00'), ('ca-phe-ky-tuc',3,TIME '06:00',TIME '00:00'), ('ca-phe-ky-tuc',4,TIME '06:00',TIME '00:00'), ('ca-phe-ky-tuc',5,TIME '06:00',TIME '00:00'), ('ca-phe-ky-tuc',6,TIME '06:00',TIME '00:00'),
    ('lang-specialty',0,TIME '07:00',TIME '21:30'), ('lang-specialty',1,TIME '07:00',TIME '21:30'), ('lang-specialty',2,TIME '07:00',TIME '21:30'), ('lang-specialty',3,TIME '07:00',TIME '21:30'), ('lang-specialty',4,TIME '07:00',TIME '21:30'), ('lang-specialty',5,TIME '08:00',TIME '22:00'), ('lang-specialty',6,TIME '08:00',TIME '22:00'),
    ('nha-kinh-cafe',0,TIME '07:30',TIME '22:30'), ('nha-kinh-cafe',1,TIME '07:30',TIME '22:30'), ('nha-kinh-cafe',2,TIME '07:30',TIME '22:30'), ('nha-kinh-cafe',3,TIME '07:30',TIME '22:30'), ('nha-kinh-cafe',4,TIME '07:30',TIME '22:30'), ('nha-kinh-cafe',5,TIME '07:30',TIME '22:30'), ('nha-kinh-cafe',6,TIME '07:30',TIME '22:30'),
    ('bet-24',0,TIME '06:30',TIME '23:00'), ('bet-24',1,TIME '06:30',TIME '23:00'), ('bet-24',2,TIME '06:30',TIME '23:00'), ('bet-24',3,TIME '06:30',TIME '23:00'), ('bet-24',4,TIME '06:30',TIME '23:00'), ('bet-24',5,TIME '06:30',TIME '23:00'), ('bet-24',6,TIME '06:30',TIME '23:00'),
    ('hien-mua',0,TIME '07:00',TIME '22:00'), ('hien-mua',1,TIME '07:00',TIME '22:00'), ('hien-mua',2,TIME '07:00',TIME '22:00'), ('hien-mua',3,TIME '07:00',TIME '22:00'), ('hien-mua',4,TIME '07:00',TIME '22:00'), ('hien-mua',5,TIME '07:00',TIME '22:00'), ('hien-mua',6,TIME '07:00',TIME '22:00'),
    ('rang-lab',0,TIME '07:00',TIME '21:30'), ('rang-lab',1,TIME '07:00',TIME '21:30'), ('rang-lab',2,TIME '07:00',TIME '21:30'), ('rang-lab',3,TIME '07:00',TIME '21:30'), ('rang-lab',4,TIME '07:00',TIME '21:30'), ('rang-lab',5,TIME '07:00',TIME '21:30'), ('rang-lab',6,TIME '07:00',TIME '21:30'),
    ('vuon-dat-nau',0,TIME '06:30',TIME '22:30'), ('vuon-dat-nau',1,TIME '06:30',TIME '22:30'), ('vuon-dat-nau',2,TIME '06:30',TIME '22:30'), ('vuon-dat-nau',3,TIME '06:30',TIME '22:30'), ('vuon-dat-nau',4,TIME '06:30',TIME '22:30'), ('vuon-dat-nau',5,TIME '06:30',TIME '22:30'), ('vuon-dat-nau',6,TIME '06:30',TIME '22:30'),
    ('dem-thuc-coffee',0,TIME '00:00',TIME '23:59'), ('dem-thuc-coffee',1,TIME '00:00',TIME '23:59'), ('dem-thuc-coffee',2,TIME '00:00',TIME '23:59'), ('dem-thuc-coffee',3,TIME '00:00',TIME '23:59'), ('dem-thuc-coffee',4,TIME '00:00',TIME '23:59'), ('dem-thuc-coffee',5,TIME '00:00',TIME '23:59'), ('dem-thuc-coffee',6,TIME '00:00',TIME '23:59')
) AS hours(slug, day_of_week, open_time, close_time)
    ON hours.slug = c.slug
ON CONFLICT (cafe_id, day_of_week) DO UPDATE SET
    open_time = EXCLUDED.open_time,
    close_time = EXCLUDED.close_time,
    is_closed = EXCLUDED.is_closed;

DELETE FROM cafe_vibe_scores
WHERE cafe_id IN (
    SELECT cafe_id FROM cafes WHERE slug IN (
        'goc-nho-uit','moc-mien-coffee','tram-hoc-bai','nang-rooftop',
        'ca-phe-ky-tuc','lang-specialty','nha-kinh-cafe','bet-24',
        'hien-mua','rang-lab','vuon-dat-nau','dem-thuc-coffee'
    )
);

INSERT INTO cafe_vibe_scores (cafe_id, vibe_tag_id, score)
SELECT c.cafe_id, v.vibe_tag_id,
    CASE v.code
        WHEN 'study' THEN 0.900
        WHEN 'affordable' THEN 0.820
        WHEN 'drink_quality' THEN 0.780
        ELSE 0.700
    END
FROM cafes c
CROSS JOIN vibe_tags v
WHERE c.slug IN (
    'goc-nho-uit','moc-mien-coffee','tram-hoc-bai','nang-rooftop',
    'ca-phe-ky-tuc','lang-specialty','nha-kinh-cafe','bet-24',
    'hien-mua','rang-lab','vuon-dat-nau','dem-thuc-coffee'
)
AND (
    (v.code = 'study' AND c.slug IN ('goc-nho-uit','tram-hoc-bai','ca-phe-ky-tuc','lang-specialty','hien-mua','dem-thuc-coffee'))
    OR (v.code = 'drink_quality' AND c.slug IN ('moc-mien-coffee','tram-hoc-bai','nang-rooftop','lang-specialty','nha-kinh-cafe','rang-lab','dem-thuc-coffee'))
    OR (v.code = 'photography' AND c.slug IN ('moc-mien-coffee','nang-rooftop','nha-kinh-cafe','hien-mua','vuon-dat-nau'))
    OR (v.code = 'affordable' AND c.slug IN ('goc-nho-uit','tram-hoc-bai','ca-phe-ky-tuc','bet-24','vuon-dat-nau','dem-thuc-coffee'))
)
ON CONFLICT (cafe_id, vibe_tag_id) DO UPDATE SET score = EXCLUDED.score;

DELETE FROM cafe_amenities
WHERE cafe_id IN (
    SELECT cafe_id FROM cafes WHERE slug IN (
        'goc-nho-uit','moc-mien-coffee','tram-hoc-bai','nang-rooftop',
        'ca-phe-ky-tuc','lang-specialty','nha-kinh-cafe','bet-24',
        'hien-mua','rang-lab','vuon-dat-nau','dem-thuc-coffee'
    )
);

INSERT INTO cafe_amenities (cafe_id, amenity_id)
SELECT c.cafe_id, a.amenity_id
FROM (
    VALUES
    ('goc-nho-uit','Wi-Fi'), ('goc-nho-uit','Ổ cắm'), ('goc-nho-uit','Máy lạnh'),
    ('moc-mien-coffee','Wi-Fi'), ('moc-mien-coffee','Sân vườn'), ('moc-mien-coffee','Chỗ đậu xe'),
    ('tram-hoc-bai','Wi-Fi'), ('tram-hoc-bai','Ổ cắm'), ('tram-hoc-bai','Phòng yên tĩnh'), ('tram-hoc-bai','Máy lạnh'),
    ('nang-rooftop','Wi-Fi'), ('nang-rooftop','Rooftop'), ('nang-rooftop','Chỗ đậu xe'),
    ('ca-phe-ky-tuc','Wi-Fi'), ('ca-phe-ky-tuc','Ổ cắm'), ('ca-phe-ky-tuc','Mở cửa muộn'),
    ('lang-specialty','Wi-Fi'), ('lang-specialty','Quầy bar'), ('lang-specialty','Máy lạnh'),
    ('nha-kinh-cafe','Wi-Fi'), ('nha-kinh-cafe','Sân vườn'), ('nha-kinh-cafe','Máy lạnh'),
    ('bet-24','Wi-Fi'), ('bet-24','Chỗ đậu xe'), ('bet-24','Bàn nhóm'),
    ('hien-mua','Wi-Fi'), ('hien-mua','Ổ cắm'), ('hien-mua','Kệ sách'),
    ('rang-lab','Wi-Fi'), ('rang-lab','Quầy bar'), ('rang-lab','Chỗ đậu xe'),
    ('vuon-dat-nau','Wi-Fi'), ('vuon-dat-nau','Sân vườn'), ('vuon-dat-nau','Chỗ đậu xe'),
    ('dem-thuc-coffee','Wi-Fi'), ('dem-thuc-coffee','Ổ cắm'), ('dem-thuc-coffee','Mở cửa 24 giờ'), ('dem-thuc-coffee','Máy lạnh')
) AS expected(slug, amenity)
JOIN cafes c ON c.slug = expected.slug
JOIN amenities a ON a.name = expected.amenity
ON CONFLICT DO NOTHING;

DELETE FROM cafe_social_links
WHERE cafe_id IN (
    SELECT cafe_id FROM cafes WHERE slug IN (
        'goc-nho-uit','moc-mien-coffee','tram-hoc-bai','nang-rooftop',
        'ca-phe-ky-tuc','lang-specialty','nha-kinh-cafe','bet-24',
        'hien-mua','rang-lab','vuon-dat-nau','dem-thuc-coffee'
    )
);

INSERT INTO cafe_social_links (
    social_id, cafe_id, platform, url, is_official
)
SELECT
    md5('social:' || links.slug || ':' || links.platform)::uuid,
    c.cafe_id,
    links.platform,
    links.url,
    false
FROM (
    VALUES
    ('goc-nho-uit','facebook','https://www.facebook.com/'),
    ('moc-mien-coffee','instagram','https://www.instagram.com/'),
    ('nang-rooftop','instagram','https://www.instagram.com/'),
    ('lang-specialty','instagram','https://www.instagram.com/'),
    ('nha-kinh-cafe','facebook','https://www.facebook.com/'),
    ('nha-kinh-cafe','instagram','https://www.instagram.com/'),
    ('bet-24','facebook','https://www.facebook.com/'),
    ('hien-mua','instagram','https://www.instagram.com/'),
    ('rang-lab','instagram','https://www.instagram.com/'),
    ('vuon-dat-nau','facebook','https://www.facebook.com/'),
    ('dem-thuc-coffee','facebook','https://www.facebook.com/')
) AS links(slug, platform, url)
JOIN cafes c ON c.slug = links.slug
ON CONFLICT (cafe_id, platform) DO UPDATE SET
    url = EXCLUDED.url,
    is_official = EXCLUDED.is_official;

COMMIT;
