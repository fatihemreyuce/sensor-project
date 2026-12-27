# Intel Berkeley · Bölgesel arıza hazırlığı

Hocaya iletilecek ilk üç adımın çıktıları. Arıza sonrası dayanıklılık simülasyonu bu pakette yoktur.

- `rapor_hazirlik.pdf`: kısa hazırlık raporu. `rapor_hazirlik.tex` TeXstudio'da PdfLaTeX ile derlenir; `sekil_*.tex` dosyaları aynı klasörde kalmalıdır.
- `simulasyon.html`: çevrimdışı görüntüleyici. Tarayıcıda açın. Merkezi ve yarıçapı seçerek etkilenen sensörleri, arıza öncesi referans ölçütleri ve yarıçap özetini görürsünüz.
- `csv/`: tüm tablolar.
  - `referans_olculmus_graf.csv`, `referans_disk_graf.csv`: arıza öncesi bağlantısallık ölçütleri.
  - `merkezler.csv`: 588 arıza merkezi (28 × 21 ızgara).
  - `senaryolar.csv`: 2940 senaryo. Merkez, R_f, etkilenen sensörler, etkilenen ve çalışan sayısı, küme kimliği.
  - `benzersiz_kumeler.csv`: 1375 farklı arızalı sensör kümesi ve hangi senaryolarca paylaşıldığı.
  - `yaricap_etki_ozeti.csv`, `sensor_maruziyet.csv`, `protokol.json`.
- `kod/`: üretim betikleri. `python bolgesel_hazirlik.py` tabloları, `python bolgesel_paketle.py` bu paketi yeniden üretir
  (`intel_berkeley/` klasöründen çalıştırın; ham veri `ham/` altında olmalı; networkx ve PdfLaTeX gerekir).
