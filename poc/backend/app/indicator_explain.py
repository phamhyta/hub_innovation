"""Ba ô giải thích trên trang chi tiết chỉ tiêu (góp ý demo 26/11, mục 3):
"Chỉ tiêu đo lường gì?", "Vì sao quan trọng?", "Nguồn và giới hạn dữ liệu" + chỉ tiêu liên quan.

Viết sẵn cho các chỉ tiêu dùng trong trình diễn; chỉ tiêu khác dùng câu chung theo nhóm và phần hạn chế
trong Phụ lục A của báo cáo (nguyên văn tiếng Anh nếu chưa có bản dịch).
"""

from __future__ import annotations

from app.models import Indicator, Pillar

# mã → (đo lường gì, vì sao quan trọng, giới hạn dữ liệu, chỉ tiêu liên quan)
EXPLAIN: dict[str, tuple[str, str, str | None, list[str]]] = {
    "0303": ("Tốc độ tăng năng suất lao động của toàn nền kinh tế so với năm trước (GDP theo giá so sánh trên mỗi lao động đang làm việc).",
             "Năng suất là kênh chính để KH, CN, ĐMST và CĐS đóng góp vào tăng trưởng. Đọc cùng 0301 và 0302 để thấy động lực đóng góp.",
             "Số năm 2025 là số ước tính, chờ số chính thức của cơ quan thống kê.", ["0301", "0302", "0402"]),
    "0301": ("Tỷ trọng giá trị tăng thêm của các hoạt động KH, CN, ĐMST và CĐS trong GDP.",
             "Cho biết quy mô của khu vực KH, CN, ĐMST và CĐS trong nền kinh tế. Đây là tỷ trọng, không phải mức đóng góp vào tăng trưởng (0302).",
             "Phương pháp gộp và phần trùng với các thước đo kinh tế số đang được hoàn thiện.", ["0302", "0303", "0402"]),
    "0302": ("Phần đóng góp của KH, CN, ĐMST và CĐS vào tốc độ tăng trưởng kinh tế, thông qua năng suất các nhân tố tổng hợp.",
             "Trả lời trực tiếp câu hỏi trọng tâm của Quyết định 2244: KH, CN, ĐMST và CĐS đóng góp bao nhiêu vào tăng trưởng.",
             "Phương pháp tính chính thức đang hoàn thiện, chưa có số quốc gia.", ["0301", "0303"]),
    "0402": ("Giá trị tăng thêm do kinh tế số tạo ra (ngành công nghệ số và phần số hoá ở các ngành khác) so với GDP. Đây là giá trị tăng thêm, không phải doanh thu.",
             "Phản ánh quy mô kinh tế số trong nền kinh tế; chưa đo riêng tác động nhân quả của chuyển đổi số.",
             "Số ước tính của cơ quan thống kê quốc gia.", ["0301", "0303", "0401"]),
    "0401": ("Tỷ trọng kinh tế số trong GDP, tính theo tổng giá trị sản xuất hoặc giá trị giao dịch (GO/GDP, GMV/GDP).",
             "Cho biết độ phủ của hoạt động kinh tế số; đọc cùng 0402 (giá trị tăng thêm) để tránh tính trùng.",
             "Hai cách tính cho kết quả rất khác nhau; không so sánh trực tiếp với 0402.", ["0402", "0403"]),
    "0201": ("Số bài báo khoa học của Việt Nam công bố trên tạp chí trong nước và quốc tế trong năm.",
             "Đo năng lực tạo tri thức. Cần đặt cạnh sáng chế (0202–0203) và chuyển giao (0207–0210) để thấy tri thức có được đưa vào sử dụng.",
             None, ["0202", "0203", "0209"]),
    "0202": ("Số đơn đăng ký sáng chế, giải pháp hữu ích của tổ chức, cá nhân Việt Nam nộp trong năm.",
             "Cho biết năng lực tạo công nghệ có thể bảo hộ – bước giữa công bố khoa học và ứng dụng.", None, ["0201", "0203", "0207"]),
    "0203": ("Số bằng độc quyền sáng chế, giải pháp hữu ích được cấp cho tổ chức, cá nhân Việt Nam trong năm.",
             "Cho biết kết quả sở hữu trí tuệ được công nhận; đọc cùng 0207–0208 để thấy mức khai thác thương mại.", None, ["0202", "0207", "0208"]),
    "0209": ("Số hợp đồng chuyển giao công nghệ đã đăng ký với cơ quan quản lý trong năm, gồm chuyển giao vào Việt Nam, trong nước và ra nước ngoài.",
             "Cho biết tri thức và công nghệ có được đưa vào sử dụng hay không – mắt xích giữa kết quả nghiên cứu và hiệu quả kinh tế.",
             "Chỉ gồm hợp đồng đã đăng ký; phần do địa phương tổng hợp còn là số ước tính.", ["0210", "0207", "0208"]),
    "0210": ("Tổng giá trị các hợp đồng chuyển giao công nghệ đã đăng ký trong năm.",
             "Đo quy mô kinh tế của hoạt động chuyển giao công nghệ.", None, ["0209", "0208"]),
    "0423": ("Tỷ lệ hồ sơ thủ tục hành chính được xử lý trực tuyến toàn trình trên tổng số hồ sơ.",
             "Phản ánh lợi ích trực tiếp của chuyển đổi số đối với người dân và doanh nghiệp.",
             "Thước đo sử dụng/hoàn thành; khi so sánh theo thời gian cần giữ nguyên phạm vi.", ["0420", "0421", "0422", "0414"]),
    "0416": ("Theo Quyết định 2244: tỷ lệ năng lượng tái tạo trong tiêu thụ năng lượng. Số hiện có là tỷ lệ sản lượng điện tái tạo (gió, mặt trời, sinh khối), không gồm thuỷ điện.",
             "Đo đóng góp của công nghệ vào chuyển dịch năng lượng và phát triển bền vững.",
             "Phạm vi khác định nghĩa: không so sánh trực tiếp với các thước đo năng lượng tái tạo rộng hơn.", ["0417"]),
    "0414": ("Tỷ lệ dân số được phủ sóng mạng di động băng rộng 5G.",
             "Hạ tầng số là điều kiện để người dân, doanh nghiệp tiếp cận dịch vụ số.",
             "Đo phủ sóng theo dân số; khác tỷ lệ thuê bao hoặc phủ sóng theo diện tích.", ["0423", "0418"]),
    "0421": ("Tỷ lệ người dân sử dụng dịch vụ công trực tuyến trên Cổng Dịch vụ công quốc gia.",
             "Cho biết dịch vụ số có thực sự được người dân dùng, không chỉ được cung cấp.", None, ["0420", "0422", "0423"]),
    "0422": ("Mức độ hài lòng của người dân đối với dịch vụ công trực tuyến.",
             "Đo chất lượng lợi ích người dân nhận được từ chính phủ số.",
             "Chưa có công cụ đo quốc gia về mức độ hài lòng.", ["0421", "0423"]),
}

