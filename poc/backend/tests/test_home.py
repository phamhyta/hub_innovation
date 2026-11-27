"""GĐ 2 – trang chủ (thẻ KPI, trạng thái 46 chỉ tiêu, khung I-O-O-I, phát hiện chính) và chi tiết chỉ tiêu."""

from sqlalchemy import select

from app.config import settings
from app.home import DEFAULT_FINDINGS, FINDINGS_SECTION
from app.models import Narrative
from app.seed_import import import_seed


def test_home_kpi_cards_follow_seed(seeded_client):
    h = seeded_client.get("/api/home").json()
    cards = h["kpi_cards"]
    assert len(cards) == 15  # đúng số dòng sheet kpi_cards, không ghi cứng
    first = cards[0]
    assert first["title"] == "Nhân lực STID" and first["value_display"] == "2,50 triệu người"
    assert first["data_status"] == "official_caveat" and first["indicator_code"] == "0101" and first["indicator_name"]
    by_code = {c["indicator_code"]: c for c in cards}
    assert len(by_code["0402"]["spark"]) == 5  # GTTT kinh tế số 2021–2025
    assert by_code["0101"]["spark"] == []  # chỉ một kỳ → không vẽ sparkline
    assert h["period"] == "2025" and h["release_file"] == "seed_data_2244.xlsx"
    assert h["counts"] == {"indicators": 46, "with_value": 37}


def test_home_status_summary_and_iooi(seeded_client):
    h = seeded_client.get("/api/home").json()
    groups = {g["classification"]: g for g in h["status_summary"]}
    assert len(groups) == 1 and all(g["total"] == 46 for g in groups.values())
    calc = groups["Tình trạng báo cáo 46 chỉ tiêu (Bảng 1.6, bản 27/11)"]["items"]
    assert [(x["label"], x["count"]) for x in calc] == [("Chính thức", 20), ("Đang cập nhật", 7), ("Thiếu dữ liệu", 18), ("Chưa có số liệu", 1)]
    # bảng mục tiêu quốc gia, thẻ 0.3 và 9 phát hiện của báo cáo 27/11
    assert len(h["targets"]) == 12 and {t["status"] for t in h["targets"]} >= {"Achieved", "Large gap", "Not measurable"}
    head = {c["code"]: c for c in h["headline"]}
    assert head["0402"]["why"].startswith("Mục tiêu khoảng 30%") and [t["year"] for t in head["0402"]["targets"]] == [2026, 2030]
    assert [x["text"] for x in h["highlights"]][0].startswith("Năng suất đang tăng tốc")
    assert [b["label"] for b in h["iooi"]] == ["Đầu vào", "Kết quả", "Hiệu quả", "Tác động"]
    assert [len(b["indicators"]) for b in h["iooi"]] == [2, 10, 5, 29]
    assert all(x["data_status"] for b in h["iooi"] for x in b["indicators"])


def test_findings_created_once_and_edits_kept(seeded, seeded_client):
    session, _ = seeded
    h = seeded_client.get("/api/home").json()
    assert [f["title"] for f in h["findings"]] == [t for t, _ in DEFAULT_FINDINGS] and h["findings_source"]
    n = session.scalar(select(Narrative).where(Narrative.section == FINDINGS_SECTION).order_by(Narrative.order_no))
    n.text = "Nội dung đã biên tập"
    session.commit()
    import_seed(session, settings.seed_path)  # nhập lại không ghi đè, không nhân bản
    rows = session.scalars(select(Narrative).where(Narrative.section == FINDINGS_SECTION)).all()
    assert len(rows) == len(DEFAULT_FINDINGS) and any(r.text == "Nội dung đã biên tập" for r in rows)


def test_indicator_detail_annex_and_readiness(seeded_client):
    d = seeded_client.get("/api/indicators/0101/series").json()
    assert d["latest_result_text"].startswith("2,499,736") and d["recommendation"] and d["limitation"]
    assert d["stage"] == "Đầu vào" and d["frequency"] == "Y" and d["lead_agency_text"]
    r = d["readiness"]
    assert len(r) == 8 and r[0]["label"] == "Đầy đủ" and {x["score"] for x in r} <= {0, 1, 2, None}  # None: không áp dụng
    x = d["explain"]
    assert x["from_report"] and x["what"].startswith("Người làm việc trong các tổ chức") and x["limit"].startswith("Số nhân lực")
    assert seeded_client.get("/api/indicators/0402/series").json()["targets"][0]["value"] == 14.5
    assert all(x["level_vi"] for x in r)


def test_indicator_detail_quarterly_series_is_marked(seeded_client):
    d = seeded_client.get("/api/indicators/0202/series").json()
    q = [s for s in d["series"] if any(p["period_type"] == "Q" for p in s["points"])]
    assert q and all(s["simulated"] for s in q)
    assert d["headline"]["latest"]["period"] == "2025" and not d["headline"]["latest"]["is_simulated"]


def test_cuc_sources_merged_into_one_series(seeded_client):
    d = seeded_client.get("/api/indicators/0202/series").json()
    cuc = [s for s in d["series"] if s["origin"] == "seed:CUC" and s["breakdown"] == "Tổng số"]
    assert len(cuc) == 1
    pts = {p["period"]: p for p in cuc[0]["points"]}
    assert set(pts) == {"2021", "2022", "2023", "2024", "2025"}
    assert pts["2024"]["origin"] == "seed:S_RPT2" and pts["2025"]["origin"] == "seed:S_RPT2"
