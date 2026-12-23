# 🧹 File & Log Cleaner CLI

Belirli uzantılara, dosya yaşına veya boş (`0 byte`) olma durumuna göre gereksiz ve geçici dosyaları tarayan, raporlayan ve güvenli şekilde temizleyen hafif Python CLI aracı.

Varsayılan olarak **Dry-Run (Önizleme)** modunda çalışır; açıkça onay verilmedikçe hiçbir dosyayı silmez.

---

## ✨ Özellikler

- **Güvenli Varsayılan (`--dry-run`):** Dosyaları silmeden önce etkilenen listeyi ve açılacak toplam disk alanını gösterir.
- **Esnek Filtreleme:** Uzantı (`--ext`), minimum dosya yaşı (`--min-age-days`), boş dosya (`--empty`) ve alt klasör taraması (`--recursive`) desteği.
- **Çift Çıktı Formatı:** İnsan tarafından okunabilir konsol özeti veya otomasyon/script entegrasyonları için yapılandırılmış `--json` çıktısı.
- **Onay Mekanizması:** Gerçek silme (`--execute`) sırasında etkileşimli onay ister (CI/otomasyon için `-y` ile atlanabilir).
- **Sıfır Harici Bağımlılık:** Yalnızca Python standart kütüphanesi (`argparse`, `pathlib`, `dataclasses`, `unittest`) ile çalışır.

---

## 📁 Proje Yapısı

```text
file-log-cleaner/
├── cleaner/
│   ├── __init__.py
│   ├── scanner.py      # Dosya tarama, filtreleme ve silme mantığı
│   └── reporter.py     # Konsol tablosu ve JSON çıktı biçimlendirici
├── tests/
│   └── test_scanner.py # Birim testleri (unittest)
├── main.py             # CLI argüman ayrıştırıcı ve giriş noktası
└── README.md