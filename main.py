import os
from kivy.app import App
from kivy.core.text import LabelBase
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button

FONT_PATH = "Vazirmatn-Regular.ttf"

if os.path.exists(FONT_PATH):
    LabelBase.register(name="Vazir", fn_regular=FONT_PATH)
    FONT_NAME = "Vazir"
else:
    FONT_NAME = None

SERVICE_CLASS = "org.amiriem.smsforwarder.ServiceSmsservice"


class SmsForwarderApp(App):
    def build(self):
        self.root_layout = BoxLayout(orientation="vertical", padding=40, spacing=20)

        welcome = Label(
            text="به برنامه مدیریت پیامک خوش آمدید",
            font_name=FONT_NAME,
            font_size="22sp",
            halign="center",
            valign="middle",
        )
        welcome.bind(size=welcome.setter("text_size"))
        self.root_layout.add_widget(welcome)

        self.status = Label(
            text="برای شروع، دکمه زیر را بزنید",
            font_name=FONT_NAME,
            halign="center",
            valign="middle",
        )
        self.status.bind(size=self.status.setter("text_size"))
        self.root_layout.add_widget(self.status)

        start_btn = Button(text="شروع سرویس", size_hint=(1, 0.3), font_name=FONT_NAME)
        start_btn.bind(on_press=self.start_service)
        self.root_layout.add_widget(start_btn)

        return self.root_layout

    def start_service(self, instance):
        self.request_permissions()
        try:
            from jnius import autoclass
            service = autoclass(SERVICE_CLASS)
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
                Permission.SEND_SMS,
                Permission.INTERNET,
                Permission.FOREGROUND_SERVICE,
            ])
        except Exception:
            pass


if __name__ == "__main__":
    SmsForwarderApp().run()
