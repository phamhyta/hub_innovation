"""Dữ liệu minh hoạ cho trình diễn (app/demo_extras.py): chỉ thêm năm thiếu, luôn gắn nhãn giả lập."""

from sqlalchemy import select

from app.demo_extras import ORIGIN, apply_demo_extras
from app.models import DataPoint, Indicator


def test_demo_extras_fill_gaps_only_and_are_labelled(seeded):
    session, _ = seeded
    ind = session.scalar(select(Indicator).where(Indicator.code == "0303"))
    real = {p.period: p.value for p in session.scalars(select(DataPoint).where(
        DataPoint.indicator_id == ind.id, DataPoint.is_current.is_(True), DataPoint.period_type == "Y",
        DataPoint.region_code == "VN", DataPoint.value.is_not(None)))}
    r = apply_demo_extras(session)
    r2 = apply_demo_extras(session)  # chạy lại an toàn: không nhân đôi
    assert r == r2 and r["annual_points"] > 0 and r["chart_rows"] > 0
    demo = session.scalars(select(DataPoint).where(DataPoint.origin == ORIGIN)).all()
    assert demo and all(p.is_simulated and p.data_status == "simulated" for p in demo)
    years = {p.period for p in demo if p.indicator_id == ind.id and p.region_code == "VN"}
    assert years and not (years & set(real)), "không ghi đè năm đã có số thật"
    assert session.scalar(select(Indicator).where(Indicator.code == "0402")).target_value == 30


def test_home_headline_and_charts_with_demo(seeded, seeded_client):
    session, _ = seeded
    apply_demo_extras(session)
    h = seeded_client.get("/api/home").json()
    assert [c["code"] for c in h["headline"]] == ["0303", "0301", "0402", "0423", "0416", "0302"]
    assert h["headline_years"][-1] == "2025" and len(h["highlights"]) == 3
    c = {x["chart_id"]: x for x in seeded_client.get("/api/charts").json()["items"]}
    assert c["D_LP_SECTOR"]["simulated"] and c["D_LP_SECTOR"]["source"].startswith("Dữ liệu minh hoạ")
    assert seeded_client.get("/api/indicators/0402/series").json()["explain"]["related"]


def test_real_data_beats_demo_and_status_rows_are_kept(seeded):
    from app.analytics import best_by_period

    session, _ = seeded
    apply_demo_extras(session)
    ind = session.scalar(select(Indicator).where(Indicator.code == "0303"))
    demo = session.scalar(select(DataPoint).where(DataPoint.indicator_id == ind.id, DataPoint.origin == ORIGIN,
                                                  DataPoint.period == "2024", DataPoint.region_code == "VN"))
    real = DataPoint(indicator_id=ind.id, period="2024", geography=demo.geography, breakdown=demo.breakdown, value=9.99,
                     unit="%", origin="agency:Đơn vị X", is_current=True, status=demo.status, period_type="Y", region_code="VN")
    session.add(real)
    session.flush()
    assert best_by_period([demo, real])["2024"].value == 9.99, "số thật nhập sau phải thắng số minh hoạ"
    # chỉ tiêu Cục ghi "Chưa tính" năm 2025: không thêm số minh hoạ cho năm đó
    i302 = session.scalar(select(Indicator).where(Indicator.code == "0302"))
    assert not session.scalars(select(DataPoint).where(DataPoint.indicator_id == i302.id, DataPoint.origin == ORIGIN)).all()
