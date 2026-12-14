# Öğrenci Kayıt ve Not Takip Sistemi

**2415G2002 Görsel Programlama Dönem Projesi** kapsamında Python ve Tkinter kullanılarak geliştirilmiş çok ekranlı masaüstü uygulamasıdır.

## Klasör Yapısı

```text
ogrenci_not_takip_sistemi/
├── main.py                     # Uygulama giriş noktası
├── models.py                   # Veri modeli, doğrulama kuralları ve StudentRepository
├── storage.py                  # JSON ve CSV dosya okuma/yazma işlemleri
├── theme.py                    # Ortak renk paleti ve ttk stil ayarları
├── ui_main.py                  # Ekran 1: Ana Kontrol Paneli (tk.Tk)
├── ui_form.py                  # Ekran 2: Öğrenci Kayıt ve Güncelleme Formu (Toplevel)
├── ui_list.py                  # Ekran 3: Not ve Öğrenci Listesi (Toplevel + Treeview)
├── ui_detail.py                # Ekran 4: Öğrenci Karne ve Başarı Analizi (Toplevel)
├── data/
│   ├── students.json           # Örnek JSON veri dosyası
│   └── ornek_ogrenciler.csv    # Örnek CSV dışa aktarım dosyası
├── screenshots/
│   ├── 01_ana_panel.png
│   ├── 02_ogrenci_kayit_formu.png
│   ├── 03_ogrenci_listesi.png
│   └── 04_ogrenci_karnesi.png
├── tests/
│   └── test_app.py             # Birim ve GUI entegrasyon testleri
└── PROJE_RAPORU.md             # 1-2 sayfalık kısa proje raporu
```

## Çalıştırma

Proje yalnızca Python standart kütüphanesini (`tkinter`, `json`, `csv`, `unittest`, `dataclasses`) kullanır; harici paket kurulumu gerektirmez.

```powershell
python main.py
```

## Testleri Çalıştırma

```powershell
python -m unittest discover -s tests -v
```
