# Paralogy (v1.0)

Etkileşimli donut grafik, dahili hesap makineli hızlı giriş, bütçe takibi ve çoklu hesap yönetimi sunan; **Masaüstü (Python / PyQt5)** ve **Mobil (Android Kotlin / Jetpack Compose)** platformlarında aynı görsel kimlik (`#3378D0` Mavi) ve ortak veri yedekleme formatıyla çalışan açık kaynak kişisel finans uygulamasıdır.

---

## Proje Yapısı

| Klasör | Platform / Teknoloji | Açıklama |
| :--- | :--- | :--- |
| [`desktop-python-qt/`](desktop-python-qt/) | **Windows, Linux & macOS** (Python 3 + PyQt5) | Çapraz platform masaüstü uygulaması ve `.exe` / `.deb` / `.dmg` paketleme betikleri |
| [`mobile-kotlin/`](mobile-kotlin/) | **Android** (Kotlin / Jetpack Compose) | Modern Material 3 mobil uygulaması (`com.rahmanyazgan.paralogy`) ([detay](mobile-kotlin/README.md)) |
| [`shared/`](shared/) | **Ortak Tasarım & Şema** | Ortak tema renk token'ları, kategori tanımları ve `paralogy_backup_v1` JSON yedek şeması |

---

## Özellikler

- **Etkileşimli Donut Grafik & 16 Kategori Çemberi:** Merkezde toplam gelir/gider, çevresinde 15 varsayılan gider kategorisi (`Spor`, `Ev`, `Eğlence`, `Restoran`, `Giyim`, `Tuvalet malzemesi`, `Ulaşım`, `Araba`, `Hediyeler`, `Haberleşme`, `Sağlık`, `Evcil Hayvanlar`, `Gıda`, `Taksi`, `Faturalar`) ve kesişmeyen dilim bağlantı çizgileri. Herhangi bir ikona dokunarak tek adımda hızlı gider eklenebilir.
- **Dahili 4×4 Hesap Makinesi & Satır İçi Kategori Izgarası:** Tutar girerken doğrudan toplama, çıkarma, çarpma ve bölme işlemleri yapılabilir; `KATEGORİ SEÇİN` adımında 3 sütunlu kategori ızgarası ve yeni kategori oluşturmak için `+ EKLE` kartı açılır.
- **Detaylı İşlem Listesi & Anlık Arama (`🔍`):** Bakiye kapsülüne tıklandığında kategori gruplu açılır-kapanır listeye geçilir; bakiye eksiye düştüğünde kapsül otomatik kırmızıya döner. Üst bardaki arama kutusu not, kategori, hesap ve tutar üzerinde anında filtreleme yapar.
- **Çoklu Hesap, Transfer ve Esnek Dönem Filtreleri:** `Nakit`, `Ödeme Kartı` veya özel hesaplar arasında transfer (`⇄`), `Gün / Hafta / Ay / Yıl / Tümü` ve özel **Tarih Seçin (`📅`)** aralığı, özelleştirilebilir **Haftanın İlk Günü (`Pzt`/`Paz`)** ve **Ayın İlk Günü (`1–28`)**.
- **Bütçe Modu, Naklet & Yinelenen Kayıtlar:** Aylık bütçe hedefi belirlendiğinde donut grafik dışında bütçe ilerleme halkası gösterilir; önceki dönem bakiyesini devretme (`Naklet`) ve günlük/haftalık/aylık/yıllık otomatik yinelenen kayıtlar desteklenir.
- **Açık / Koyu Tema, Çift Dil (TR / EN) & 4 Haneli PIN Kilidi:** Göz yormayan koyu tema, dinamik Türkçe/İngilizce arayüz, çoklu para birimi (`₺ TRY`, `$ USD`, `€ EUR`, `£ GBP`) ve isteğe bağlı 4 haneli şifre koruması.
- **Desktop ↔ Mobil Ortak Yedekleme:** Yerel SQLite üzerinde çevrimdışı çalışır; **CSV dışa aktarma** ve iki platform arasında birebir uyumlu **JSON yedekleme / geri yükleme** destekler.

---

## Ekran Görüntüleri

<p align="center">
  <img src="images/preview.gif" alt="Paralogy Ekran Görüntüleri" width="380" />
</p>

<details>
<summary>Tüm Ekran Görüntülerini Göster (6 Görsel)</summary>

| | | |
| :---: | :---: | :---: |
| <img src="images/01_chart_light.png" width="230" alt="Açık Tema — Donut Grafik" /> | <img src="images/02_list_light.png" width="230" alt="Detaylı İşlem Listesi" /> | <img src="images/03_entry_grid.png" width="230" alt="Satır İçi Kategori Izgarası" /> |
| <img src="images/04_settings_hub.png" width="230" alt="Yönetim ve Ayarlar Paneli" /> | <img src="images/05_chart_dark.png" width="230" alt="Koyu Tema (Türkçe)" /> | <img src="images/06_chart_dark_en.png" width="230" alt="Koyu Tema (English)" /> |

</details>

---

## Kurulum ve Çalıştırma

### Windows (Python / PyQt5)

1. Bağımlılığı kurun:
   ```powershell
   pip install PyQt5
   ```
2. `desktop-python-qt/calistir.bat` dosyasına çift tıklayın veya terminalden başlatın:
   ```powershell
   cd desktop-python-qt
   python main.pyw
   ```
3. **Windows `.exe` Paketleme:**
   - PyInstaller (tek dosya): `python desktop-python-qt/build_exe_pyinstaller.py`
   - cx_Freeze: `python desktop-python-qt/build_exe_cxfreeze.py`

---

### Linux (Ubuntu / Debian)

- **`.deb` Paketi Oluşturup Kurma (Önerilen):**
  ```bash
  cd desktop-python-qt
  chmod +x build_deb.sh
  ./build_deb.sh
  sudo apt install ./paralogy_1.0_all.deb
  ```
- **Kaynak Koddan Çalıştırma:**
  ```bash
  sudo apt install python3 python3-pyqt5
  python3 desktop-python-qt/main.pyw
  ```

---

### macOS

```bash
pip3 install PyQt5 pyinstaller
cd desktop-python-qt
chmod +x build_dmg.sh
./build_dmg.sh
```

Oluşan `desktop-python-qt/paralogy_1.0_<arch>.dmg` dosyasını açıp **Paralogy.app** uygulamasını **Applications** klasörüne sürükleyerek kurabilirsiniz.

---

### Android (Kotlin / Jetpack Compose)

- **Tek Tıkla İmzalı Release APK (`apk_yap.bat`):**
  ```powershell
  cd mobile-kotlin
  .\apk_yap.bat
  ```
  Çıktı: `mobile-kotlin/com.rahmanyazgan.paralogy.apk`
- Alternatif olarak `mobile-kotlin/` klasörünü **Android Studio** ile açıp doğrudan derleyebilirsiniz.

---

## Testler

- **Masaüstü (Python):**
  ```powershell
  python -m unittest discover -s desktop-python-qt/tests -v
  ```
- **Mobil (Android):**
  ```powershell
  cd mobile-kotlin
  .\gradlew.bat testDebugUnitTest
  ```

---

## Lisans

Bu proje **GNU General Public License v3.0 (GPL v3)** ile lisanslanmıştır.
