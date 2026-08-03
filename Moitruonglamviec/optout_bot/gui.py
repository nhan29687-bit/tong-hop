import asyncio
import logging
import threading
import customtkinter as ctk
from playwright.async_api import async_playwright

# Import các handler đã dựng trước đó
from handlers.site_a_broker import SiteABrokerHandler
from handlers.site_b_broker import SiteBBrokerHandler

# Cấu hình giao diện CustomTkinter
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class TextboxLogHandler(logging.Handler):
    """Ghi log hệ thống trực tiếp vào widget CTkTextbox trên GUI"""
    def __init__(self, text_widget):
        super().__init__()
        self.text_widget = text_widget

    def emit(self, record):
        msg = self.format(record)
        def append():
            self.text_widget.configure(state="normal")
            self.text_widget.insert("end", msg + "\n")
            self.text_widget.see("end")
            self.text_widget.configure(state="disabled")
        self.text_widget.after(0, append)


class OptOutApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Công cụ Tự động gửi Yêu cầu Opt-Out")
        self.geometry("620x620")
        self.resizable(False, False)

        # 1. Tiêu đề
        self.label_title = ctk.CTkLabel(
            self, 
            text="HỆ THỐNG OPT-OUT BẢO VỆ DỮ LIỆU CÁ NHÂN", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.label_title.pack(pady=(20, 10))

        # 2. Khung nhập thông tin
        self.frame_inputs = ctk.CTkFrame(self)
        self.frame_inputs.pack(padx=20, pady=10, fill="x")

        self.entry_first_name = self._create_input("Họ (First Name):", self.frame_inputs)
        self.entry_last_name = self._create_input("Tên (Last Name):", self.frame_inputs)
        self.entry_email = self._create_input("Email:", self.frame_inputs)
        self.entry_phone = self._create_input("Số điện thoại:", self.frame_inputs)

        # 3. Tùy chọn Ẩn danh (Headless Browser)
        self.switch_headless = ctk.CTkSwitch(self, text="Chạy trình duyệt ẩn (Headless Mode)")
        self.switch_headless.select()
        self.switch_headless.pack(pady=10)

        # 4. Nút thực thi
        self.btn_start = ctk.CTkButton(
            self, 
            text="Bắt đầu gửi Yêu cầu Opt-Out", 
            command=self.start_pipeline_thread,
            font=ctk.CTkFont(size=14, weight="bold"),
            height=40
        )
        self.btn_start.pack(pady=10, fill="x", padx=20)

        # 5. Khung Log màn hình
        self.log_textbox = ctk.CTkTextbox(self, height=180, state="disabled")
        self.log_textbox.pack(padx=20, pady=(10, 20), fill="both", expand=True)

        # Cấu hình chuyển hướng Logger vào Textbox
        logger = logging.getLogger()
        logger.setLevel(logging.INFO)
        log_handler = TextboxLogHandler(self.log_textbox)
        log_handler.setFormatter(logging.Formatter("%(asctime)s - %(message)s", "%H:%M:%S"))
        logger.addHandler(log_handler)

    def _create_input(self, label_text, parent):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", padx=10, pady=5)
        
        label = ctk.CTkLabel(frame, text=label_text, width=140, anchor="w")
        label.pack(side="left")
        
        entry = ctk.CTkEntry(frame, placeholder_text=f"Nhập {label_text.lower()}...")
        entry.pack(side="right", fill="x", expand=True)
        return entry

    def start_pipeline_thread(self):
        user_data = {
            "first_name": self.entry_first_name.get().strip(),
            "last_name": self.entry_last_name.get().strip(),
            "email": self.entry_email.get().strip(),
            "phone": self.entry_phone.get().strip(),
        }

        if not user_data["email"] or not user_data["phone"]:
            logging.error("Vui lòng nhập đầy đủ Email và Số điện thoại!")
            return

        # Khóa nút bấm trong khi chạy
        self.btn_start.configure(state="disabled")
        headless = self.switch_headless.get() == 1

        # Tạo thread riêng để không làm treo GUI
        thread = threading.Thread(
            target=self.run_async_pipeline, 
            args=(user_data, headless),
            daemon=True
        )
        thread.start()

    def run_async_pipeline(self, user_data, headless):
        try:
            asyncio.run(self.execute_optout(user_data, headless))
        finally:
            # Mở lại nút bấm sau khi hoàn tất
            self.after(0, lambda: self.btn_start.configure(state="normal"))

    async def execute_optout(self, user_data, headless):
        logging.info("Khởi động tiến trình tự động...")
        handlers_to_run = [
            SiteABrokerHandler,
            SiteBBrokerHandler,
        ]

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=headless)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = await context.new_page()

            for handler_cls in handlers_to_run:
                handler = handler_cls(page, user_data)
                await handler.process()

            await browser.close()
            logging.info("==> Hoàn tất toàn bộ quy trình!")


if __name__ == "__main__":
    app = OptOutApp()
    app.mainloop()