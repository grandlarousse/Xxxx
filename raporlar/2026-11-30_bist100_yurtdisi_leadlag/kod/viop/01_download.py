"""VİOP günlük bülten indirici (önceki çalışmadan uyarlandı). Ham: $DATA/viop/viop_YYYYMMDD.csv (windows-1254).
Nazik: işçi başına istekler arası >=0,3 sn, en çok 4 eşzamanlı; dosya varsa atla; 404 (tatil) -> _status.json, tekrar denenmez.
Kullanım: python3 -I 01_download.py"""
import os, time, json, datetime as dt, subprocess, threading
from concurrent.futures import ThreadPoolExecutor
DATA = "/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data"
D = f"{DATA}/viop"; os.makedirs(D, exist_ok=True)
ST = f"{D}/_status.json"
status = json.load(open(ST)) if os.path.exists(ST) else {}
lock = threading.Lock(); cnt = {"ok": 0, "bad": 0}
def days(a, b):
    d = a
    while d <= b:
        if d.weekday() < 5: yield d
        d += dt.timedelta(days=1)
def get(d):
    k = d.strftime("%Y%m%d"); fn = f"{D}/viop_{k}.csv"
    if os.path.exists(fn) or status.get(k) == 404: return
    url = f"https://www.borsaistanbul.com/data/vadeli/viop_{k}.csv"
    code = None
    for att in range(3):
        r = subprocess.run(["curl", "-sS", "-o", fn + ".part", "-w", "%{http_code}", "--max-time", "60", url], capture_output=True, text=True)
        try: code = int(r.stdout.strip() or 0)
        except ValueError: code = -1
        if code in (200, 404): break
        time.sleep(2)
    with lock:
        if code == 200 and os.path.getsize(fn + ".part") > 20000:
            os.rename(fn + ".part", fn); cnt["ok"] += 1; status[k] = 200
        else:
            if os.path.exists(fn + ".part"): os.remove(fn + ".part")
            status[k] = code; cnt["bad"] += 1
        if (cnt["ok"] + cnt["bad"]) % 100 == 0:
            json.dump(status, open(ST, "w")); print(k, cnt, flush=True)
    time.sleep(0.3)
dl = sorted(days(dt.date(2017, 3, 1), dt.date(2026, 11, 27)), reverse=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(get, dl))
json.dump(status, open(ST, "w")); print("DONE", cnt, flush=True)
