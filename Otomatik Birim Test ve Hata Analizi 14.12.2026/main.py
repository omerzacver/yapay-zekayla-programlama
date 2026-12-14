"""
YAPAY ZEKÂ DESTEKLİ OTOMATİK BİRİM TEST VE HATA ANALİZ SİSTEMİ
-------------------------------------------------------------
Hazırlayan : Ömer Yasin Ekici
Öğrenci No : 363425022

Akış: kaynak kod oku -> ast ile sözdizimi kontrolü -> AI ile unittest üret
      -> test_uretilen.py kaydet -> subprocess ile çalıştır -> sonucu analiz et
      -> başarısızlık varsa AI hata analizi -> rapor.txt (+ grafik)

API anahtarı koda yazılmaz; OPENAI_API_KEY ortam değişkeninden okunur.
"""

import ast
import os
import re
import subprocess
import sys
from datetime import datetime

# ----------------------------------------------------------------------------
# Sabitler
# ----------------------------------------------------------------------------
PROJE_KLASORU = os.path.dirname(os.path.abspath(__file__))
TEST_DOSYASI = os.path.join(PROJE_KLASORU, "test_uretilen.py")
RAPOR_DOSYASI = os.path.join(PROJE_KLASORU, "rapor.txt")
GRAFIK_DOSYASI = os.path.join(PROJE_KLASORU, "test_sonuc_grafigi.png")
VARSAYILAN_HEDEF = "hedef.py"
HARIC_DOSYALAR = {"main.py", "test_uretilen.py"}
MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
TEST_ZAMAN_ASIMI = 60  # saniye

# ----------------------------------------------------------------------------
# Renkli terminal çıktısı (Windows'ta ANSI kodlarını etkinleştir)
# ----------------------------------------------------------------------------
if os.name == "nt":
    os.system("")  # Windows 10+ konsolunda ANSI renklerini açar
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


class Renk:
    YESIL = "\033[92m"
    SARI = "\033[93m"
    KIRMIZI = "\033[91m"
    MOR = "\033[95m"
    MAVI = "\033[94m"
    CAMGOBEGI = "\033[96m"
    KALIN = "\033[1m"
    SIFIR = "\033[0m"


def ok(mesaj):
    print(f"{Renk.YESIL}[OK]{Renk.SIFIR} {mesaj}")


def uyari(mesaj):
    print(f"{Renk.SARI}[UYARI]{Renk.SIFIR} {mesaj}")


def hata(mesaj):
    print(f"{Renk.KIRMIZI}[HATA]{Renk.SIFIR} {mesaj}")


def ai_mesaj(mesaj):
    print(f"{Renk.MOR}[AI]{Renk.SIFIR} {mesaj}")


def bilgi(mesaj):
    print(f"{Renk.MAVI}[BİLGİ]{Renk.SIFIR} {mesaj}")


def asama(no, mesaj):
    print(f"{Renk.CAMGOBEGI}[AŞAMA {no}]{Renk.SIFIR} {mesaj}")


# ----------------------------------------------------------------------------
# Program durumu (aşamalar arası veri burada tutulur)
# ----------------------------------------------------------------------------
durum = {
    "hedef_dosya": VARSAYILAN_HEDEF,
    "kaynak_kod": None,
    "sozdizimi_gecerli": None,
    "sozdizimi_hatasi": None,
    "test_kodu": None,
    "test_kaydedildi": False,
    "test_ciktisi": None,
    "returncode": None,
    "analiz": None,
    "ai_analizi": None,
}


def durumu_sifirla_testler():
    """Hedef dosya değişince eski test/sonuç bilgilerini temizler."""
    for anahtar in ("kaynak_kod", "sozdizimi_gecerli", "sozdizimi_hatasi", "test_kodu",
                    "test_ciktisi", "returncode", "analiz", "ai_analizi"):
        durum[anahtar] = None
    durum["test_kaydedildi"] = False


