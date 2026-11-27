"""Dữ liệu minh hoạ cho trình diễn (app/demo_extras.py): chỉ thêm năm báo cáo không có số, luôn gắn nhãn giả lập."""

from sqlalchemy import select

from app.demo_extras import ORIGIN, apply_demo_extras
from app.models import ChartSeries, DataPoint, Indicator


def _ind(session, code):
    return session.scalar(select(Indicator).where(Indicator.code == code))


def test_demo_extras_fill_gaps_only_and_are_labelled(seeded):
    session, _ = seeded
    ind = _ind(session, "0416")
    real = {p.period: p.value for p in session.scalars(select(DataPoint).where(
        DataPoint.indicator_id == ind.id, DataPoint.is_current.is_(True), DataPoint.period_type == "Y",
        DataPoint.region_code == "VN", DataPoint.value.is_not(None)))}
    r = apply_demo_extras(session)
    r2 = apply_demo_extras(session)  # chạy lại an toàn: không nhân đôi
    assert r == r2 and r["annual_points"] > 0
    demo = session.scalars(select(DataPoint).where(DataPoint.origin == ORIGIN)).all()
    assert demo and all(p.is_simulated and p.data_status == "simulated" for p in demo)
    years = {p.period for p in demo if p.indicator_id == ind.id and p.region_code == "VN"}
    assert years == {"2021", "2022", "2023", "2024"} and not (years & set(real)), "không ghi đè năm đã có số thật"
    # báo cáo 27/11 đã có số thật → không còn biểu đồ, số tỉnh hay chuỗi giả lập cho các chỉ tiêu này
    assert not session.scalars(select(ChartSeries).where(ChartSeries.chart_id.like("D_%"))).all()
    assert not [p for p in demo if p.region_code != "VN"]
    covered = {_ind(session, c).id for c in ("0201", "0202", "0301", "0303", "0402", "0423", "0406")}
    assert not [p for p in demo if p.indicator_id in covered]


def test_home_headline_mixes_real_and_demo_years(seeded, seeded_client):
    session, _ = seeded
    apply_demo_extras(session)
    h = seeded_client.get("/api/home").json()
    head = {c["code"]: c for c in h["headline"]}
    assert [c["code"] for c in h["headline"]] == ["0303", "0301", "0402", "0423", "0416", "0302"]
    assert not any(p["simulated"] for p in head["0303"]["points"]) and len(head["0303"]["points"]) == 5
    assert [p["simulated"] for p in head["0416"]["points"]] == [True, True, True, True, False]
    assert head["0302"]["points"] == []  # Cục ghi "Chưa tính": giữ trạng thái, không thêm số minh hoạ


def test_real_data_beats_demo_and_status_rows_are_kept(seeded):
    from app.analytics import best_by_period

    session, _ = seeded
    apply_demo_extras(session)
    ind = _ind(session, "0416")
    demo = session.scalar(select(DataPoint).where(DataPoint.indicator_id == ind.id, DataPoint.origin == ORIGIN,
                                                  DataPoint.period == "2024", DataPoint.region_code == "VN"))
    real = DataPoint(indicator_id=ind.id, period="2024", geography=demo.geography, breakdown=demo.breakdown, value=9.99,
                     unit="%", origin="agency:Đơn vị X", is_current=True, status=demo.status, period_type="Y", region_code="VN")
    session.add(real)
    session.flush()
    assert best_by_period([demo, real])["2024"].value == 9.99, "số thật nhập sau phải thắng số minh hoạ"
    i302 = _ind(session, "0302")
    assert not session.scalars(select(DataPoint).where(DataPoint.indicator_id == i302.id, DataPoint.origin == ORIGIN)).all()
