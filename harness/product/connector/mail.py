"""Tells a person by email that their video is ready.  Sent from their own address to themselves, signed in with an
"app password" they make at their mail company (their normal password is never asked for).  Kept on this computer only,
locked to their Windows account.  Nothing else is sent anywhere."""
import base64, ctypes, os, re, smtplib, ssl
from ctypes import wintypes
from email.message import EmailMessage
# address ending -> (server, port, where the app password is made).  Outlook and Hotmail stopped letting programs sign in this way.
GOOGLE = ("smtp.gmail.com", 465, "https://myaccount.google.com/apppasswords")
APPLE = ("smtp.mail.me.com", 587, "https://account.apple.com")
YAHOO = ("smtp.mail.yahoo.com", 465, "https://login.yahoo.com/account/security")
HOSTS = {"gmail.com": GOOGLE, "googlemail.com": GOOGLE, "icloud.com": APPLE, "me.com": APPLE, "mac.com": APPLE, "yahoo.com": YAHOO, "yahoo.es": YAHOO}
BIG = 18_000_000   # a bigger film is not attached: mail companies refuse about 25 MB, and sending it adds a third

def host(address):   # one plain address and nothing else: no second receiver, no letters a mail server cannot take
    a = str(address).strip(); return HOSTS.get(a.lower().rpartition("@")[2]) if re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+", a) else None

class _Blob(ctypes.Structure): _fields_ = [("n", wintypes.DWORD), ("p", ctypes.c_void_p)]
def _windows(f, data):   # Windows' own safe: only this Windows account can open it again
    keep = ctypes.create_string_buffer(data, len(data)); a = _Blob(len(data), ctypes.cast(keep, ctypes.c_void_p)); b = _Blob()
    if not f(ctypes.byref(a), None, None, None, None, 1, ctypes.byref(b)): raise OSError("Windows could not lock it")
    try: return ctypes.string_at(b.p, b.n)
    finally: ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(b.p))
def lock(text): return base64.b64encode(_windows(ctypes.windll.crypt32.CryptProtectData, text.encode("utf-8"))).decode()
def unlock(secret): return _windows(ctypes.windll.crypt32.CryptUnprotectData, base64.b64decode(secret)).decode("utf-8")

def send(to, password, subject, text, film=None, dry=None):
    """dry: a file to write the letter into instead of sending it (tests)."""
    m = EmailMessage(); m["From"] = m["To"] = to; m["Subject"] = " ".join(subject.split())[:150]; m.set_content(text)
    if film and os.path.isfile(film) and os.path.getsize(film) <= BIG:
        with open(film, "rb") as f: m.add_attachment(f.read(), maintype="video", subtype="mp4", filename=os.path.basename(film))
    if dry:
        with open(dry, "wb") as f: f.write(bytes(m))
        return
    server, port, _ = host(to); c = ssl.create_default_context()
    with (smtplib.SMTP_SSL(server, port, context=c, timeout=60) if port == 465 else smtplib.SMTP(server, port, timeout=60)) as s:
        if port != 465: s.starttls(context=c)
        s.login(to, password); s.send_message(m)
