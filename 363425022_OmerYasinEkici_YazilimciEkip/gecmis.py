"""CSV işlem geçmişi. Hata mesajı veya anahtar kaydedilmez."""
import csv
from datetime import datetime

from ayarlar import LOG_DOSYASI

ALANLAR = ["zaman", "dosya", "dil", "durum", "sure_sn"]


def islem_kaydet(dosya, dil, durum, sure=0.0):
    try:
        LOG_DOSYASI.parent.mkdir(exist_ok=True)
        yeni = not LOG_DOSYASI.exists()
        with open(LOG_DOSYASI, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if yeni:
                w.writerow(ALANLAR)
            w.writerow([datetime.now().isoformat(timespec="seconds"), dosya, dil,
                        durum, f"{sure:.2f}"])
    except OSError:
        print("[UYARI] İşlem geçmişi yazılamadı.")


def gecmis_goster():
    try:
        with open(LOG_DOSYASI, newline="", encoding="utf-8") as f:
            kayitlar = list(csv.DictReader(f))
    except OSError:
        kayitlar = []
    if not kayitlar:
        print("Henüz kayıt yok.")
    for k in kayitlar[-5:]:
        print(f"{k['zaman']} | {k['dosya']} | {k['dil']} | {k['durum']} | {k['sure_sn']} sn")
