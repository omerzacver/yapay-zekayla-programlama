YAPAY ZEKÂ DESTEKLİ OTOMATİK BİRİM TEST VE HATA ANALİZ SİSTEMİ
Hazırlayan: Ömer Yasin Ekici - 363425022
==============================================================

DOSYALAR
  main.py           : Ana program (menü + tüm fonksiyonlar)
  hedef.py          : Test edilecek kod (sipariş/indirim/kargo hesabı) - doğru sürüm
  hedef_hatali.py   : Bilerek hatalı sürüm (başarısız test senaryosu için)
  test_uretilen.py  : Program tarafından oluşturulur (AI'ın ürettiği testler)
  rapor.txt         : Program tarafından oluşturulur (her çalıştırma ayrı bölüm)
  test_sonuc_grafigi.png : Rapor oluşturulurken çizilen sonuç grafiği

KURULUM
  pip install openai matplotlib
  (matplotlib isteğe bağlıdır; yoksa yalnızca grafik atlanır)

API ANAHTARI (koda yazılmaz, ortam değişkeninden okunur)
  Windows CMD        : set OPENAI_API_KEY=sk-...
  Windows PowerShell : $env:OPENAI_API_KEY="sk-..."
  Linux / macOS      : export OPENAI_API_KEY=sk-...
  İsteğe bağlı model : OPENAI_MODEL (varsayılan: gpt-4o-mini)

ÇALIŞTIRMA
  python main.py

MENÜ
  1 Kaynak kodu göster          6 Test sonuçlarını analiz et
  2 Sözdizimi kontrolü (ast)    7 AI ile hata analizi
  3 AI ile test üret            8 Rapor oluştur / göster
  4 Üretilen testleri göster    9 Tüm işlemleri otomatik çalıştır
  5 Testleri çalıştır           D Test edilecek .py dosyasını seç
  0 Çıkış

DENEME SENARYOLARI
  Başarılı senaryo  : hedef.py seçiliyken 9  -> tüm testler geçer.
  Başarısız senaryo : D ile hedef_hatali.py seçip 9 -> kargo eşiği (>= yerine >),
                      negatif indirim ve adet=0 kontrolleri eksik olduğu için
                      testler başarısız olur, AI hatanın kaynağını açıklar.
  Not: Testleri AI ürettiği için test sayısı / sonuçlar her çalıştırmada biraz
  farklı olabilir.
