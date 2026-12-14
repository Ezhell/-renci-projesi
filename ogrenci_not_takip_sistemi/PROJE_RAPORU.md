# Öğrenci Kayıt ve Not Takip Sistemi — Proje Raporu

**Ders:** 2415G2002 Görsel Programlama | Dönem Projesi (2026-2027 Güz Dönemi)  
**Teknoloji:** Python 3.14 + Tkinter / ttk (Standart Kütüphane)

---

## 1. Projenin Amacı

Bu projenin amacı; olay güdümlü programlama, arayüz bileşenlerinin doğru amaçlarla kullanımı, kullanıcı girişlerinin doğrulanması, hata yönetimi, dosya okuma/yazma ile veri kalıcılığı ve birden fazla pencere arasında anlamlı veri aktarımı konularını tek bir çalışır masaüstü uygulamasında birleştirmektir.

Uygulama, **Öğrenci Kayıt ve Not Takip Sistemi** olarak tasarlanmıştır. Kullanıcıların öğrenci bilgilerini ve vize/final notlarını kaydetmesine, ağırlıklı ortalama ve harf notunu otomatik hesaplamasına, kayıtları bölüm ve başarı durumuna göre filtrelemesine ve tüm verileri JSON/CSV dosyalarında saklamasına olanak tanır.

---

## 2. Uygulama Ekranları ve Çoklu Form Yapısı (4 Ekran)

| Ekran | Dosya / Sınıf | Görevi ve Ekranlar Arası Veri Aktarımı |
| :--- | :--- | :--- |
| **1. Ana Kontrol Paneli** | `ui_main.py` (`MainApplication` / `tk.Tk`) | Özet istatistik kartları (toplam öğrenci, genel ortalama, geçen/kalan sayısı, başarı oranı), hızlı erişim butonları, `Menu` çubuğu, kayıtlı öğrenciler `Listbox`'ı ve işlem geçmişi günlüğü. Listeden seçilen öğrenciyi Karne veya Düzenleme ekranına aktarır. |
| **2. Öğrenci Kayıt / Güncelleme Formu** | `ui_form.py` (`StudentFormWindow` / `tk.Toplevel`) | Yeni öğrenci ekler veya Liste/Karne ekranından aktarılan öğrenci numarasıyla formu önceden doldurarak güncelleme yapar. Canlı ortalama/durum önizlemesi sunar. |
| **3. Not ve Öğrenci Listesi** | `ui_list.py` (`StudentListWindow` / `tk.Toplevel`) | Tüm kayıtları `Treeview` tablosunda gösterir. Bölüm, durum ve metin araması ile filtreler; sütun başlıklarına göre sıralar; seçili öğrenciyi Düzenleme veya Karne ekranına aktarır. |
| **4. Öğrenci Ders Karnesi ve Analizi** | `ui_detail.py` (`StudentDetailWindow` / `tk.Toplevel`) | Aktarılan öğrencinin vize/final katkısını, harf notunu, devam durumunu, genel sınıf ve bölüm ortalamasıyla karşılaştırmasını gösterir. Doğrudan "Bu Kaydı Düzenle" ile Form ekranına geçebilir. |

Tüm ekranlar ortak `StudentRepository` sınıfına (`models.py`) gözlemci (callback) deseniyle bağlıdır; bir ekranda yapılan ekleme, güncelleme, silme veya dosya yükleme işlemi açık olan diğer tüm ekranları anlık olarak günceller.

---

## 3. Kullanılan Kontroller, Menüler ve Diyaloglar

- **Temel Kontroller:** `Label`, `Entry`, `Button`
- **Gelişmiş Kontroller:**
  - `ttk.Combobox`: Bölüm seçimi (`ui_form.py`) ve bölüm filtresi (`ui_list.py`)
  - `tk.Listbox`: Bölüme göre dinamik güncellenen ders seçimi (`ui_form.py`), ana panelde öğrenci özeti ve işlem geçmişi (`ui_main.py`)
  - `ttk.Treeview`: Renk kodlu (geçti/kaldı) ve sütunlara göre sıralanabilir öğrenci/not tablosu (`ui_list.py`)
  - `ttk.Radiobutton`: Öğrenim türü seçimi (Örgün / İkinci Öğretim) ve liste durum filtresi (Tümü / Geçti / Kaldı)
  - `ttk.Checkbutton`: Devam zorunluluğu kontrolü (işaretsizse ortalama ≥ 50 olsa bile `DZ` harf notu ve `Kaldı (Devamsız)` sonucu üretilir)
