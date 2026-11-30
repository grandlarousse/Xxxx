"""VİOP F_XU030 akşam seansı fiyatlarını İş Yatırım'dan biriktirir (ileriye dönük toplama).

Neden: BIST bülteni akşam seansını (19:00–23:00 TSİ = 16:00–20:00 UTC) içermez; İş Yatırım ChartData
IndexHistoricalAll (period=60) yalnız YAŞAYAN sözleşmelerin saatlik son fiyatını verir, vadesi geçen sözleşme boş döner.
Her gün (ör. 23:30 TSİ'den sonra) çalıştırılırsa geçmiş kaybolmadan birikir.

Kullanım:  python3 -I aksam_topla.py [CSV_YOLU] [--gun 10] [--period 60]
  - Yaşayan sözleşmeleri kendisi bulur: önümüzdeki 14 ayın F_XU030AAYY kodlarını dener, boş dönenleri atlar.
  - Son --gun günü çeker, CSV'ye ekler, (kod, ts_utc) tekrarlarını atar.
CSV sütunları: kod, ts_utc (bar BAŞLANGICI, UTC), px (bar içindeki son işlem fiyatı), alindi_utc.
  Akşam barları: ts_utc saat 16–19 (19:00–23:00 TSİ). Gün sonu akşam fiyatı = saat 19 barının px'i.
  UYARI: px son işlem fiyatıdır; o saatte işlem yoksa önceki fiyat tekrarlanabilir (bayat). Analizde px'in
  önceki bara göre değişip değişmediğini kontrol edin (b3_r3_aksam.py 'taze' tanımı).
İstekler arası >= 1 sn beklenir. Yalnız kamuya açık grafik uç noktası kullanılır; kimlik bilgisi gerekmez.
"""
import os, sys, time, argparse, datetime as dt
import pandas as pd, requests

U = "https://www.isyatirim.com.tr/_layouts/15/Isyatirim.Website/Common/ChartData.aspx/IndexHistoricalAll"
VARSAYILAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aksam_fiyatlari.csv")


def cek(kod, period, bas, bit, oturum):
    """Tek sözleşme, [bas, bit] UTC; boş/başarısız -> boş DataFrame."""
    p = {"period": period, "from": bas.strftime("%Y%m%d%H%M%S"), "to": bit.strftime("%Y%m%d%H%M%S"), "endeks": kod}
    for deneme in range(2):
        try:
            r = oturum.get(U, params=p, timeout=60)
            if r.status_code == 200 and r.text.strip():
                d = r.json().get("data") or []
                if d:
                    return pd.DataFrame({"kod": kod, "ts_utc": pd.to_datetime([x[0] for x in d], unit="ms"),
                                         "px": [float(x[1]) for x in d]})
        except Exception:
            pass
        time.sleep(1.5)
    return pd.DataFrame(columns=["kod", "ts_utc", "px"])


def adaylar(bugun, ay=14):
    """Önümüzdeki `ay` ayın sözleşme kodları (F_XU030AAYY). Yaşamayanlar boş döner."""
    out, y, m = [], bugun.year, bugun.month
    for _ in range(ay + 1):
        out.append(f"F_XU030{m:02d}{y % 100:02d}")
        m += 1
        if m == 13: m, y = 1, y + 1
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("csv", nargs="?", default=VARSAYILAN)
    a.add_argument("--gun", type=int, default=10, help="kaç gün geriye çekilsin")
    a.add_argument("--period", type=int, default=60, help="60=saatlik, 5=5 dk")
    a.add_argument("--bas", default=None, help="başlangıç tarihi YYYY-AA-GG (verilirse --gun yok sayılır)")
    a.add_argument("--kodlar", default=None, help="virgüllü kod listesi (verilmezse otomatik bulunur)")
    x = a.parse_args()
    simdi = pd.Timestamp.now("UTC").tz_localize(None)
    bas = pd.Timestamp(x.bas) if x.bas else (simdi - pd.Timedelta(days=x.gun)).normalize()
    s = requests.Session(); s.headers["User-Agent"] = "Mozilla/5.0 (X11; Linux x86_64)"
    kodlar = x.kodlar.split(",") if x.kodlar else adaylar(simdi)
    parca = []
    for k in kodlar:
        d = cek(k, x.period, bas, simdi + pd.Timedelta(hours=1), s)
        print(f"{k}: {len(d)} bar" + (f" {d.ts_utc.min()} .. {d.ts_utc.max()}" if len(d) else ""), flush=True)
        if len(d): parca.append(d)
        time.sleep(1.1)
    if not parca:
        print("Veri yok (hafta sonu/tatil ya da uç nokta değişti)."); return
    yeni = pd.concat(parca); yeni["alindi_utc"] = simdi.floor("s")
    if os.path.exists(x.csv):
        eski = pd.read_csv(x.csv, parse_dates=["ts_utc", "alindi_utc"])
        yeni = pd.concat([eski, yeni])
    # Aynı bar için en son alınan değer kalır (o an süren bar sonradan güncellenir).
    yeni = yeni.sort_values(["kod", "ts_utc", "alindi_utc"]).drop_duplicates(["kod", "ts_utc"], keep="last")
    os.makedirs(os.path.dirname(os.path.abspath(x.csv)), exist_ok=True)
    yeni.to_csv(x.csv, index=False)
    print(f"Yazıldı: {x.csv} ({len(yeni)} satır; akşam barı: {(yeni.ts_utc.dt.hour >= 16).sum()})")


if __name__ == "__main__":
    main()
