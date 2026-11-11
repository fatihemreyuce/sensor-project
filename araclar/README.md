# Yardımcı inceleme araçları

Bu betikler ana deney hattından ayrıdır. Ana klasördeki `.inceleme-venv/Scripts/python.exe` ile çalıştırılabilirler.

- `inceleme_dogrulama.py`: ilk gelen arşivi ve önceki 1000-seed özetini denetler; kaynağı `arsiv/ilk_inceleme/sensor_agi/` altındadır.
- `rapor_gorsel_kontrol.py`: eski dört yerleşim raporunun sayfa önizlemelerini üretir.
- `istatistik_pdf_kontrol.py`: güncel `proje/` PDF'sini ve 48 görsel maske referansını kontrol eder.

Ara PDF önizlemeleri `arsiv/gelistirme/inceleme_ciktilari/` altında saklanır. Bu araçların PDF denetiminde kullandığı PyMuPDF ve Pillow mevcut inceleme ortamında kuruludur; asıl projeyi veya hazır simülasyonu çalıştırmanın ön koşulu değildir.

`ariza_v3_kontrol.py`, v3 PDF sayfalarını geliştirici arşivine render eder ve 96 görsel kapsama karşılaştırma referansı üretir.