# ----------------------------------------------------------------------------
# 1) Başlık / menü
# ----------------------------------------------------------------------------
def baslik_yaz():
    cizgi = "=" * 62
    print(f"\n{Renk.KALIN}{Renk.CAMGOBEGI}{cizgi}")
    print("   YAPAY ZEKÂ DESTEKLİ OTOMATİK BİRİM TEST VE HATA ANALİZ SİSTEMİ")
    print(f"{cizgi}{Renk.SIFIR}")
    print(f"   Hedef dosya : {Renk.KALIN}{durum['hedef_dosya']}{Renk.SIFIR}    Model: {MODEL}")
    print("-" * 62)
    print("   1 - Kaynak kodu göster")
    print("   2 - Kaynak kodu sözdizimi kontrolü yap")
    print("   3 - Yapay zekâ ile test üret")
    print("   4 - Üretilen testleri göster")
    print("   5 - Testleri çalıştır")
    print("   6 - Test sonuçlarını analiz et")
    print("   7 - Yapay zekâ ile hata analizi yap")
    print("   8 - Rapor oluştur / göster")
    print("   9 - Tüm işlemleri sırayla otomatik çalıştır")
    print("   D - Test edilecek .py dosyasını değiştir")
    print("   0 - Çıkış")
    print("-" * 62)


# ----------------------------------------------------------------------------
# Hedef dosya seçimi (klasördeki .py dosyalarını listeler)
# ----------------------------------------------------------------------------
def python_dosyalarini_listele():
    dosyalar = []
    for ad in sorted(os.listdir(PROJE_KLASORU)):
        if ad.endswith(".py") and ad not in HARIC_DOSYALAR and not ad.startswith("test_"):
            dosyalar.append(ad)
    return dosyalar


def hedef_dosya_sec():
    dosyalar = python_dosyalarini_listele()
    if not dosyalar:
        uyari("Klasörde test edilecek .py dosyası bulunamadı.")
        return
    print("\nKlasördeki Python dosyaları:")
    for i, ad in enumerate(dosyalar, start=1):
        isaret = " <- seçili" if ad == durum["hedef_dosya"] else ""
        print(f"   {i} - {ad}{isaret}")
    secim = input("Numara veya dosya adı girin (boş = vazgeç): ").strip()
    if not secim:
        return
    if secim.isdigit() and 1 <= int(secim) <= len(dosyalar):
        yeni = dosyalar[int(secim) - 1]
    else:
        yeni = secim if secim.endswith(".py") else secim + ".py"
        if not os.path.isfile(os.path.join(PROJE_KLASORU, yeni)):
            hata(f"'{yeni}' bulunamadı.")
            return
    if yeni in HARIC_DOSYALAR:
        hata("Bu dosya test hedefi olarak seçilemez.")
        return
    durum["hedef_dosya"] = yeni
    durumu_sifirla_testler()
    ok(f"Hedef dosya '{yeni}' olarak ayarlandı.")


# ----------------------------------------------------------------------------
# 2) Kaynak kodu oku
# ----------------------------------------------------------------------------
def kaynak_kodu_oku(goster=False):
    yol = os.path.join(PROJE_KLASORU, durum["hedef_dosya"])
    if not os.path.exists(yol):
        hata(f"{durum['hedef_dosya']} dosyası bulunamadı: {yol}")
        return None
    try:
        with open(yol, "r", encoding="utf-8") as f:
            kod = f.read()
    except UnicodeDecodeError:
        hata("Dosya UTF-8 olarak okunamadı.")
        return None
    except OSError as e:
        hata(f"Dosya okunamadı: {e}")
        return None

    if not kod.strip():
        uyari(f"{durum['hedef_dosya']} boş.")
        return None

    durum["kaynak_kod"] = kod
    if goster:
        print(f"\n{Renk.KALIN}----- {durum['hedef_dosya']} -----{Renk.SIFIR}")
        for no, satir in enumerate(kod.splitlines(), start=1):
            print(f"{no:4} | {satir}")
        print(f"{Renk.KALIN}{'-' * 30}{Renk.SIFIR}")
    return kod


