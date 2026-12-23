"""Dosya okuma, tarama ve güvenli yazma. Kaynak dosyalar asla değiştirilmez."""
import hashlib
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

from ayarlar import CIKTI, DILLER, HARIC, SINIR

GIZLI = re.compile(r"sk-[A-Za-z0-9_\-]{20,}|AIza[A-Za-z0-9_\-]{30,}|AQ\.[A-Za-z0-9_\-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----")


def dil_belirle(yol: Path):
    return DILLER.get(yol.suffix.lower())


def kaynak_dosya_oku(yol: Path):
    """(bilgi, None) veya (None, atlanma_nedeni) döndürür."""
    dil = dil_belirle(yol)
    if dil is None:
        return None, "Desteklenmeyen uzantı"
    try:
        with open(yol, encoding="utf-8-sig") as f:
            kod = f.read(SINIR + 1)
    except UnicodeDecodeError:
        return None, "Okunamadı (UTF-8 değil)"
    except OSError as e:
        return None, f"Okuma hatası ({type(e).__name__})"
    if not kod.strip():
        return None, "Boş dosya"
    if len(kod) > SINIR:
        return None, f"{SINIR} karakter sınırı aşıldı"
    if GIZLI.search(kod):
        return None, "Gizli anahtar içeriyor olabilir"
    return {"yol": yol, "dil": dil, "kod": kod,
            "satir": len(kod.splitlines()), "karakter": len(kod)}, None


def dosyalari_tara(klasor: Path):
    bulunan = []
    for kok, altlar, dosyalar in os.walk(klasor):
        altlar[:] = sorted(a for a in altlar
                           if a not in HARIC and Path(kok, a).resolve() != CIKTI)
        for ad in sorted(dosyalar):
            yol = Path(kok, ad)
            if not yol.is_symlink():
                bulunan.append(yol)
    return bulunan


def belge_adi(goreli: str, kullanilan: set):
    """src/BankaHesabi.java -> src_BankaHesabi_java.md (çakışırsa özet eklenir)."""
    govde = re.sub(r"[^\w\-]", "_", goreli)
    ad = f"{govde}.md"
    if ad.lower() in kullanilan:
        ad = f"{govde}_{hashlib.sha1(goreli.encode()).hexdigest()[:8]}.md"
    kullanilan.add(ad.lower())
    return ad


def dosya_kaydet(yol: Path, metin: str):
    """Var olan dosyayı zaman damgalı yedekledikten sonra UTF-8 yazar."""
    if not metin.strip():
        raise ValueError("Boş içerik yazılmaz")
    yol.parent.mkdir(parents=True, exist_ok=True)
    if yol.exists():
        damga = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        shutil.copy2(yol, yol.with_name(f"{yol.stem}_yedek_{damga}{yol.suffix}"))
    yol.write_text(metin, encoding="utf-8")
