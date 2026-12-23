import json
import os
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button

CONFIG_PATH = "config.json"


def load_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"BOT_TOKEN": "9297130227:AAEpigML5zPb-HZSEXYdMVDr37FtfLTAxfw", "CHAT_ID": "9260122810"}


def save_config(data):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)


class SmsForwarderApp(App):
    def build(self):
        cfg = load_config()
        self.root_layout = BoxLayout(orientation="vertical", padding=20, spacing=10)

        self.root_layout.add_widget(Label(text="توکن ربات تلگرام:"))
        self.token_input = TextInput(text=cfg.get("BOT_TOKEN", ""), multiline=False)
        self.root_layout.add_widget(self.token_input)

        self.root_layout.add_widget(Label(text="Chat ID شما:"))
        self.chat_input = TextInput(text=cfg.get("CHAT_ID", ""), multiline=False)
        self.root_layout.add_widget(self.chat_input)

        self.status = Label(text="برای شروع، ذخیره و شروع سرویس را بزنید")
        self.root_layout.add_widget(self.status)

        start_btn = Button(text="ذخیره و شروع سرویس", size_hint=(1, 0.3))
        start_btn.bind(on_press=self.start_service)
        self.root_layout.add_widget(start_btn)

        return self.root_layout

    def start_service(self, instance):
        save_config({
            "BOT_TOKEN": self.token_input.text.strip(),
            "CHAT_ID": self.chat_input.text.strip(),
        })
        self.request_permissions()
        from android import AndroidService
        try:
            from jnius import autoclass
            service = autoclass("org.test.smsforwarder.ServiceSmsservice")
            mActivity = autoclass("org.kivy.android.PythonActivity").mActivity
            argument = ""
            service.start(mActivity, argument)
            self.status.text = "سرویس شروع شد. اپ را می‌توانید ببندید."
        except Exception as e:
            self.status.text = f"خطا در شروع سرویس: {e}"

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