# ----------------------------------------------------------------------------
# 3) Sözdizimi kontrolü
# ----------------------------------------------------------------------------
def kod_kontrol(kod, etiket="Kaynak kod", sessiz=False):
    """ast.parse ile sözdizimini kontrol eder. (gecerli, hata_mesaji) döndürür."""
    if kod is None:
        return False, "Kod yok"
    try:
        ast.parse(kod)
        if not sessiz:
            ok(f"{etiket} sözdizimi geçerli.")
        return True, None
    except SyntaxError as e:
        mesaj = f"Satır {e.lineno}, sütun {e.offset}: {e.msg}"
        if not sessiz:
            hata(f"{etiket} sözdizimi hatalı! {mesaj}")
            if e.text:
                print(f"       -> {e.text.rstrip()}")
        return False, mesaj


def kaynak_kod_kontrol():
    kod = durum["kaynak_kod"] or kaynak_kodu_oku()
    if kod is None:
        return False
    gecerli, mesaj = kod_kontrol(kod)
    durum["sozdizimi_gecerli"] = gecerli
    durum["sozdizimi_hatasi"] = mesaj
    return gecerli


# ----------------------------------------------------------------------------
# OpenAI yardımcıları
# ----------------------------------------------------------------------------
def openai_istemcisi_olustur():
    anahtar = os.environ.get("OPENAI_API_KEY")
    if not anahtar:
        hata("OPENAI_API_KEY ortam değişkeni tanımlı değil. (README.txt'ye bakın)")
        return None
    try:
        from openai import OpenAI
    except ImportError:
        hata("'openai' paketi yüklü değil. Kurulum: pip install openai")
        return None
    try:
        return OpenAI(api_key=anahtar)
    except Exception as e:
        hata(f"OpenAI istemcisi oluşturulamadı: {e}")
        return None


def ai_sor(sistem_mesaji, kullanici_mesaji, sicaklik=0.2):
    """AI'a soru sorar; hata olursa programı kapatmadan None döndürür."""
    istemci = openai_istemcisi_olustur()
    if istemci is None:
        return None
    try:
        cevap = istemci.chat.completions.create(
            model=MODEL,
            temperature=sicaklik,
            messages=[
                {"role": "system", "content": sistem_mesaji},
                {"role": "user", "content": kullanici_mesaji},
            ],
            timeout=120,
        )
        return (cevap.choices[0].message.content or "").strip()
    except Exception as e:
        # APIConnectionError, AuthenticationError, RateLimitError vb. hepsi burada yakalanır
        hata(f"API isteği başarısız: {type(e).__name__}: {e}")
        return None


def kod_blogunu_temizle(metin):
    """AI cevabındaki ```python ... ``` bloklarını ayıklar, saf kodu döndürür."""
    if metin is None:
        return None
    bloklar = re.findall(r"```(?:python|py)?\s*\n(.*?)```", metin, flags=re.DOTALL)
    if bloklar:
        return max(bloklar, key=len).strip() + "\n"
    return metin.strip() + "\n"


# ----------------------------------------------------------------------------
# 4) AI ile test üretimi
# ----------------------------------------------------------------------------
TEST_SISTEM_MESAJI = """Sen deneyimli bir Python QA / test otomasyon mühendisisin.
Görevin: verilen Python kaynak kodu için Python'un standart `unittest` modülüyle birim testleri yazmak.

KURALLAR:
1. SADECE çalıştırılabilir Python kodu döndür. Açıklama, Markdown, ``` işareti KULLANMA.
2. Yalnızca `unittest` (ve gerekirse `math`) kullan; pytest veya harici paket kullanma.
3. Test edilen modülü `from {modul} import *` ile içe aktar.
4. En az 8 (tercihen 10-12) anlamlı test metodu yaz. Her metot `test_` ile başlasın ve açıklayıcı adı olsun.
5. Şu test türlerinin hepsini kapsa:
   - Normal durum (geçerli pozitif değerler)
   - Sınır değerler (ör. %0 ve %100 indirim, eşik değerin hemen altı/tam üstü, 999/1000 gibi)
   - Hatalı girdi (negatif değer, sıfır, yanlış tip)
   - Geçersiz oran (0'dan küçük, 100'den büyük)
   - Ondalıklı değerler (ör. 99.90) -> assertAlmostEqual kullan
   - İstisna testleri (assertRaises(ValueError) / TypeError)
   - İş kuralları (ör. ücretsiz kargo eşiğinin altı/üstü)
   - Büyük değerler
6. Beklenen değerleri kaynak koddaki dokümantasyona ve mantığa göre elle hesapla.
7. Dosyanın sonunda `if __name__ == "__main__": unittest.main()` bulunsun.
"""


