from abc import ABC, abstractmethod
from playwright.async_api import Page

class BaseOptOutHandler(ABC):
    def __init__(self, page: Page, user_data: dict):
        self.page = page
        self.user_data = user_data

    @property
    @abstractmethod
    def site_name(self) -> str:
        """Tên của nền tảng/web"""
        pass

    @property
    @abstractmethod
    def optout_url(self) -> str:
        """Đường dẫn đến trang điền biểu mẫu Opt-Out"""
        pass

    @abstractmethod
    async def process() -> bool:
        """Kịch bản tương tác: Điền form, bấm nút và xác nhận thành công"""
        pass