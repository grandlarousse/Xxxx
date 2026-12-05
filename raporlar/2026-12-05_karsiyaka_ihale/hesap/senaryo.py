"""Karşıyaka 2026/15 Satış: 2. ihalede alıp satma senaryoları.
Tüm tutarlar TL. Kaynak ve varsayımlar RAPOR.md'de. Çalıştır: python3 senaryo.py
"""
import itertools, json, sys

P = dict(
    alim_kalici=0.01 + 0.00569 + 0.02,   # KDV %1 + damga binde 5,69 + alıcı tapu harcı %2
    alim_sabit=2_300 + 10_000,           # döner sermaye + teslim/tebligat (tahmin)
    dogalgaz=100_000,                    # kombi + iç tesisat + güvence (tahmin, doğrulanmadı)
    tadilat=150_000,                     # boya ve küçük işler (tahmin; iç durum bilinmiyor)
    tutma_aylik=3_000,                   # aidat + elektrik/su + emlak vergisi (tahmin)
    satis_maliyet=0.02 + 0.024,          # satıcı tapu harcı %2 + komisyon %2 + KDV
    dak_istisna=150_000,                 # 2026 değer artış kazancı istisnası
    ufe_yillik=0.28,                     # Yİ-ÜFE yıllık, Kasım 2026 (TÜİK)
    mevduat_net=0.32,                    # 3 aya kadar TL mevduat %42,6 brüt, stopaj %17,5 → %35 net; faiz indirimi beklentisiyle ortalama %32
)
TARIFE = [(190_000, .15), (400_000, .20), (1_000_000, .27), (5_300_000, .35), (float('inf'), .40)]

def gelir_vergisi(m):
    v, alt = 0.0, 0
    for ust, o in TARIFE:
        if m <= alt: break
        v += (min(m, ust) - alt) * o; alt = ust
    return v

def hesap(B, V, g, ay, tadilat=None, p=P):
    tadilat = p['tadilat'] if tadilat is None else tadilat
    alim = B * (1 + p['alim_kalici']) + p['alim_sabit']
    nakit = alim + p['dogalgaz'] + tadilat + p['tutma_aylik'] * ay
    S = V * (1 + g) ** (ay / 12)
    satis_gid = S * p['satis_maliyet']
    # endeksleme: tescilden satıştan önceki aya kadar ~ (ay-2) ay; ÜFE artışı >= %10 ise
    ufe = (1 + p['ufe_yillik']) ** (max(ay - 2, 0) / 12) - 1
    maliyet_vergi = alim * (1 + ufe) if ufe >= 0.10 else alim
    matrah = max(0.0, S - satis_gid - maliyet_vergi - p['dak_istisna'])
    vergi = gelir_vergisi(matrah)
    net_kar = S - satis_gid - vergi - nakit
    mevduat = nakit * ((1 + p['mevduat_net']) ** (ay / 12) - 1)
    return dict(B=B, V=V, g=g, ay=ay, S=round(S), nakit=round(nakit), vergi=round(vergi),
                net_kar=round(net_kar), getiri=net_kar / nakit, mevduat=round(mevduat),
                fazla=round(net_kar - mevduat))

def max_teklif(V, g, ay, hedef_fazla_oran, tadilat=None):
    """Mevduatın üstünde, nakdin hedef_fazla_oran'ı kadar fazla getiri bırakan en yüksek teklif."""
    lo, hi = 3_250_000, 7_000_000
    for _ in range(60):
        mid = (lo + hi) / 2
        r = hesap(mid, V, g, ay, tadilat)
        if r['fazla'] >= hedef_fazla_oran * r['nakit']: lo = mid
        else: hi = mid
    return round(lo, -4)

if __name__ == '__main__':
    if len(sys.argv) > 1: P.update(json.loads(sys.argv[1]))
    hesap.__defaults__ = (None, P)
    tekl = [3_250_000, 3_500_000, 3_750_000, 4_000_000, 4_250_000, 4_500_000, 5_000_000]
    # orta: doğalgaz bağlanmış değer 5,4 M, yıllık %12 nominal artış, 9 ay
    # stres: 4,8 M, artış yok, 15 ay, tadilat 500 bin + hukuk gideri 75 bin
    # fesih: orta varsayımlar, ama fesih davası istinaf/temyizle 12 ay uzar (toplam 21 ay)
    SEN = {'stres': (4_800_000, 0.00, 15, 575_000), 'orta': (5_400_000, 0.12, 9, None),
           'fesih': (5_400_000, 0.12, 21, None), 'iyi': (5_800_000, 0.15, 7, None)}
    print('Parametreler:', P)
    print('\n| Teklif | Senaryo | Satış | Toplam nakit | Vergi | Net kâr | Getiri | Mevduat getirisi | Mevduatın üstü |')
    print('|---|---|---|---|---|---|---|---|---|')
    for B in tekl:
        for ad, (V, g, ay, td) in SEN.items():
            r = hesap(B, V, g, ay, td)
            print(f"| {B/1e6:.2f} M | {ad} ({ay} ay) | {r['S']/1e6:.2f} M | {r['nakit']/1e6:.2f} M | {r['vergi']/1e3:.0f} b | "
                  f"{r['net_kar']/1e6:.2f} M | %{r['getiri']*100:.0f} | {r['mevduat']/1e6:.2f} M | {r['fazla']/1e6:+.2f} M |")
    def tavan(f):
        lo, hi = 3_000_000, 7_000_000
        for _ in range(60):
            mid = (lo + hi) / 2
            if f(mid) >= 0: lo = mid
            else: hi = mid
        return round(lo, -4) / 1e6
    o, fe, st, iy = SEN['orta'], SEN['fesih'], SEN['stres'], SEN['iyi']
    print('\nTavanlar:')
    print('  orta, mevduatla başa baş          :', tavan(lambda b: hesap(b, *o)['fazla']))
    print('  orta, mevduat + nakdin %10u       :', tavan(lambda b: hesap(b, *o)['fazla'] - .10 * hesap(b, *o)['nakit']))
    print('  beklenen (%75 orta + %25 fesih)   :', tavan(lambda b: .75 * hesap(b, *o)['fazla'] + .25 * hesap(b, *fe)['fazla']))
    print('  stres, nominal zarar yok          :', tavan(lambda b: hesap(b, *st)['net_kar']))
    print('  iyi, mevduatla başa baş           :', tavan(lambda b: hesap(b, *iy)['fazla']))
