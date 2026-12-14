"""
hedef_hatali.py - BİLEREK HATALI sürüm (başarısız test senaryosu için)

Bilinçli hatalar:
  1) Ücretsiz kargo eşiği ">=" yerine ">" ile kontrol ediliyor (tam 1000 TL'de kargo alınıyor).
  2) İndirim oranının 0'dan küçük olması kontrol edilmiyor.
  3) Adet = 0 kabul ediliyor.

Sipariş tutarını hesaplar:
    ara_toplam   = fiyat * adet
    indirimli    = ara_toplam - (ara_toplam * indirim_orani / 100)
    kargo        = indirimli tutar 1000 TL ve üzeriyse ücretsiz, değilse 49.90 TL
    toplam       = indirimli + kargo   (2 ondalığa yuvarlanır)
"""

UCRETSIZ_KARGO_ESIGI = 1000.0
KARGO_UCRETI = 49.90


def siparis_tutari_hesapla(fiyat, adet, indirim_orani=0):
    """Siparişin kargo dahil toplam tutarını döndürür."""
    if not isinstance(fiyat, (int, float)) or isinstance(fiyat, bool):
        raise TypeError("Fiyat sayısal olmalıdır.")
    if not isinstance(adet, int) or isinstance(adet, bool):
        raise TypeError("Adet tam sayı olmalıdır.")
    if not isinstance(indirim_orani, (int, float)) or isinstance(indirim_orani, bool):
        raise TypeError("İndirim oranı sayısal olmalıdır.")

    if fiyat <= 0:
        raise ValueError("Fiyat sıfırdan büyük olmalıdır.")
    if adet < 0:
        raise ValueError("Adet sıfırdan büyük olmalıdır.")
    if indirim_orani > 100:
        raise ValueError("İndirim oranı 0 ile 100 arasında olmalıdır.")

    ara_toplam = fiyat * adet
    indirimli = ara_toplam - (ara_toplam * indirim_orani / 100)
    kargo = kargo_ucreti_hesapla(indirimli)
    return round(indirimli + kargo, 2)


def kargo_ucreti_hesapla(tutar):
    """İndirimli tutara göre kargo ücretini döndürür."""
    if tutar < 0:
        raise ValueError("Tutar negatif olamaz.")
    if tutar > UCRETSIZ_KARGO_ESIGI:
        return 0.0
    return KARGO_UCRETI
