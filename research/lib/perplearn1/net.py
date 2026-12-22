# ruff: noqa
import re, threading, time, urllib.parse, requests

S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
WEB = "https://data.binance.vision/"
tl = threading.local()


def ses():
    if not hasattr(tl, "s"):
        tl.s = requests.Session()
    return tl.s


def get(url, tries=6):
    for a in range(tries):
        try:
            r = ses().get(url, timeout=30)
            if r.status_code == 200:
                return r.content
            if r.status_code == 404:
                return None
        except Exception:
            tl.__dict__.pop("s", None)
        time.sleep(1.5**a)
    raise RuntimeError("fail " + url)


def ls(prefix, marker=""):
    out = []
    while True:
        t = get(
            f"{S3}?delimiter=/&prefix={urllib.parse.quote(prefix)}&marker={urllib.parse.quote(marker)}"
        ).decode()
        ks = re.findall(r"<Key>([^<]*)</Key>", t)
        ps = re.findall(r"<CommonPrefixes><Prefix>([^<]*)", t)
        out += ps + ks
        if "<IsTruncated>true" not in t:
            return [k for k in out if not k.endswith(".CHECKSUM")]
        m = re.search(r"<NextMarker>([^<]*)", t)
        marker = m.group(1) if m else ks[-1]
