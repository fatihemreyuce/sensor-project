# Sensör Ağı Araştırma Paketi

Bu depo, yüklenen çalışmanın bağımsız sayısal doğrulamasını ve sonraki geliştirme planını içerir. PDF'lerin bahsettiği eski kaynak depo/testler mevcut olmadığından Python çekirdeği yeniden yazılmıştır. Ana rapor, literatür incelemesi ve mimari plan PDF ve düzenlenebilir Markdown biçimindedir. Tüm dosyaların indirilebilir kopyası sensor_dosyalari.zip arşivindedir.

- [01_hocaya_rapor.pdf](01_hocaya_rapor.pdf): hocaya gönderilebilecek rastgele yerleşim, BFS ve etkin kapsama raporu.
- [02_literatur_incelemesi.pdf](02_literatur_incelemesi.pdf): 11 farklı makalenin model, yöntem, bulgu ve aktarım sınırları.
- [03_mimari_plan.pdf](03_mimari_plan.pdf): bilimsel çekirdek, dört yöntem sözleşmesi, deney protokolü ve platform mimarisi.
- Aynı adlı Markdown dosyaları: düzenlenebilir rapor metinleri.
- kod/: çalışan analiz, 12 test, ek 1000 seed doğrulaması.
- veri/: tam hassasiyetli koordinatlar, graf kenarları, BFS bilgileri, sonuçlar ve test kaydı.
- gorseller/: iki örneğin graf/kapsama şekilleri.

## Yeniden çalıştırma

Python 3.12 ortamında, paket kökünden:

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
MPLCONFIGDIR=/tmp/sensor-mpl .venv/bin/python kod/analiz.py
MPLCONFIGDIR=/tmp/sensor-mpl .venv/bin/python -m unittest discover -s kod -v
MPLCONFIGDIR=/tmp/sensor-mpl .venv/bin/python kod/ek_dogrulama.py
```

Matplotlib önbelleği için /tmp kullanımı salt okunur kullanıcı dizinlerinde uyarıyı önler. Mevcut bulut ortamında gerekli sayısal paketler zaten kurulu olduğundan yeniden paket yüklemek gerekmedi; yukarıdaki temiz ortam kurulum komutu bu teslimde ayrıca çalıştırılmadı. Python uygulaması, testler ve 1000 yerleşim deneyi mevcut ortamda çalıştırıldı. Alan integrali SciPy, çizimler Matplotlib kullanır. Testler Python unittest ile çalışır.

Graf CSV'leri her yönsüz kenarı bir kez tutar. Düğüm CSV'lerinde sink ID=51'dir. Ulaşılamayanların hops değeri -1'dir. Örnekleme yüzdeleri yaklaşık alandır. Kaynak PDF'ler telifli asıl dosyalar olarak pakete tekrar eklenmemiştir; kullanıcı yüklemelerinde bulunur.

Dört yerleşim ve canlı platform mimari tasarımdır; bunların uygulanmış olduğu iddia edilmez. Caldin 2026 makalesi eklerde yoktur. İki ptychography PDF'si aynı Huang ve diğerleri 2014 makalesidir.
