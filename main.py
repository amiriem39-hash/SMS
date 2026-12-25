import json
import os
from kivy.app import App
from kivy.core.text import LabelBase
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button

CONFIG_PATH = "config.json"
FONT_PATH = "Vazirmatn-Regular.ttf"

if os.path.exists(FONT_PATH):
    LabelBase.register(name="Vazir", fn_regular=FONT_PATH)
    FONT_NAME = "Vazir"
else:
    FONT_NAME = None


def load_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "BOT_TOKEN": "",
        "CHAT_ID": "",
        "WORKER_URL": "https://spring-mouse-63a6.amiriem39-d26.workers.dev/",
    }


def save_config(data):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)


class SmsForwarderApp(App):
    def build(self):
        cfg = load_config()
        self.root_layout = BoxLayout(orientation="vertical", padding=20, spacing=10)

        self.root_layout.add_widget(Label(text="توکن ربات تلگرام:", font_name=FONT_NAME))
        self.token_input = TextInput(text=cfg.get("BOT_TOKEN", ""), multiline=False, font_name=FONT_NAME)
        self.root_layout.add_widget(self.token_input)

        self.root_layout.add_widget(Label(text="Chat ID شما:", font_name=FONT_NAME))
        self.chat_input = TextInput(text=cfg.get("CHAT_ID", ""), multiline=False, font_name=FONT_NAME)
        self.root_layout.add_widget(self.chat_input)

        self.root_layout.add_widget(Label(text="آدرس Worker کلودفلر:", font_name=FONT_NAME))
        self.worker_input = TextInput(text=cfg.get("WORKER_URL", ""), multiline=False, font_name=FONT_NAME)
        self.root_layout.add_widget(self.worker_input)

        self.status = Label(
            text="برای شروع، ذخیره و شروع سرویس را بزنید",
            font_name=FONT_NAME,
            halign="center",
            valign="middle",
        )
        self.status.bind(size=self.status.setter("text_size"))
        self.root_layout.add_widget(self.status)

        start_btn = Button(text="ذخیره و شروع سرویس", size_hint=(1, 0.3), font_name=FONT_NAME)
        start_btn.bind(on_press=self.start_service)
        self.root_layout.add_widget(start_btn)

        return self.root_layout

    def start_service(self, instance):
        save_config({
            "BOT_TOKEN": self.token_input.text.strip(),
            "CHAT_ID": self.chat_input.text.strip(),
            "WORKER_URL": self.worker_input.text.strip(),
        })
        self.request_permissions()
        try:
            from jnius import autoclass
            service = autoclass("org.test.smsforwarder.ServiceSmsservice")
            mActivity = autoclass("org.kivy.android.PythonActivity").mActivity
            argument = ""
            service.start(mActivity, argument)
            self.status.text = "سرویس شروع شد. اپ را می‌توانید ببندید."
        except Exception as e:
            self.status.text = f"خطا: {type(e).__name__}: {e}"

    def request_permissions(self):
        try:
            from android.permissions import request_permissions, Permission
            request_permissions([
                Permission.RECEIVE_SMS,
                Permission.READ_SMS,
                Permission.INTERNET,
                Permission.FOREGROUND_SERVICE,
            ])
        except Exception:
            pass


if __name__ == "__main__":
    SmsForwarderApp().run()
