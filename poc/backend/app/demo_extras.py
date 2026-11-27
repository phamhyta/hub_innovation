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
    # Báo cáo 27/11 đã có số thật cho 0201–0203, 0209 (2023–2025), 0210, 0301, 0303, 0402, 0404, 0406, 0414,
    # 0415 (2024), 0423, 0424, 0429 → không còn giả lập. Chỉ giữ năm mà báo cáo không có số.
    "0209": {"2021": 86, "2022": 94},
    "0207": {"2021": 6.8, "2022": 7.4, "2023": 8.1, "2024": 8.9},
    "0208": {"2021": 410, "2022": 465, "2023": 512, "2024": 560},
    "0407": {"2021": 31200, "2022": 34100, "2023": 37650, "2024": 40020},
    "0408": {"2021": 4.21, "2022": 4.35, "2023": 4.48, "2024": 4.62},
    "0415": {"2021": 20.1, "2022": 22.8, "2023": 24.6},
    "0416": {"2021": 12.2, "2022": 12.8, "2023": 12.5, "2024": 12.9},
    "0418": {"2021": 22.0, "2022": 48.5, "2023": 63.0, "2024": 74.8},
    "0420": {"2021": 32.0, "2022": 36.5, "2023": 39.0, "2024": 41.9},
}
UNITS: dict[str, str] = {}

# Mục tiêu: lấy từ bảng mục tiêu quốc gia của báo cáo (sheet `targets`), không còn giả lập
TARGETS: dict[str, tuple[float, int]] = {}

# Số liệu tỉnh về kinh tế số: lấy từ Hình 3.8 của báo cáo (fact_province), không còn giả lập
PROVINCE_DIGITAL: dict[str, float] = {}


def _charts(digital_va: dict[str, float]) -> list[dict]:
    """Báo cáo 27/11 đã có biểu đồ thật cho năng suất theo khu vực, so sánh quốc tế và cơ cấu kinh tế số."""
    return []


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
