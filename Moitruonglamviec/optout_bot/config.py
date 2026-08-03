import os

# Thông tin người dùng cần gửi yêu cầu xóa
USER_DATA = {
    "email": "nguoidung@example.com",
    "phone": "0912345678",
    "first_name": "Nguyen",
    "last_name": "Van A",
}

# Cấu hình Playwright
HEADLESS = True  # Đổi thành False để hiện UI khi debug
DEFAULT_TIMEOUT = 15000  # 15 giây