# Bản tiếng Việt cột "Principal interpretation" của Phụ lục A (báo cáo bản 27/11/2026)
LIMIT_VI = {
    "0101": "Số nhân lực theo tổ chức đã báo cáo; độ phủ và phần trùng khác nhau giữa các nhóm.",
    "0102": "Dự toán ngân sách nhà nước đã báo cáo; chưa gồm chi ngoài nhà nước.",
    "0201": "Báo cáo riêng bài quốc tế và trong nước; số theo lĩnh vực có thể trùng. Không cộng gộp thành một tổng.",
    "0202": "1.671 đơn sáng chế và 916 đơn giải pháp hữu ích của người nộp đơn Việt Nam.",
    "0203": "671 bằng sáng chế và 487 bằng giải pháp hữu ích cấp cho người Việt Nam.",
    "0204": "Có số liệu giống cây trồng; giống vật nuôi, thuỷ sản cần thước đo riêng.",
    "0205": "Có văn bằng giống cây trồng; các loại giống khác cần thước đo riêng.",
    "0206": "Số 2.029 là tổng của bảng kết quả, thiếu 269 thạc sĩ NAFOSTED; cộng đủ hai nguồn (cơ sở giáo dục đại học và NAFOSTED) là 2.298 người (587 tiến sĩ, 1.711 thạc sĩ) và có thể trùng người. Cần đối chiếu để có số học viên duy nhất.",
    "0207": "Tỷ lệ chuyển giao đã ghi nhận; phần tự sử dụng và độ trễ giữa các năm cần đo riêng.",
    "0208": "File Excel báo cáo riêng 120 triệu đồng của giải pháp hữu ích; chưa có giá trị chuyển giao giống cây trồng.",
    "0209": "108 hợp đồng chuyển giao vào, 10 trong nước, không có hợp đồng ra nước ngoài; chỉ gồm hợp đồng đã đăng ký, cấp phép.",
    "0210": "Giá trị theo hợp đồng, không phải số đã thanh toán; tổng quốc gia không đổi, nên đối chiếu thêm theo thành phần.",
    "0301": "Thước đo quy mô kinh tế; cách gộp và phần trùng với giá trị tăng thêm kinh tế số cần ghi chú.",
    "0302": "Chưa có kết quả quốc gia; đánh giá được thực hiện riêng.",
    "0303": "Tăng năng suất lao động toàn quốc; không phải phần đóng góp riêng của STID.",
    "0304": "Điều tra đổi mới sáng tạo doanh nghiệp; cần dùng thống nhất định nghĩa doanh thu sản phẩm mới.",
    "0305": "Cần xây dựng phương pháp thống nhất đo tiết kiệm chi phí ròng và hiệu quả vận hành.",
    "0401": "File Excel báo cáo tỷ lệ tổng giá trị sản xuất/GDP theo đề xuất; chưa có kết quả theo định nghĩa luật định.",
    "0402": "Giá trị tăng thêm kinh tế số; cần giữ phạm vi tài khoản quốc gia nhất quán.",
    "0403": "Chỉ tiêu bối cảnh cơ cấu, không quy toàn bộ cho STID; phần còn lại là thuế sản phẩm thuần.",
    "0404": "Số tổng khu công nghệ cao gộp doanh thu, sản xuất và thương mại – nên dùng riêng từng thành phần. Tổng khu công nghệ số cần đối chiếu; chưa có số khu nông nghiệp công nghệ cao.",
    "0405": "Định nghĩa quốc gia khác thước đo của GII (tỷ trọng trên tổng thương mại); chưa có số năm 2025.",
    "0406": "Giá trị xuất khẩu CNTT; không phải giá trị gia tăng hay sở hữu trong nước.",
    "0407": "Tổng đã báo cáo chưa gồm doanh thu dịch vụ hỗ trợ đổi mới sáng tạo và chuyển đổi số; chưa phải thước đo đầy đủ thị trường.",
    "0408": "Tính từ 0101; áp dụng các lưu ý về phân loại và độ phủ nhân lực.",
    "0409": "Cần thống nhất định nghĩa tiếp cận, tham gia và mẫu số dân số đủ điều kiện.",
    "0410": "Triển khai ở địa phương và số liệu năm 2026 chỉ để bổ sung; cần thống nhất đơn vị và tiêu chí đủ điều kiện.",
    "0411": "Chưa có mẫu số chung cho mọi tài nguyên văn hoá; dùng số lượng triển khai có ghi ngày, tách các cập nhật năm 2026.",
    "0412": "Có bằng chứng từ chương trình; cần xây dựng thước đo định lượng chung về đổi mới sáng tạo trong văn hoá.",
    "0413": "Số liệu y tế số trước đây chỉ là bối cảnh, chưa phải kết quả quốc gia năm 2025.",
    "0414": "Phủ sóng theo dân số, không phải số thuê bao hay mức sử dụng thực tế.",
    "0415": "Giá trị thanh toán không dùng tiền mặt/GDP, không phải tỷ lệ giao dịch theo định nghĩa gốc.",
    "0416": "Thước đo thay thế bằng sản lượng điện tái tạo được chọn, không phải tỷ trọng tái tạo trong tổng tiêu thụ năng lượng cuối cùng.",
    "0417": "Số đã báo cáo chưa phải danh mục quốc gia đầy đủ; cần làm rõ định nghĩa và quy mô triển khai.",
    "0418": "Tỷ lệ kích hoạt tài khoản cá nhân cấp mới trong năm; khác với mức sử dụng thực tế.",
    "0419": "Tổng trong file Excel gồm công dân, tổ chức và người nước ngoài; không phải số luỹ kế hay tài khoản đang hoạt động.",
    "0420": "Mức sẵn có của dịch vụ trực tuyến; khác với mức sử dụng, hoàn thành và hài lòng.",
    "0421": "Số hồ sơ một phần năm 2026 không đo được số người dùng duy nhất hay tỷ lệ người dân sử dụng dịch vụ.",
    "0422": "Cần xây dựng thước đo thống nhất về mức hài lòng và khả năng tiếp cận dịch vụ số.",
    "0423": "Thay đổi qua các năm phản ánh cả mở rộng triển khai và cải thiện độ phủ số liệu.",
    "0424": "Chuỗi năm đã xác nhận; số giao dịch không phải số người dùng duy nhất hay mức tiết kiệm.",
    "0425": "Số chứng thư đã cấp luỹ kế; khác với số người dùng đang hoạt động.",
    "0426": "Chu kỳ công bố quốc tế; dùng nhất quán điểm, thứ hạng và kỳ công bố.",
    "0427": "Phân hạng của ITU so sánh được trong kỳ 2024; phương pháp khác các kỳ trước.",
    "0428": "GII 2025 của WIPO; phụ lục kỹ thuật ghi 37,1 điểm.",
    "0429": "Giữ chuỗi số quốc gia tách khỏi giá trị, thứ hạng HDI quốc tế do UNDP công bố.",
}

