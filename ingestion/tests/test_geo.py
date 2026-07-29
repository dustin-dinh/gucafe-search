from ingestion.matching.geo import distance_meters


def test_haversine_distance_in_meters() -> None:
    distance = distance_meters(10.7769, 106.7009, 10.7778, 106.7009)
    assert 95 < distance < 105
