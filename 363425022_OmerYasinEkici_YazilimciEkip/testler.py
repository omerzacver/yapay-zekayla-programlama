"""API anahtarı gerektirmeyen testler (T3-T7). Gerçek output/ klasörüne dokunmaz."""
import os
import tempfile
from pathlib import Path

from analiz import ApiHatasi, kod_analiz_et
from dosya import belge_adi, dosya_kaydet, kaynak_dosya_oku
from kalite import kalite_kontrol_et

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    (d / "n.txt").write_text("a")
    (d / "bos.py").write_text("")
    r = [kaynak_dosya_oku(d / a)[1] for a in ("n.txt", "bos.py")]
    print("T3", r == ["Desteklenmeyen uzantı", "Boş dosya"], r)
    print("T4", not (d / "yok.java").is_file(), kaynak_dosya_oku(d / "yok.java")[1])
    puan, eksik, _ = kalite_kontrol_et("## 1. Proje Açıklaması\nDeneme\n")
    print("T5", puan == 10 and len(eksik) == 9, f"puan={puan}", eksik)
    belge = d / "README.md"
    belge.write_text("eski")
    os.environ.update(GEMINI_API_KEY="test-sahte", GOOGLE_GEMINI_BASE_URL="http://127.0.0.1:9")
    try:
        dosya_kaydet(belge, kod_analiz_et("a.py", "Python", "x = 1"))
        print("T6 False")
    except ApiHatasi as e:
        print("T6", belge.read_text() == "eski", e)
    s = set()
    adlar = [belge_adi(a, s) for a in ("a/x.py", "b/x.py", "a_x.py")]
    print("T7", len(set(adlar)) == 3, adlar)