WHY_BY_PILLAR = {
    Pillar.INPUT: "Phản ánh nguồn lực đầu vào (nhân lực, đầu tư) cho KH, CN, ĐMST và CĐS.",
    Pillar.OUTPUT: "Phản ánh kết quả trực tiếp của nghiên cứu, sở hữu trí tuệ và chuyển giao công nghệ.",
    Pillar.EFFICIENCY: "Phản ánh hiệu quả: năng suất và đóng góp vào tăng trưởng kinh tế.",
    Pillar.IMPACT: "Phản ánh tác động tới kinh tế, xã hội, môi trường và quản trị.",
}


def explain(ind: Indicator, sources: list[str], card=None) -> dict:
    """card: thẻ mục 0.3 của báo cáo (DashboardCard) nếu chỉ tiêu có thẻ – ưu tiên văn bản của báo cáo."""
    what, why, limit, related = EXPLAIN.get(ind.code, (None, None, None, []))
    lim = LIMIT_VI.get(ind.code) or limit
    return {
        "what": (card.measures_vi if card and card.measures_vi else None) or what or ind.definition
                or f"{ind.name}" + (f" (đơn vị: {ind.unit})." if ind.unit else "."),
        "why": (card.why_vi if card and card.why_vi else None) or why or WHY_BY_PILLAR.get(ind.pillar)
               or ("Chỉ tiêu thống kê bổ trợ (bộ 137): dùng để đối chiếu và tính lại các chỉ tiêu 2244 trùng nội dung."
                   if ind.indicator_set == "137" else ""),
        "from_report": bool(card),
        "limit": lim,
        "limit_original": ind.limitation if not lim else None,  # tiếng Anh, Phụ lục A
        "sources": sources,
        "agencies": list(dict.fromkeys(a.agency.name for e in ind.framework_entries for a in e.assignments
                                       if a.role.value == "lead"))[:2] or ([ind.lead_agency_text] if ind.lead_agency_text else []),
        "related": related,
    }