def test_kodu_uret():
    if durum["kaynak_kod"] is None:
        uyari("Önce kaynak kod okunmalı (seçenek 1 veya 2).")
        if kaynak_kodu_oku() is None:
            return None
    if durum["sozdizimi_gecerli"] is None:
        kaynak_kod_kontrol()
    if not durum["sozdizimi_gecerli"]:
        hata("Sözdizimi hatalı kaynak kod yapay zekâya gönderilmez. Önce kodu düzeltin.")
        return None

    modul = os.path.splitext(durum["hedef_dosya"])[0]
    sistem = TEST_SISTEM_MESAJI.format(modul=modul)
    kullanici = (f"Modül adı: {modul}\n\nKaynak kod ({durum['hedef_dosya']}):\n\n"
                 f"{durum['kaynak_kod']}")

    ai_mesaj("Yapay zekâ testleri üretiyor, lütfen bekleyin...")
    cevap = ai_sor(sistem, kullanici)
    if cevap is None:
        return None
    kod = kod_blogunu_temizle(cevap)

    # AI kodunu kaydetmeden önce ast.parse ile kontrol et; bozuksa bir kez düzeltme iste
    gecerli, mesaj = kod_kontrol(kod, "Üretilen test kodu", sessiz=True)
    if not gecerli:
        uyari(f"AI'ın ürettiği test kodu bozuk ({mesaj}). Bir kez düzeltme isteniyor...")
        duzeltme = ai_sor(
            sistem,
            kullanici + f"\n\nÖnceki cevabın sözdizimi hatası içeriyordu ({mesaj}). "
            f"Hatalı kod:\n{kod}\n\nKodu düzelt ve SADECE geçerli Python kodu döndür.",
        )
        if duzeltme is None:
            return None
        kod = kod_blogunu_temizle(duzeltme)
        gecerli, mesaj = kod_kontrol(kod, "Düzeltilmiş test kodu", sessiz=True)
        if not gecerli:
            hata(f"Düzeltilmiş test kodu da hatalı ({mesaj}). Sonraki aşamalar durduruldu.")
            return None

    test_sayisi = len(re.findall(r"^\s*def\s+test_\w+", kod, flags=re.MULTILINE))
    if test_sayisi < 8:
        uyari(f"AI yalnızca {test_sayisi} test metodu üretti (en az 8 istenmişti).")
    durum["test_kodu"] = kod
    durum["test_kaydedildi"] = False
    durum["test_ciktisi"] = durum["returncode"] = durum["analiz"] = durum["ai_analizi"] = None
    ok(f"Test kodu üretildi ({test_sayisi} test metodu).")
    return kod


# ----------------------------------------------------------------------------
# 5) Test dosyasını kaydet
# ----------------------------------------------------------------------------
def test_dosyasini_kaydet():
    kod = durum["test_kodu"]
    if not kod or not kod.strip():
        hata("Kaydedilecek test kodu yok / boş. Önce test üretin (seçenek 3).")
        return False
    try:
        with open(TEST_DOSYASI, "w", encoding="utf-8") as f:
            f.write(kod)
    except OSError as e:
        hata(f"test_uretilen.py kaydedilemedi: {e}")
        return False
    # Boş dosya kontrolü
    if os.path.getsize(TEST_DOSYASI) == 0:
        hata("test_uretilen.py boş kaydedildi!")
        return False
    durum["test_kaydedildi"] = True
    ok("test_uretilen.py kaydedildi.")
    return True