- **Menü Yapısı (`tk.Menu`):** `Dosya` (Aç, Kaydet, Farklı Kaydet, CSV İçe Aktar, CSV Dışa Aktar, Çıkış), `Ekranlar`, `Yardım` ve klavye kısayolları (`Ctrl+O`, `Ctrl+S`, `Ctrl+Q`).
- **Diyaloglar:** `messagebox.showinfo`, `messagebox.showwarning`, `messagebox.showerror`, `messagebox.askyesno`, `messagebox.askyesnocancel`, `filedialog.askopenfilename`, `filedialog.asksaveasfilename`.

---

## 4. Temel İşlevler, Doğrulama ve Dosya İşlemleri

- **Not Hesaplama:** $\text{Ortalama} = \text{Vize} \times 0.40 + \text{Final} \times 0.60$. Geçme sınırı `50.00`; harf notları `AA, BA, BB, CB, CC, DC, FF` ve devamsızlık durumunda `DZ` olarak hesaplanır.
- **Veri Doğrulama ve Hata Yönetimi (`try / except`):**
  - Boş alanların engellenmesi (`Öğrenci No`, `Ad Soyad`, `Bölüm`, `Ders`, `Vize`, `Final`).
  - Öğrenci numarasının 5-15 haneli rakam olması ve yeni kayıtta benzersizliği.
  - Ad Soyad alanında rakam kullanımının engellenmesi.
  - `float()` dönüşüm hatalarının (`ValueError`) yakalanması ve `0–100` sınır kontrolü.
- **Dosya Kalıcılığı (`storage.py`):**
  - Uygulama açılışında `data/students.json` otomatik yüklenir (yoksa örnek veri setiyle oluşturulur).
  - JSON kaydetme/açma ile birlikte Excel uyumlu (`utf-8-sig`) CSV dışa ve içe aktarma desteklenir.
  - Bozuk JSON veya hatalı CSV satırları `try / except` ile yakalanarak kullanıcıya anlaşılır hata penceresi gösterilir.

---

## 5. Test Edilen Durumlar ve Bilinen Eksikler

`tests/test_app.py` içinde 7 otomatik test senaryosu çalıştırılmış ve tamamı başarılı olmuştur (`Ran 7 tests in 0.265s - OK`):

1. **Ekleme ve Hesaplama Testi:** Geçerli öğrenci ekleme, ağırlıklı ortalama (`86.0 -> BA -> Geçti`) ve devamsız öğrenci (`DZ -> Kaldı (Devamsız)`) hesaplamaları doğrulandı.
2. **Hatalı Giriş Doğrulama Testi:** Boş alan, sayısal olmayan not (`"abc"`), sınır dışı not (`105`, `-5`), rakam içeren ad soyad ve mükerrer öğrenci numarası durumlarında `ValueError` üretildiği doğrulandı.
3. **Güncelleme ve Silme Testi:** Var olan öğrencinin notlarının güncellenmesi ve kaydın silinmesi test edildi.
4. **Filtreleme ve Özet İstatistik Testi:** Bölüm/durum/arama filtreleri ve genel ortalama hesaplaması doğrulandı.
5. **JSON Kalıcılık ve Hata Yönetimi Testi:** Kayıtların JSON dosyasına yazılıp tekrar okunması ve bozuk JSON dosyasında hata yakalanması test edildi.
6. **CSV Dışa/İçe Aktarım Testi:** CSV dosyası üretimi ve tekrar içe aktarımı doğrulandı.
7. **Çoklu Ekran ve Veri Aktarımı (GUI) Testi:** `MainApplication`, `StudentListWindow`, `StudentFormWindow` ve `StudentDetailWindow` açılarak formdan eklenen kaydın tablo ve ana panele anlık yansıması ile ekranlar arası veri aktarımı doğrulandı.

**Bilinen Eksikler / Geliştirme Önerileri:**
- Her öğrenci kaydı tek bir ders notunu tutmaktadır; ileride öğrenci başına birden fazla ders (transkript) ilişkisi eklenebilir.
- Harf notu aralıkları şu an sabittir; ders bazlı bağıl değerlendirme (çan eğrisi) seçeneği eklenebilir.
