"""Dữ liệu minh hoạ bổ sung cho buổi trình diễn (hội thảo 04/12/2026).

File seed của Cục chỉ có số năm 2025 cho phần lớn chỉ tiêu, chưa có mục tiêu, số theo ngành, theo tỉnh
hay so sánh quốc tế. Để trình diễn bố cục mới (xu hướng theo năm, tiến độ mục tiêu, chuyên đề phân tích),
module này thêm số GIẢ LẬP – luôn gắn `is_simulated = True`, `data_status = "simulated"` và nguồn
"Dữ liệu minh hoạ" để giao diện ghi nhãn thống nhất. Không ghi đè số thật: chỉ thêm năm còn thiếu.

Không thay số hay trạng thái chính thức: năm đã có dòng của Cục (kể cả dòng chữ như "Chưa tính được")
được giữ nguyên. Nguồn minh hoạ xếp ưu tiên THẤP NHẤT (analytics.origin_rank) nên số thật nhập sau luôn thắng.

Chạy lại an toàn (xoá phần minh hoạ cũ rồi thêm lại):

    uv run python -m scripts.demo_extras
"""

from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.analytics import headline_breakdown
from app.datapoints import NATIONAL
from app.models import ChartSeries, DataPoint, DataStatus, Indicator, Region

ORIGIN = "seed:S_DEMO"
CHART_PREFIX = "D_"
FIG = "Minh hoạ"
NOTE = "Dữ liệu minh hoạ (giả lập) phục vụ trình diễn, không phải số liệu thống kê"
YEARS = ["2021", "2022", "2023", "2024", "2025"]

# Chuỗi năm đặt tay cho các chỉ tiêu dùng trong trình diễn (chỉ dùng năm chưa có số thật)
SERIES: dict[str, dict[str, float]] = {
    "0303": {"2021": 4.71, "2022": 4.8, "2023": 3.65, "2024": 5.88},
    "0301": {"2021": 14.6, "2022": 15.1},
    "0201": {"2021": 41230, "2022": 44180, "2023": 47950, "2024": 50320},
    "0202": {"2021": 1312, "2022": 1478, "2023": 1655},
    "0203": {"2021": 402, "2022": 455, "2023": 538},
    "0209": {"2021": 86, "2022": 94, "2023": 101},
    "0210": {"2021": 21480, "2022": 24350, "2023": 27120, "2024": 29610},
    "0207": {"2021": 6.8, "2022": 7.4, "2023": 8.1, "2024": 8.9},
    "0208": {"2021": 410, "2022": 465, "2023": 512, "2024": 560},
    "0414": {"2023": 4.5, "2024": 32.0},
    "0416": {"2021": 12.2, "2022": 12.8, "2023": 12.5, "2024": 12.9},
    "0423": {"2021": 18.6, "2022": 25.4, "2023": 35.2, "2024": 43.6},
    "0420": {"2021": 82.0, "2022": 85.5, "2023": 88.0, "2024": 90.1},
    "0421": {"2021": 30.1, "2022": 34.5, "2023": 39.0, "2024": 44.2},
    "0422": {"2021": 80.4, "2022": 81.6, "2023": 83.0, "2024": 84.5},
    "0404": {"2021": 15.2, "2022": 17.8, "2023": 20.5, "2024": 23.1},
    "0406": {"2021": 136.0, "2022": 142.1, "2023": 146.8, "2024": 160.5},
    "0407": {"2021": 31200, "2022": 34100, "2023": 37650, "2024": 40020},
    "0408": {"2021": 4.21, "2022": 4.35, "2023": 4.48, "2024": 4.62},
    "0418": {"2021": 22.0, "2022": 48.5, "2023": 63.0, "2024": 74.8},
    "0415": {"2021": 20.1, "2022": 22.8, "2023": 24.6, "2024": 26.3},
}
UNITS = {"0421": "%", "0422": "điểm (0–100)"}

# Mục tiêu (mốc chính sách) – minh hoạ cho tính năng "Tiến độ mục tiêu"
TARGETS = {"0402": (30.0, 2030)}

# Tỷ trọng kinh tế số trong GRDP của một số tỉnh, thành phố (năm 2025)
PROVINCE_DIGITAL = {"HNI": 18.2, "HCM": 22.0, "HPG": 15.4, "DNG": 16.7, "BNH": 28.5, "TNN": 26.1,
                    "QNH": 10.4, "CTO": 9.6, "NAN": 7.8, "GLI": 5.2, "KHA": 8.9, "DNI": 12.3}