def uretilen_testleri_goster():
    if not os.path.exists(TEST_DOSYASI):
        uyari("Henüz test_uretilen.py yok. Önce test üretin (seçenek 3).")
        return
    with open(TEST_DOSYASI, "r", encoding="utf-8") as f:
        icerik = f.read()
    if not icerik.strip():
        uyari("test_uretilen.py boş.")
        return
    print(f"\n{Renk.KALIN}----- test_uretilen.py -----{Renk.SIFIR}")
    print(icerik)
    print(f"{Renk.KALIN}{'-' * 28}{Renk.SIFIR}")


# ----------------------------------------------------------------------------
# 6) Testleri çalıştır
# ----------------------------------------------------------------------------
def testleri_calistir():
    if not os.path.exists(TEST_DOSYASI) or os.path.getsize(TEST_DOSYASI) == 0:
        uyari("Çalıştırılacak test yok. Önce test üretin (seçenek 3).")
        return None
    bilgi("Testler çalıştırılıyor...")
    try:
        sonuc = subprocess.run(
            [sys.executable, "-m", "unittest", "-v", "test_uretilen"],
            cwd=PROJE_KLASORU,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=TEST_ZAMAN_ASIMI,
        )
    except subprocess.TimeoutExpired:
        hata(f"Testler {TEST_ZAMAN_ASIMI} saniyede bitmedi (zaman aşımı).")
        return None
    except OSError as e:
        hata(f"Testler çalıştırılamadı: {e}")
        return None

    # unittest çıktısını stderr'e yazar; ikisini de saklıyoruz
    durum["test_ciktisi"] = {"stdout": sonuc.stdout, "stderr": sonuc.stderr}
    durum["returncode"] = sonuc.returncode
    durum["analiz"] = None
    durum["ai_analizi"] = None

    ozet_satirlari = [s for s in sonuc.stderr.splitlines()
                      if s.startswith("Ran ") or s.startswith("OK") or s.startswith("FAILED")]
    for s in ozet_satirlari:
        print("   " + s)
    if sonuc.returncode == 0:
        ok("Tüm testler başarılı (returncode = 0).")
    else:
        uyari(f"Bazı testler başarısız (returncode = {sonuc.returncode}).")
    return sonuc.returncode


# ----------------------------------------------------------------------------
# 7) Test sonucunu analiz et
# ----------------------------------------------------------------------------
def test_sonucu_analiz_et(yazdir=True):
    if durum["test_ciktisi"] is None:
        uyari("Önce testleri çalıştırın (seçenek 5).")
        return None
    cikti = durum["test_ciktisi"]["stderr"] + "\n" + durum["test_ciktisi"]["stdout"]

    toplam = 0
    m = re.search(r"Ran (\d+) tests?", cikti)
    if m:
        toplam = int(m.group(1))

    # -v çıktısındaki satır sonlarını say (test_x (modul.Sinif...) ... ok/FAIL/ERROR)
    gecen = len(re.findall(r"\.\.\. ok\s*$", cikti, flags=re.MULTILINE))
    basarisiz = len(re.findall(r"\.\.\. FAIL\s*$", cikti, flags=re.MULTILINE))
    hatali = len(re.findall(r"\.\.\. ERROR\s*$", cikti, flags=re.MULTILINE))
    atlanan = len(re.findall(r"\.\.\. skipped", cikti))

    # Özet satırından da doğrula (FAILED (failures=2, errors=1))
    m_f = re.search(r"failures=(\d+)", cikti)
    m_e = re.search(r"errors=(\d+)", cikti)
    if m_f:
        basarisiz = max(basarisiz, int(m_f.group(1)))
    if m_e:
        hatali = max(hatali, int(m_e.group(1)))
    if toplam and gecen + basarisiz + hatali + atlanan != toplam:
        gecen = max(0, toplam - basarisiz - hatali - atlanan)

    # Başarısız/hatalı test adlarını çıkar
    basarisiz_adlar = re.findall(r"^(?:FAIL|ERROR): (\w+)", cikti, flags=re.MULTILINE)

    analiz = {
        "toplam": toplam,
        "gecen": gecen,
        "basarisiz": basarisiz,
        "hatali": hatali,
        "atlanan": atlanan,
        "basarili_mi": durum["returncode"] == 0,
        "basarisiz_adlar": basarisiz_adlar,
    }
    if toplam == 0 and durum["returncode"] != 0:
        analiz["ozet"] = "Testler hiç çalışamadı (ör. import hatası). Çıktıyı inceleyin."
    else:
        analiz["ozet"] = (f"{toplam} testin {gecen}'i geçti, {basarisiz}'i başarısız"
                          f"{f', {hatali} tanesi hata verdi' if hatali else ''}.")
    durum["analiz"] = analiz

    if yazdir:
        print(f"\n{Renk.KALIN}TEST SONUÇ ÖZETİ{Renk.SIFIR}")
        print(f"   Toplam test    : {toplam}")
        print(f"   {Renk.YESIL}Başarılı       : {gecen}{Renk.SIFIR}")
        print(f"   {Renk.KIRMIZI}Başarısız      : {basarisiz}{Renk.SIFIR}")
        print(f"   {Renk.SARI}Hata veren     : {hatali}{Renk.SIFIR}")
        if atlanan:
            print(f"   Atlanan        : {atlanan}")
        print(f"   returncode     : {durum['returncode']}")
        if basarisiz_adlar:
            print("   Başarısız testler: " + ", ".join(basarisiz_adlar))
        if analiz["basarili_mi"]:
            ok(analiz["ozet"])
        else:
            uyari(analiz["ozet"])
    return analiz


