# Sensör ağı projesi

Güncel çalışma: **istatistiksel karşılaştırma ve sensör arızaları v3** — dört yöntemde 100'er seed, 12.000 rastgele ve 20.000 bölgesel arıza deneyi, istatistiksel testler ve BFS analizi.

## Hızlı başlangıç

- **Simülasyon:** [SIMULASYONU_AC.cmd](SIMULASYONU_AC.cmd) dosyasını çift tıklayın veya [simülasyonu](proje/simulasyon.html) açın.
- **Rapor:** [RAPORU_AC.cmd](RAPORU_AC.cmd) dosyasını çift tıklayın veya [PDF'yi](teslim/Sensor_Agi_Karsilastirma_ve_Ariza_Raporu_v3.pdf) açın.
- **Hocaya göndermek için:** [teslim/](teslim/) içindeki güncel PDF ve ZIP'i kullanın. ZIP'i açan kişi `proje/simulasyon.html` dosyasını çalıştırabilir.

## Klasör düzeni

```text
sensor-projesi/
├── README.md                 Bu rehber
├── SIMULASYONU_AC.cmd         Güncel simülasyonu açar
├── RAPORU_AC.cmd              Güncel teslim PDF'sini açar
├── proje/                    Güncel ve yeniden üretilebilir çalışma
│   ├── kod/                  Deney, test ve çıktı üretim kodları
│   ├── arayuz/               HTML şablonu, CSS ve JavaScript kaynakları
│   ├── veri/                 Koordinatlar, ham sonuçlar ve istatistikler
│   ├── rapor/                Üretilen PDF ve düzenlenebilir Markdown
│   ├── gorseller/            Bilimsel grafikler
│   ├── dogrulama/            Test kayıtları ve ekran görüntüleri
│   ├── ayarlar/ariza_v3.json  Yeni aşamanın sabit deney planı
│   ├── protokol.json         Korunan arızasız referans planı
│   ├── protokol_v2_ilk.json   Önceki planın korunmuş kaydı
│   ├── requirements.txt      Python bağımlılıkları
│   └── simulasyon.html       Hazır, internetsiz çalışan uygulama
├── teslim/                   Paylaşılacak güncel PDF ve ZIP
├── kaynaklar/                Makaleler ve ilk gelen ZIP'in kopyası
├── araclar/                  İnceleme ve PDF kontrol yardımcıları
└── arsiv/                    Eski teslimler, ilk inceleme ve geliştirme çıktıları
```

## Çalışma kuralı

Geliştirmeyi `proje/` içinde yapın. Arayüz değişikliklerini `proje/arayuz/` içinde uygulayıp `proje/kod/simulasyon_paketle.py` ile hazır HTML'yi üretin. Raporu `proje/kod/ariza_rapor.py` üretir. `teslim/` bir çıktı klasörüdür; PDF'yi elle değiştirmek yerine kaynağından yeniden üretin.

Yeni sürüm yayımlarken eski teslimi `arsiv/teslimler/` altında sürüm adıyla saklayın. Ara ekran görüntülerini ve geçici inceleme çıktılarını ana klasöre bırakmayın. Güncel deney verisi ile tarihsel çıktıları karıştırmayın.

## Mevcut Python ortamıyla kontrol

Bu ana klasörde PowerShell açın:

```powershell
.\.inceleme-venv\Scripts\python.exe -m unittest discover -s proje\kod -v
.\.inceleme-venv\Scripts\python.exe proje\kod\teslim_kontrol.py
```

Arayüzü ve teslim paketini yenilemek için:

```powershell
.\.inceleme-venv\Scripts\python.exe proje\kod\simulasyon_paketle.py
.\.inceleme-venv\Scripts\python.exe proje\kod\teslim_paketle.py
```

Tam deney ve rapor üretimi için [proje rehberini](proje/README.md) okuyun. Python kurulumu yalnız yeniden hesaplama içindir; hazır PDF ve simülasyonu açmak için gerekmez.

`.inceleme-venv/` mevcut Python ortamıdır; Windows çalıştırma yolları bozulmasın diye yerinde tutulmuştur. `.impeccable/` geliştirme aracının yönettiği gizli önbellektir. Bu klasörler teslim paketine girmez.

Taşıma öncesi dosya özetleri ve eski/yeni konum eşleşmeleri `arsiv/tasima_*.json` dosyalarında saklanır. Taşınan 210 dosyanın içeriği düzenleme öncesinde SHA-256 ile doğrulandı.
