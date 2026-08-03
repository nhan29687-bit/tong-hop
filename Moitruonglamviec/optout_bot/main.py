import asyncio
import logging
from playwright.async_api import async_playwright

from config import USER_DATA, HEADLESS, DEFAULT_TIMEOUT
from handlers.site_a_broker import SiteABrokerHandler
from handlers.site_b_broker import SiteBBrokerHandler

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

async def run_optout_pipeline():
    handlers_to_run = [
        SiteABrokerHandler,
        SiteBBrokerHandler,
    ]

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=HEADLESS)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        page.set_default_timeout(DEFAULT_TIMEOUT)

        results = {}

        for handler_cls in handlers_to_run:
            handler = handler_cls(page, USER_DATA)
            success = await handler.process()
            results[handler.site_name] = "Thành công" if success else "Thất bại"

        await browser.close()

        print("\n=== BÁO CÁO KẾT QUẢ OPT-OUT ===")
        for site, status in results.items():
            print(f"- {site}: {status}")

if __name__ == "__main__":
    asyncio.run(run_optout_pipeline())