# ----------------------------------------------------------------------------
# 8) AI hata analizi
# ----------------------------------------------------------------------------
HATA_SISTEM_MESAJI = """Sen kıdemli bir Python yazılım test uzmanısın.
Sana bir kaynak kod, onun için üretilmiş unittest kodu ve başarısız test çıktısı verilecek.
Her başarısız / hata veren test için Türkçe ve kısa olarak şunları yaz:
- Test adı
- Hatanın kaynağı: "KAYNAK KODDA" mı yoksa "TESTTE" mi (testin beklentisi yanlış olabilir)? Net karar ver.
- Gerekçe (kaynak koddaki ilgili satır/mantık ile)
- Önerilen düzeltme (kısa kod parçası olabilir)
Sonunda 1-2 cümlelik genel değerlendirme yap. Markdown başlıkları kullanma, düz metin yaz.
"""


def hata_analizi():
    if durum["test_ciktisi"] is None:
        uyari("Önce testleri çalıştırın (seçenek 5).")
        return None
    if durum["analiz"] is None:
        test_sonucu_analiz_et(yazdir=False)
    if durum["returncode"] == 0:
        ok("Tüm testler geçti; hata analizine gerek yok.")
        durum["ai_analizi"] = "Tüm testler başarılı olduğu için AI hata analizi gerekmedi."
        return durum["ai_analizi"]

    cikti = durum["test_ciktisi"]["stderr"] + "\n" + durum["test_ciktisi"]["stdout"]
    if len(cikti) > 12000:
        cikti = cikti[-12000:]
    kullanici = (f"KAYNAK KOD ({durum['hedef_dosya']}):\n{durum['kaynak_kod']}\n\n"
                 f"TEST KODU (test_uretilen.py):\n{durum['test_kodu'] or ''}\n\n"
                 f"TEST ÇIKTISI:\n{cikti}")
    ai_mesaj("Yapay zekâ hata analizi yapıyor...")
    cevap = ai_sor(HATA_SISTEM_MESAJI, kullanici, sicaklik=0.2)
    if cevap is None:
        return None
    durum["ai_analizi"] = cevap
    print(f"\n{Renk.MOR}{Renk.KALIN}----- AI HATA ANALİZİ -----{Renk.SIFIR}")
    print(cevap)
    print(f"{Renk.MOR}{'-' * 27}{Renk.SIFIR}")
    return cevap


