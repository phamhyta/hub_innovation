# Dữ liệu chuẩn cho PoC (file seed)

| | |
|---|---|
| Tệp | `seed_data_2244.xlsx` |
| Nguồn | Repo `GriffithBigDataVisualizationLab/CSIRO-2244-Documents`, thư mục `data/` (bản ngày 27/11/2026) |
| Dựng bởi | `scripts/build_seed_data.py` + `scripts/report_2711.py` trong repo trên, từ báo cáo quốc gia 2244 bản 27/11/2026 (`CSIRO_Technology_STID_Report.docx`, ưu tiên), báo cáo bản 15/09, bảng kết quả 2244 (01/09/2026) và `indicator_survey.xlsx` |

## Quy ước (theo sheet README trong tệp)

- Số năm (`period_type = Y`) là **số thật**. Ưu tiên số trong báo cáo 15/09. Chênh lệch với file Excel 01/09 ghi ở sheet `reconciliation`, chờ Cục xác nhận.
- Số quý (`fact_sim_quarterly`) là **số giả lập** (`is_simulated = 1`). Giao diện bắt buộc gắn nhãn "Dữ liệu minh hoạ".
- Số liệu tỉnh (`fact_province`) do tỉnh tự báo cáo, chưa kiểm chứng. **Không dùng để xếp hạng.**
- Bộ 137 (`mock_137_*`) và bảng ánh xạ `mapping_2244_137` là dữ liệu mẫu.

## Bản 27/11/2026

- Số năm ưu tiên báo cáo bản 27/11 (nguồn `S_RPT2`): Phụ lục A và các hình. Số trên hình không in nhãn đọc từ ảnh (Hình 2.7 năm 2021–2023, Hình 3.3, Hình 3.4).
- Sheet mới: `targets` (Bảng 0.1 + mục tiêu 2026), `dashboard_cards` (mục 0.3), `findings` (9 phát hiện, mục 0.4).
- `status_summary` theo Bảng 1.6 (20 chính thức / 7 đang cập nhật / 18 thiếu dữ liệu / 1 chưa có); ma trận sẵn sàng theo Phụ lục B mới.
- `chart_data`: 57 biểu đồ, phần lớn theo hình của báo cáo bản 27/11 (`figure_ref` dạng "Hình x.y").

## Nhập vào hệ thống

```bash
cd poc/backend
uv run python -m scripts.import_seed --dry-run   # xem số dòng mới / thay đổi / bỏ, không ghi
uv run python -m scripts.import_seed             # nhập (chạy lại an toàn)
```

Khi Cục gửi bản mới, thay tệp này (giữ nguyên cấu trúc sheet và cột) rồi chạy lại lệnh nhập.
