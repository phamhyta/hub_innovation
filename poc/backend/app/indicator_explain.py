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

# Bản tiếng Việt phần hạn chế trong Phụ lục A của báo cáo (nguyên văn tiếng Anh giữ trong CSDL)
LIMIT_VI = {
    "0101": "Tổng số theo kỳ báo cáo gần nhất; đo theo việc làm tại tổ chức, chi tiết nghề nghiệp/trình độ còn hạn chế.",
    "0102": "Chỉ gồm ngân sách nhà nước; đầu tư ngoài nhà nước và phân tổ theo chức năng chưa đầy đủ.",
    "0201": "Gồm 27.588 bài trong nước và 25.260 bài quốc tế.",
    "0202": "Gồm 1.226 đơn sáng chế và 670 đơn giải pháp hữu ích.",
    "0203": "Gồm 308 bằng sáng chế và 313 bằng giải pháp hữu ích được cấp.",
    "0204": "Chưa có số đơn giống vật nuôi, thuỷ sản; khung bảo hộ khác nhau theo loại.",
    "0205": "Chưa có văn bằng bảo hộ tương đương cho giống vật nuôi, thuỷ sản.",
    "0206": "Gồm 587 tiến sĩ và 1.711 thạc sĩ hoàn thành qua tham gia nhiệm vụ KH&CN.",
    "0207": "Chỉ tính chuyển giao/ứng dụng quan sát được; phần tự sử dụng chưa được ghi nhận đầy đủ.",
    "0208": "Gồm 25.595 tỷ đồng từ sáng chế và 0,12 tỷ đồng từ giải pháp hữu ích; chưa có giá trị chuyển giao giống cây trồng.",
    "0210": "Khoảng 94,3% là chuyển giao vào Việt Nam; giá trị chuyển giao trong nước 1.800 tỷ đồng.",
    "0304": "Chờ kết quả điều tra đổi mới sáng tạo doanh nghiệp.",
    "0305": "Chưa có công cụ, phương pháp đo thống nhất cấp quốc gia.",
    "0403": "Chỉ tiêu bối cảnh cơ cấu; không thể quy toàn bộ cho KH, CN, ĐMST và CĐS.",
    "0404": "Chưa gồm doanh thu khu nông nghiệp công nghệ cao; các thành phần dùng đơn vị khác nhau.",
    "0405": "Số tổng hợp của Bộ dùng thước đo xuất khẩu công nghệ cao của GII; năm tham chiếu khác năm công bố.",
    "0406": "Giá trị 2025 là số ước tính mới nhất trong tổng hợp của Bộ.",
    "0407": "97,6% là dịch vụ tiêu chuẩn, đo lường, chất lượng; phạm vi dịch vụ đổi mới sáng tạo và số còn hẹp.",
    "0408": "Đo rộng theo việc làm tại tổ chức; cơ cấu nghề nghiệp, kỹ năng cần theo dõi riêng.",
    "0409": "Chưa có mẫu số chung toàn quốc; chưa nhận báo cáo của Bộ tại thời điểm tổng hợp.",
    "0410": "Mẫu số (đơn vị đủ điều kiện) và phương pháp đo chưa chuẩn hoá.",
    "0411": "Chưa có mẫu số chung cho mức độ số hoá tài nguyên văn hoá.",
    "0412": "Chưa có phương pháp đo thống nhất.",
    "0413": "Chưa có báo cáo quốc gia của cơ quan y tế chủ trì tại thời điểm tổng hợp.",
    "0415": "Thước đo thay thế do Ngân hàng Nhà nước đề xuất; không trùng với chỉ tiêu gốc (tỷ lệ giao dịch).",
    "0417": "Số lượng chưa phản ánh quy mô triển khai hay hiệu quả môi trường, kinh tế.",
    "0418": "5.196.042 tài khoản kích hoạt trên 6.060.630 tài khoản cá nhân đã cấp năm 2025.",
    "0419": "752.939 tài khoản doanh nghiệp; tài khoản cá nhân báo cáo cùng 0418.",
    "0420": "Đo mức sẵn có của dịch vụ; chưa cho thấy mức sử dụng thực tế hay chất lượng.",
    "0421": "Số ước tính một phần năm 2026, không dùng làm kết quả chính thức năm 2025.",
    "0424": "Số giao dịch tự nó chưa đo chất lượng dữ liệu hay giá trị tạo ra.",
    "0425": "Chứng thư luỹ kế có thể nhiều hơn số người dùng; cần thêm số liệu sử dụng thực tế.",
    "0426": "Chỉ số quốc tế; dùng điểm và thứ hạng kèm năm tham chiếu.",
    "0427": "Nhóm cao nhất của ITU; thứ 4 châu Á – Thái Bình Dương và thứ 3 ASEAN theo tổng hợp của Bộ.",
    "0428": "Hạng 2 trong nhóm thu nhập trung bình thấp và hạng 3 Đông Nam Á.",
    "0429": "Nhóm phát triển con người cao; giá trị chính thức mới nhất trong tổng hợp báo cáo.",
}

WHY_BY_PILLAR = {
    Pillar.INPUT: "Phản ánh nguồn lực đầu vào (nhân lực, đầu tư) cho KH, CN, ĐMST và CĐS.",
    Pillar.OUTPUT: "Phản ánh kết quả trực tiếp của nghiên cứu, sở hữu trí tuệ và chuyển giao công nghệ.",
    Pillar.EFFICIENCY: "Phản ánh hiệu quả: năng suất và đóng góp vào tăng trưởng kinh tế.",
    Pillar.IMPACT: "Phản ánh tác động tới kinh tế, xã hội, môi trường và quản trị.",
}


def explain(ind: Indicator, sources: list[str]) -> dict:
    what, why, limit, related = EXPLAIN.get(ind.code, (None, None, None, []))
    return {
        "what": what or ind.definition or f"{ind.name}" + (f" (đơn vị: {ind.unit})." if ind.unit else "."),
        "why": why or WHY_BY_PILLAR.get(ind.pillar) or ("Chỉ tiêu thống kê bổ trợ (bộ 137): dùng để đối chiếu và tính lại các chỉ tiêu 2244 trùng nội dung."
                                                       if ind.indicator_set == "137" else ""),
        "limit": limit or LIMIT_VI.get(ind.code),
        "limit_original": ind.limitation if not (limit or ind.code in LIMIT_VI) else None,  # tiếng Anh, Phụ lục A
        "sources": sources,
        "agencies": list(dict.fromkeys(a.agency.name for e in ind.framework_entries for a in e.assignments
                                       if a.role.value == "lead"))[:2] or ([ind.lead_agency_text] if ind.lead_agency_text else []),
        "related": related,
    }
