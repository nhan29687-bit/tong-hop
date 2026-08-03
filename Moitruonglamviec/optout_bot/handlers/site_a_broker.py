import logging
from handlers.base_handler import BaseOptOutHandler

logger = logging.getLogger(__name__)

class SiteABrokerHandler(BaseOptOutHandler):
    @property
    def site_name(self) -> str:
        return "Example DataBroker A"

    @property
    def optout_url(self) -> str:
        return "https://example-databroker-a.com/privacy/opt-out"

    async def process(self) -> bool:
        try:
            logger.info(f"[{self.site_name}] Đang truy cập {self.optout_url}...")
            await self.page.goto(self.optout_url, wait_until="domcontentloaded")

            # 1. Điền các ô thông tin
            await self.page.fill('input[name="email"]', self.user_data["email"])
            await self.page.fill('input[name="phone"]', self.user_data["phone"])

            # 2. Tích chọn điều khoản (nếu có)
            agree_checkbox = self.page.locator('input[type="checkbox"]#agree')
            if await agree_checkbox.is_visible():
                await agree_checkbox.check()

            # 3. Bấm nút Submit
            await self.page.click('button[type="submit"]')

            # 4. Chờ phần tử thông báo thành công xuất hiện
            success_indicator = self.page.locator('.success-message')
            await success_indicator.wait_for(state="visible", timeout=10000)

            logger.info(f"[{self.site_name}] Gửi Opt-Out thành công!")
            return True

        except Exception as e:
            logger.error(f"[{self.site_name}] Thất bại: {str(e)}")
            return False