import json
import os
import time
import urllib.request
import urllib.parse

from jnius import autoclass, PythonJavaClass, java_method

CONFIG_PATH = "config.json"

PythonActivity = autoclass("org.kivy.android.PythonActivity")
Context = autoclass("android.content.Context")
IntentFilter = autoclass("android.content.IntentFilter")
BroadcastReceiver = autoclass("android.content.BroadcastReceiver")
Telephony = autoclass("android.provider.Telephony")


def load_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"BOT_TOKEN": "", "CHAT_ID": ""}


def send_to_telegram(text):
    cfg = load_config()
    token = cfg.get("BOT_TOKEN")
    chat_id = cfg.get("CHAT_ID")
    if not token or not chat_id:
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
    try:
        urllib.request.urlopen(url, data=data, timeout=15)
    except Exception:
        pass


class SmsReceiver(PythonJavaClass):
    __javainterfaces__ = ["android/content/BroadcastReceiver"]
    __javacontext__ = "app"

    @java_method("(Landroid/content/Context;Landroid/content/Intent;)V")
    def onReceive(self, context, intent):
        try:
            SmsMessage = autoclass("android.telephony.SmsMessage")
            bundle = intent.getExtras()
            if bundle is None:
                return
            pdus = bundle.get("pdus")
            full_body = ""
            sender = ""
            for pdu in pdus:
                fmt = bundle.getString("format")
                if fmt:
                    sms = SmsMessage.createFromPdu(pdu, fmt)
                else:
                    sms = SmsMessage.createFromPdu(pdu)
                sender = sms.getOriginatingAddress()
                full_body += sms.getMessageBody()
            text = f"📩 پیامک جدید از {sender}:\n{full_body}"
            send_to_telegram(text)
        except Exception as e:
            send_to_telegram(f"خطا در دریافت پیامک: {e}")


def main():
    receiver = SmsReceiver()
    intent_filter = IntentFilter()
    intent_filter.addAction("android.provider.Telephony.SMS_RECEIVED")
    context = PythonActivity.mActivity
    context.registerReceiver(receiver, intent_filter)

    send_to_telegram("✅ سرویس دریافت پیامک فعال شد.")

    while True:
        time.sleep(5)


if __name__ == "__main__":
    main()
