"""README biçim denetimi (100 puan). İçeriğin doğruluğunu garanti ETMEZ."""
import re

from ayarlar import CIKTI

BASLIKLAR = ["Proje Açıklaması", "Kullanılan Teknolojiler", "Kurulum", "Kullanım",
             "Dosya Yapısı", "Sınıf ve Metotlar", "Hata ve Sınır Durumları",
             "Geliştirme Önerileri"]
KOD_BLOGU = re.compile(r"^```[^\n]*\n(.*?)^```[ \t]*$", re.M | re.S)
TABLO = re.compile(r"^\|.+\|[ \t]*\n\|(?:[ \t]*:?-{3,}:?[ \t]*\|)+[ \t]*\n\|.+\|", re.M)


def kalite_kontrol_et(metin: str):
    """(puan, eksikler, uyarilar) döndürür."""
    if not metin.strip():
        return 0, ["Belge boş"], []
    duz = KOD_BLOGU.sub("", metin)  # kod içindeki # satırları başlık sayılmasın
    puan, eksikler, konumlar = 0, [], []
    for baslik in BASLIKLAR:
        m = re.search(rf"^#{{1,3}}[ \t]+(?:\d+[.)][ \t]*)?{baslik}[ \t]*$", duz, re.M)
        if m:
            puan += 10
            konumlar.append(m.start())
        else:
            eksikler.append(f"Başlık: {baslik}")
    if TABLO.search(duz):
        puan += 10
    else:
        eksikler.append("Geçerli Markdown tablosu")
    if any(k.strip() for k in KOD_BLOGU.findall(metin)):
        puan += 10
    else:
        eksikler.append("Boş olmayan çitli kod bloğu (kullanım örneği)")
    uyarilar = [] if konumlar == sorted(konumlar) else ["Başlık sırası yanlış"]
    return puan, eksikler, uyarilar


def rapor_yaz(ilk, son, eksikler, yeniden):
    CIKTI.mkdir(exist_ok=True)
    (CIKTI / "kalite_raporu.txt").write_text(
        f"İlk puan: {ilk[0]}/100\nSon puan: {son[0]}/100\n"
        f"İlk eksikler: {', '.join(ilk[1]) or 'Yok'}\n"
        f"Kalan eksikler: {', '.join(eksikler) or 'Yok'}\n"
        f"Uyarılar: {', '.join(son[2]) or 'Yok'}\n"
        f"Yeniden üretim: {yeniden}\n", encoding="utf-8")
