# Test Sonuçları

T3–T7: `python testler.py` ile API anahtarı olmadan çalıştırıldı. T1, T2, T8 gerçek anahtarla yapılıp doldurulacak.

| Test | Gerçek sonuç | Durum |
|---|---|---|
| T1 Java dosyası | | Henüz çalıştırılmadı |
| T2 Java + Python + C++ klasörü | | Henüz çalıştırılmadı |
| T3 TXT / boş dosya | "Desteklenmeyen uzantı", "Boş dosya" | Başarılı |
| T4 Olmayan yol | Dosya okunamadı (FileNotFoundError); menüde "Yol bulunamadı" | Başarılı |
| T5 Eksik başlıklı README | Puan 10, 9 eksik listelendi | Başarılı |
| T6 Ağ yok (kapalı porta istek) | "Ağ bağlantısı hatası veya zaman aşımı", eski belge korundu | Başarılı |
| T7 Aynı isimli dosyalar | a_x_py.md, b_x_py.md, a_x_py_e15f3cb9.md | Başarılı |
| T8 Elle doğrulama | | Henüz yapılmadı |

## T8: Elle doğrulama (README ile karşılaştır)

| Kod öğesi | Koddaki davranış | README'de doğru mu? |
|---|---|---|
| BankaHesabi.paraYatir(double miktar) | miktar <= 0 ise IllegalArgumentException, değilse bakiyeye ekler; void | |
| BankaHesabi.paraCek(double miktar) | Geçersiz veya yetersiz bakiyede false, aksi halde düşer ve true | |
| ortalama(sayilar) | Boş listede ValueError, değilse ortalama döndürür | |
