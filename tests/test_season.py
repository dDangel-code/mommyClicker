from mommyclicker.ui.header import season


def test_every_month_has_season():
    assert [season(m) for m in (12, 3, 6, 9)] == ["winter", "spring", "summer", "autumn"]
    assert all(season(m) for m in range(1, 13))
