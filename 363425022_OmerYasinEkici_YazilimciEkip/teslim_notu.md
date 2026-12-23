# Kurulum ve Çalıştırma

Not: Föydeki OpenAI API yerine Google Gemini API (google-genai) kullanılmıştır.

1. `python -m venv .venv` ve etkinleştirme (Windows: `.venv\Scripts\activate`, Linux/macOS: `source .venv/bin/activate`)
2. `pip install -r requirements.txt`
3. Anahtar (PowerShell): `$env:GEMINI_API_KEY="..."` / Linux-macOS: `export GEMINI_API_KEY="..."`
   Model isteğe bağlı: `GEMINI_MODEL`. `.env` dosyası otomatik okunmaz; `.env.example` yalnızca örnektir.
4. `python main.py` (klasör testi için yol: `test_kaynaklari`)

## Teslimden önce yapılacaklar
- Dersteki BankaHesabi.java'yı `test_kaynaklari/` içine koy (buradaki örnek dosyadır).
- T1, T2, T8'i çalıştır; `output/` ve `logs/` kendiliğinden oluşur.
- En az iki ekran görüntüsü al (klasör analizi, kalite kontrol / hata).
- Arşiv adını `OgrenciNo_AdSoyad_Dokumantasyon.zip` yap; `.venv` ve `*_yedek_*` dosyalarını ekleme.
