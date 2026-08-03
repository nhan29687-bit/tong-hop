import logging
from handlers.base_handler import BaseOptOutHandler

logger = logging.getLogger(__name__)

class SiteBBrokerHandler(BaseOptOutHandler):
    @property
    def site_name(self) -> str:
        return "Test Real Site (Wikipedia Search Form)"

    @property
    def optout_url(self) -> str:
        return "https://www.wikipedia.org"

    async def process(self) -> bool:
        try:
            logger.info(f"[{self.site_name}] Đang truy cập {self.optout_url}...")
            # Tăng thời gian chờ lên 30s để tránh bị timeout do mạng
            await self.page.goto(self.optout_url, wait_until="domcontentloaded", timeout=30000)

            # Thử điền thông tin email vào ô tìm kiếm của Wikipedia để test tương tác
            search_input = 'input[name="search"]'
            await self.page.fill(search_input, self.user_data["email"])
            
            logger.info(f"[{self.site_name}] Đã điền dữ liệu '{self.user_data['email']}' vào ô tìm kiếm thành công!")
            return True
        except Exception as e:
            logger.error(f"[{self.site_name}] Thất bại: {str(e)}")
            return False