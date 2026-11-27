"""Thêm (hoặc làm mới) dữ liệu minh hoạ cho trình diễn vào CSDL hiện tại.

    uv run python -m scripts.demo_extras

Chỉ đụng tới phần minh hoạ (nguồn seed:S_DEMO, biểu đồ D_*, mục tiêu minh hoạ); số liệu thật giữ nguyên.
"""

from app.db import SessionLocal, init_db
from app.demo_extras import apply_demo_extras


def main() -> None:
    init_db()
    with SessionLocal() as s:
        print(apply_demo_extras(s))
        s.commit()


if __name__ == "__main__":
    main()