# ----------------------------------------------------------------------------
# Grafik (matplotlib varsa)
# ----------------------------------------------------------------------------
def grafik_olustur():
    analiz = durum["analiz"]
    if not analiz or analiz["toplam"] == 0:
        return None
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        uyari("matplotlib yüklü değil, grafik atlandı (pip install matplotlib).")
        return None

    etiketler = ["Başarılı", "Başarısız", "Hata veren"]
    degerler = [analiz["gecen"], analiz["basarisiz"], analiz["hatali"]]
    renkler = ["#2e9e5b", "#d64545", "#e0a526"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2))
    cubuklar = ax1.bar(etiketler, degerler, color=renkler, width=0.55)
    ax1.set_title("Test sonuçları (adet)")
    ax1.set_ylabel("Test sayısı")
    ax1.set_ylim(0, max(degerler) + 1.5)
    ax1.spines[["top", "right"]].set_visible(False)
    for c, d in zip(cubuklar, degerler):
        ax1.text(c.get_x() + c.get_width() / 2, d + 0.1, str(d), ha="center", va="bottom",
                 fontweight="bold")

    dilim = [(e, d, r) for e, d, r in zip(etiketler, degerler, renkler) if d > 0]
    ax2.pie([d for _, d, _ in dilim], labels=[e for e, _, _ in dilim],
            colors=[r for _, _, r in dilim], autopct="%1.0f%%", startangle=90,
            wedgeprops={"edgecolor": "white", "linewidth": 2})
    ax2.set_title("Başarı oranı")

    fig.suptitle(f"{durum['hedef_dosya']} - {analiz['ozet']}", fontsize=11)
    fig.tight_layout()
    try:
        fig.savefig(GRAFIK_DOSYASI, dpi=120)
    except OSError as e:
        hata(f"Grafik kaydedilemedi: {e}")
        return None
    finally:
        plt.close(fig)
    ok(f"Grafik kaydedildi: {os.path.basename(GRAFIK_DOSYASI)}")
    return GRAFIK_DOSYASI


# ----------------------------------------------------------------------------
# 9) Rapor
# ----------------------------------------------------------------------------
def rapor_olustur():
    if durum["test_ciktisi"] is None:
        uyari("Rapor için önce testleri çalıştırın (seçenek 5).")
        return False
    if durum["analiz"] is None:
        test_sonucu_analiz_et(yazdir=False)
    a = durum["analiz"]
    zaman = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    grafik = grafik_olustur()

    satirlar = [
        "=" * 70,
        f"TEST RAPORU  -  {zaman}",
        "=" * 70,
        "Hazırlayan      : Ömer Yasin Ekici (363425022)",
        f"Hedef dosya     : {durum['hedef_dosya']}",
        f"Model           : {MODEL}",
        f"Sözdizimi       : {'Geçerli' if durum['sozdizimi_gecerli'] else 'Hatalı'}",
        f"returncode      : {durum['returncode']}",
        f"Genel sonuç     : {'BAŞARILI' if a['basarili_mi'] else 'BAŞARISIZ'}",
        "",
        "TEST İSTATİSTİKLERİ",
        f"  Toplam        : {a['toplam']}",
        f"  Başarılı      : {a['gecen']}",
        f"  Başarısız     : {a['basarisiz']}",
        f"  Hata veren    : {a['hatali']}",
        f"  Özet          : {a['ozet']}",
    ]
    if a["basarisiz_adlar"]:
        satirlar.append("  Başarısız/hatalı testler: " + ", ".join(a["basarisiz_adlar"]))
    if grafik:
        satirlar.append(f"  Grafik        : {os.path.basename(grafik)}")
    satirlar += [
        "",
        "TEST ÇIKTISI (unittest)",
        "-" * 70,
        (durum["test_ciktisi"]["stderr"] + durum["test_ciktisi"]["stdout"]).strip(),
        "-" * 70,
        "",
        "YAPAY ZEKÂ HATA ANALİZİ",
        "-" * 70,
        durum["ai_analizi"] or "(AI hata analizi yapılmadı - seçenek 7)",
        "",
        "",
    ]
    try:
        # "a" modu: önceki çalıştırmalar ezilmez, her çalıştırma ayrı bölüm olur
        with open(RAPOR_DOSYASI, "a", encoding="utf-8") as f:
            f.write("\n".join(satirlar))
    except OSError as e:
        hata(f"rapor.txt yazılamadı: {e}")
        return False
    ok("rapor.txt oluşturuldu / güncellendi.")
    return True


