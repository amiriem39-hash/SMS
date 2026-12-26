import json
import os
import ssl
import time
import urllib.request
import urllib.parse
import urllib.error

from jnius import autoclass

PythonService = autoclass("org.kivy.android.PythonService")
Uri = autoclass("android.net.Uri")

INBOX_URI = Uri.parse("content://sms/inbox")
SENT_URI = Uri.parse("content://sms/sent")

SSL_CTX = ssl._create_unverified_context()

RELAY_URL = "https://spring-mouse-63a6.amiriem39-d26.workers.dev/ingest"
RELAY_SECRET = "2c16706144abeea5476941e3772c09b3c3c05bb12a167b90"


def get_log_path():
    try:
        ctx = PythonService.mService
        ext_dir = ctx.getExternalFilesDir(None)
        if ext_dir is not None:
            return ext_dir.getAbsolutePath() + "/sms_forwarder_log.txt"
    except Exception:
        pass
    return "sms_forwarder_log.txt"


LOG_PATH = get_log_path()


def log(msg):
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} - {msg}\n")
    except Exception:
        pass


log(f"service process started, log path = {LOG_PATH}")


def get_resolver():
    return PythonService.mService.getContentResolver()


def get_device_info():
    try:
        Build = autoclass("android.os.Build")
        Settings_Secure = autoclass("android.provider.Settings$Secure")
        android_id = Settings_Secure.getString(get_resolver(), Settings_Secure.ANDROID_ID)
        device_id = (android_id or "unknown")[:8]
        device_name = f"{Build.MANUFACTURER} {Build.MODEL}"
        return device_id, device_name
    except Exception as e:
        log(f"get_device_info error: {e}")
        return "unknown", "Unknown device"


DEVICE_ID, DEVICE_NAME = get_device_info()
log(f"device_id={DEVICE_ID} device_name={DEVICE_NAME}")


def send_to_backend(direction, address, body, ts):
    payload = json.dumps({
        "device_id": DEVICE_ID,
        "device_name": DEVICE_NAME,
        "direction": direction,
        "address": address,
        "body": body,
        "ts": ts,
    }).encode("utf-8")
    req = urllib.request.Request(
        RELAY_URL,
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "X-Relay-Secret": RELAY_SECRET,
            "User-Agent": (
                "Mozilla/5.0 (Linux; Android 13; Mobile) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
            ),
        },
    )
    try:
        resp = urllib.request.urlopen(req, timeout=20, context=SSL_CTX)
        log(f"send_to_backend OK status={resp.status} dir={direction}")
    except urllib.error.HTTPError as e:
        try:
            body_err = e.read().decode("utf-8", errors="replace")
        except Exception:
            body_err = "<could not read body>"
        log(f"send_to_backend HTTPError: {e.code} body={body_err}")
    except Exception as e:
        log(f"send_to_backend error: {type(e).__name__}: {e}")


def get_last_id(uri):
    resolver = get_resolver()
    cursor = resolver.query(uri, None, None, None, "date DESC")
    last_id = 0
    try:
        if cursor is not None and cursor.moveToFirst():
            idx = cursor.getColumnIndex("_id")
            last_id = cursor.getLong(idx)
    finally:
        if cursor is not None:
            cursor.close()
    return last_id


def check_new(uri, last_id):
    resolver = get_resolver()
    cursor = resolver.query(uri, None, None, None, "date DESC")
    new_messages = []
    new_last_id = last_id
    try:
        if cursor is not None and cursor.moveToFirst():
            while True:
                idx_id = cursor.getColumnIndex("_id")
                idx_addr = cursor.getColumnIndex("address")
                idx_body = cursor.getColumnIndex("body")
                idx_date = cursor.getColumnIndex("date")
                msg_id = cursor.getLong(idx_id)
                if msg_id <= last_id:
                    break
                address = cursor.getString(idx_addr)
                body = cursor.getString(idx_body)
                ts = cursor.getLong(idx_date)
                new_messages.append((msg_id, address, body, ts))
                if msg_id > new_last_id:
                    new_last_id = msg_id
                if not cursor.moveToNext():
                    break
    finally:
        if cursor is not None:
            cursor.close()
    new_messages.reverse()
    return new_messages, new_last_id


def main():
    log("main() called")
    inbox_last_id = None
    sent_last_id = None
    try:
        inbox_last_id = get_last_id(INBOX_URI)
        sent_last_id = get_last_id(SENT_URI)
        log(f"starting inbox_last_id={inbox_last_id} sent_last_id={sent_last_id}")
        send_to_backend("system", "system", "✅ سرویس دریافت پیامک فعال شد.", int(time.time() * 1000))
    except Exception as e:
        log(f"startup error: {type(e).__name__}: {e}")

    while True:
        try:
            if inbox_last_id is None:
                inbox_last_id = get_last_id(INBOX_URI)
            else:
                new_messages, inbox_last_id = check_new(INBOX_URI, inbox_last_id)
                for msg_id, address, body, ts in new_messages:
                    send_to_backend("received", address, body, ts)

            if sent_last_id is None:
                sent_last_id = get_last_id(SENT_URI)
            else:
                new_sent, sent_last_id = check_new(SENT_URI, sent_last_id)
                for msg_id, address, body, ts in new_sent:
                    send_to_backend("sent", address, body, ts)
        except Exception as e:
            log(f"poll error: {type(e).__name__}: {e}")
        time.sleep(5)


if __name__ == "__main__":
    main()
