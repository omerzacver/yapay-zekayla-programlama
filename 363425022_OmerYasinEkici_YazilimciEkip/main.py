"""Yapay Zekâ Destekli Akıllı Kod Dokümantasyon Sistemi."""
import time
from pathlib import Path

from analiz import ApiHatasi, kod_analiz_et, readme_uret
from ayarlar import CIKTI
from dosya import belge_adi, dil_belirle, dosya_kaydet, dosyalari_tara, kaynak_dosya_oku
from gecmis import gecmis_goster, islem_kaydet
from kalite import kalite_kontrol_et, rapor_yaz

README_YOLU = CIKTI / "README.md"


def menu_goster():
    print("\n1 - Tek kaynak dosyadan dokümantasyon üret\n2 - Klasördeki kaynak dosyaları analiz et\n"
          "3 - Son oluşturulan belgeyi doğrula\n4 - İşlem geçmişini görüntüle\n0 - Çıkış")


def yol_al(mesaj):
    girdi = input(mesaj).strip().strip("\"'")
    return Path(girdi).expanduser().resolve() if girdi else None


def kapsam_ekle(metin, kapsam_disi):
    if not kapsam_disi:
        return metin
    ek = "### Kapsam Dışı Dosyalar\n" + "".join(f"- `{a}`: {n}\n" for a, n in kapsam_disi) + "\n"
    i = metin.find("## 6.")
    return metin[:i] + ek + metin[i:] if i >= 0 else f"{metin}\n{ek}"


def iyilestir(taslak, kaynak, kapsam_disi=()):
    """Puan < 100 ise en fazla bir kez yeniden üretir, kaydeder ve raporlar."""
    ilk = son = kalite_kontrol_et(taslak)
    metin, durum = taslak, "Gerekmedi"
    if ilk[0] < 100:
        print(f"İlk puan {ilk[0]}/100. Eksikler: {', '.join(ilk[1])}. Yeniden üretiliyor...")
        try:
            yeni = kapsam_ekle(readme_uret(kaynak, ilk[1], taslak), kapsam_disi)
            puan = kalite_kontrol_et(yeni)
            durum = "Yapıldı, eski taslak korundu (puan daha düşük)"
            if puan[0] >= ilk[0]:
                metin, son, durum = yeni, puan, "Yapıldı (1 kez)"
        except ApiHatasi as e:
            print(f"[HATA] {e}")
            durum = "Denendi, başarısız"
    dosya_kaydet(README_YOLU, metin)
    rapor_yaz(ilk, son, son[1], durum)
    print(f"[OK] README.md oluşturuldu. Kalite: {son[0]}/100")


def isle(dosyalar, kok, klasor_modu):
    hazir, atlanan, basarisiz, analizler = [], [], [], []
    for yol in dosyalar:
        ad = yol.relative_to(kok).as_posix()
        bilgi, neden = kaynak_dosya_oku(yol)
        if neden:
            print(f"[ATLANDI] {ad} | {neden}")
            atlanan.append((ad, neden))
            islem_kaydet(ad, dil_belirle(yol) or "-", "ATLANDI")
        else:
            print(f"[OK] {ad} | {bilgi['dil']} | {bilgi['satir']} satır | {bilgi['karakter']} karakter")
            hazir.append((ad, bilgi))
    onay = hazir and input("Bu dosyalar API'ye gönderilsin mi? (e/h): ").strip().lower() == "e"
    if hazir and not onay:
        print("Gönderim iptal edildi.")
        return
    kullanilan = set()
    for ad, b in hazir:
        bas = time.perf_counter()
        belge = belge_adi(ad, kullanilan)
        try:
            analiz = kod_analiz_et(ad, b["dil"], b["kod"])
            if klasor_modu:
                dosya_kaydet(CIKTI / "docs" / belge, f"# {ad}\n\n{analiz}")
                analizler.append(f"## Dosya: {ad} ({b['dil']})\n{analiz}")
            else:
                analizler.append(f"Dosya: {ad} ({b['dil']})\n<kod>\n{b['kod']}\n</kod>\nAnaliz:\n{analiz}")
            durum = "BASARILI"
        except (ApiHatasi, OSError, ValueError) as e:
            print(f"[HATA] {ad}: {e}")
            basarisiz.append((ad, "Analiz/yazma başarısız"))
            durum = "BASARISIZ"
        islem_kaydet(ad, b["dil"], durum, time.perf_counter() - bas)
    if analizler:
        bas = time.perf_counter()
        kaynak = "\n\n".join(analizler)
        kapsam = atlanan + basarisiz if klasor_modu else []
        try:
            iyilestir(kapsam_ekle(readme_uret(kaynak), kapsam), kaynak, kapsam)
            durum = "BASARILI"
        except (ApiHatasi, OSError, ValueError) as e:
            print(f"[HATA] README üretilemedi: {e}")
            durum = "BASARISIZ"
        islem_kaydet("README.md", "Markdown", durum, time.perf_counter() - bas)
    print(f"Sonuç: {len(analizler)} başarılı, {len(atlanan)} atlanan, {len(basarisiz)} başarısız")


def dogrula():
    yol = yol_al(f"Belge yolu (boş: {README_YOLU}): ") or README_YOLU
    metin = yol.read_text(encoding="utf-8")
    puan, eksikler, uyarilar = kalite_kontrol_et(metin)
    print(f"Kalite: {puan}/100 | Eksikler: {', '.join(eksikler) or 'Yok'} | "
          f"Uyarılar: {', '.join(uyarilar) or 'Yok'}")
    if puan < 100 and input("Yeniden üretilip output/README.md'ye yazılsın mı? (e/h): ").lower() == "e":
        iyilestir(metin, metin)
    else:
        ilk = (puan, eksikler, uyarilar)
        rapor_yaz(ilk, ilk, eksikler, "Yapılmadı")


def main():
    while True:
        try:
            menu_goster()
            secim = input("Seçim: ").strip()
            if secim == "0":
                break
            if secim in ("1", "2"):
                klasor = secim == "2"
                yol = yol_al("Klasör yolu: " if klasor else "Dosya yolu: ")
                if not yol or not (yol.is_dir() if klasor else yol.is_file()):
                    print("[HATA] Yol bulunamadı veya türü yanlış.")
                    islem_kaydet(str(yol.name if yol else "-"), "-", "BASARISIZ")
                    continue
                isle(dosyalari_tara(yol) if klasor else [yol], yol if klasor else yol.parent, klasor)
            elif secim == "3":
                dogrula()
            elif secim == "4":
                gecmis_goster()
            else:
                print("Geçersiz seçim. 0-4 arasında bir sayı girin.")
        except (KeyboardInterrupt, EOFError):
            break
        except (OSError, UnicodeError, ValueError) as e:
            print(f"[HATA] Dosya işlemi başarısız ({type(e).__name__}).")


if __name__ == "__main__":
    main()