def rapor_goster():
    if not os.path.exists(RAPOR_DOSYASI):
        uyari("Henüz rapor.txt yok.")
        return
    with open(RAPOR_DOSYASI, "r", encoding="utf-8") as f:
        print(f.read())


def rapor_menusu():
    print("   a - Yeni rapor oluştur (rapor.txt sonuna eklenir)")
    print("   b - Mevcut raporu göster")
    s = input("Seçim (a/b): ").strip().lower()
    if s == "a":
        rapor_olustur()
    elif s == "b":
        rapor_goster()
    else:
        uyari("Geçersiz seçim.")


# ----------------------------------------------------------------------------
# 10) Tümünü otomatik çalıştır
# ----------------------------------------------------------------------------
def tumunu_calistir():
    print(f"\n{Renk.KALIN}>>> OTOMATİK AKIŞ BAŞLADI <<<{Renk.SIFIR}")
    durumu_sifirla_testler()

    asama(1, f"{durum['hedef_dosya']} okunuyor...")
    if kaynak_kodu_oku() is None:
        hata("Akış durduruldu.")
        return
    ok("Kaynak kod okundu.")

    asama(2, "Python sözdizimi kontrol ediliyor...")
    if not kaynak_kod_kontrol():
        hata("Sözdizimi hatalı kod AI'a gönderilmez. Akış durduruldu.")
        return

    asama(3, "Yapay zekâ testleri üretiyor...")
    if test_kodu_uret() is None:
        hata("Test üretilemedi. Sonraki aşamalar durduruldu.")
        return

    asama(4, "test_uretilen.py kaydediliyor...")
    if not test_dosyasini_kaydet():
        hata("Test dosyası kaydedilemedi. Sonraki aşamalar durduruldu.")
        return

    asama(5, "Testler çalıştırılıyor...")
    if testleri_calistir() is None:
        hata("Testler çalıştırılamadı. Akış durduruldu.")
        return
    test_sonucu_analiz_et()

    asama(6, "Yapay zekâ hata analizi...")
    hata_analizi()

    asama(7, "Rapor oluşturuluyor...")
    rapor_olustur()
    print(f"{Renk.KALIN}>>> OTOMATİK AKIŞ TAMAMLANDI <<<{Renk.SIFIR}")


# ----------------------------------------------------------------------------
# Menü / main
# ----------------------------------------------------------------------------
def menu():
    while True:
        baslik_yaz()
        try:
            secim = input("Seçiminiz: ").strip().upper()
        except (EOFError, KeyboardInterrupt):
            print()
            secim = "0"

        try:
            if secim == "1":
                kaynak_kodu_oku(goster=True)
            elif secim == "2":
                kaynak_kod_kontrol()
            elif secim == "3":
                if test_kodu_uret() is not None:
                    test_dosyasini_kaydet()
            elif secim == "4":
                uretilen_testleri_goster()
            elif secim == "5":
                if not durum["test_kaydedildi"] and not os.path.exists(TEST_DOSYASI):
                    uyari("Test üretmeden testler çalıştırılamaz! Önce 3'ü seçin.")
                else:
                    testleri_calistir()
            elif secim == "6":
                test_sonucu_analiz_et()
            elif secim == "7":
                hata_analizi()
            elif secim == "8":
                rapor_menusu()
            elif secim == "9":
                tumunu_calistir()
            elif secim == "D":
                hedef_dosya_sec()
            elif secim == "0":
                print("Çıkış yapılıyor. Görüşmek üzere!")
                break
            else:
                uyari("Geçersiz seçim! Lütfen 0-9 arası bir değer (veya D) girin.")
        except KeyboardInterrupt:
            print()
            uyari("İşlem kullanıcı tarafından iptal edildi.")
        except Exception as e:  # Beklenmeyen hata menüyü kapatmasın
            hata(f"Beklenmeyen hata: {type(e).__name__}: {e}")

        try:
            input(f"\n{Renk.KALIN}Devam etmek için Enter...{Renk.SIFIR}")
        except (EOFError, KeyboardInterrupt):
            pass


def main():
    menu()


if __name__ == "__main__":
    main()