def _charts(digital_va: dict[str, float]) -> list[dict]:
    rows: list[dict] = []

    def add(cid, title, series, category, value, unit):
        rows.append({"chart_id": cid, "title_vi": title, "series": series, "category": category, "value": value, "unit": unit})

    # Năng suất theo khu vực kinh tế
    for yr, vals in (("2024", (5.1, 4.9, 4.2)), ("2025", (5.9, 6.4, 4.8))):
        for sec, v in zip(("Nông, lâm, thuỷ sản", "Công nghiệp và xây dựng", "Dịch vụ"), vals):
            add("D_LP_SECTOR", "Tốc độ tăng năng suất lao động theo khu vực kinh tế", f"Năm {yr}", sec, v, "%")
    # So sánh quốc tế: NSLĐ theo PPP và cường độ R&D
    intl = [("Việt Nam", 27.2, 0.42), ("Indonesia", 29.5, 0.28), ("Philippines", 25.8, 0.32),
            ("Thái Lan", 39.6, 1.21), ("Malaysia", 69.8, 0.95), ("Singapore", 158.4, 2.16)]
    for name, lp, rd in intl:
        add("D_INTL_LP_RD", "Năng suất lao động và cường độ R&D: Việt Nam và một số nước ASEAN",
            "NSLĐ theo PPP (nghìn USD/lao động, 2024)", name, lp, "nghìn USD PPP")
    for name, lp, rd in intl:
        add("D_INTL_LP_RD", "Năng suất lao động và cường độ R&D: Việt Nam và một số nước ASEAN",
            "Chi cho R&D (% GDP, 2023)", name, rd, "% GDP")
    # Cơ cấu kinh tế số: lõi công nghệ số và số hoá các ngành khác (tổng = 0402)
    core_share = {"2021": .56, "2022": .55, "2023": .53, "2024": .52, "2025": .5}
    for yr in YEARS:
        tot = digital_va.get(yr)
        if tot is None:
            continue
        core = round(tot * core_share[yr], 2)
        add("D_DIGITAL_STRUCT", "Cơ cấu giá trị tăng thêm của kinh tế số", "Kinh tế số lõi (ngành công nghệ số)", yr, core, "% GDP")
        add("D_DIGITAL_STRUCT", "Cơ cấu giá trị tăng thêm của kinh tế số", "Số hoá các ngành khác", yr, round(tot - core, 2), "% GDP")
        add("D_DIGITAL_STRUCT", "Cơ cấu giá trị tăng thêm của kinh tế số", "Tổng (0402)", yr, tot, "% GDP")
    return rows


def _point(ind: Indicator, period: str, value: float, unit: str | None, breakdown: str,
           geography: str = NATIONAL, region: str = "VN") -> DataPoint:
    return DataPoint(indicator_id=ind.id, period=period, geography=geography, breakdown=breakdown, value=value,
                     unit=unit, origin=ORIGIN, is_current=True, status=DataStatus.PUBLISHED, extracted_by="demo",
                     data_status="simulated", is_simulated=True, period_type="Y", region_code=region,
                     excerpt=NOTE, warnings=[], meta={})


def clear(session: Session) -> None:
    session.execute(delete(DataPoint).where(DataPoint.origin == ORIGIN))
    session.execute(delete(ChartSeries).where(ChartSeries.chart_id.like(CHART_PREFIX + "%")))
    for code, (val, year) in TARGETS.items():  # chỉ gỡ mục tiêu minh hoạ; mục tiêu Admin đã sửa giữ nguyên
        ind = session.scalar(select(Indicator).where(Indicator.code == code))
        if ind is not None and (ind.target_value, ind.target_year) == (val, year):
            ind.target_value = ind.target_year = None
    session.flush()


def apply_demo_extras(session: Session) -> dict:
    clear(session)
    inds = {i.code: i for i in session.scalars(select(Indicator).where(Indicator.indicator_set == "2244"))}
    added = 0
    for code, series in SERIES.items():
        ind = inds.get(code)
        if ind is None:
            continue
        real = session.scalars(select(DataPoint).where(
            DataPoint.indicator_id == ind.id, DataPoint.is_current.is_(True), DataPoint.region_code == "VN",
            DataPoint.geography == NATIONAL, DataPoint.period_type == "Y")).all()
        num = [p for p in real if p.value is not None]
        bd = (headline_breakdown(code, num) if num else None) or "Tổng số"
        # năm đã có dòng chính thức (số hoặc trạng thái dạng chữ) → không thêm số minh hoạ
        have = {p.period for p in real if p.breakdown == bd or p.value is None}
        unit = next((p.unit for p in real if p.breakdown == bd and p.unit), None) or UNITS.get(code) or ind.unit
        for yr, v in series.items():
            if yr not in have:
                session.add(_point(ind, yr, v, unit, bd))
                added += 1

    # tỷ trọng kinh tế số theo tỉnh (gắn vào 0402 để trang Địa phương hiển thị được)
    regions = {r.code: r for r in session.scalars(select(Region))}
    prov = 0
    if "0402" in inds:
        for rc, v in PROVINCE_DIGITAL.items():
            if rc in regions:
                session.add(_point(inds["0402"], "2025", v, "% GRDP", "Tổng số", regions[rc].name_vi, rc))
                prov += 1

    for code, (val, year) in TARGETS.items():
        if code in inds and inds[code].target_value is None:
            inds[code].target_value, inds[code].target_year = val, year

    va = {}
    if "0402" in inds:
        for p in session.scalars(select(DataPoint).where(
                DataPoint.indicator_id == inds["0402"].id, DataPoint.is_current.is_(True), DataPoint.region_code == "VN",
                DataPoint.period_type == "Y", DataPoint.breakdown == "Tổng số", DataPoint.value.is_not(None))):
            va.setdefault(p.period, p.value)
    charts = _charts(va)
    for i, r in enumerate(charts):
        session.add(ChartSeries(figure_ref=FIG, note=NOTE, order_no=1000 + i, **r))
    session.flush()
    return {"annual_points": added, "province_points": prov, "chart_rows": len(charts), "targets": len(TARGETS)}
