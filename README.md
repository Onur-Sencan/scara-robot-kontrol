# 4 Eksenli SCARA Robot Kontrol Sistemi

Ege Üniversitesi — Ege Meslek Yüksekokulu  
**Öğrenci:** Onur Şencan (19230000886)  
**Ders:** Algoritma ve Programlama (Final Sunumu: 08.07.2027, 13:00)

Bu depo; CNC Shield v3 ve Arduino Uno tabanlı 4 eksenli SCARA robotun seri port menülü gömülü yazılımını, Python/Tkinter masaüstü kontrol arayüzünü (`scara_control_gui.py`), başlatıcı dosyasını (`SCARA_Ac.bat`) ve proje raporunu içerir.

## Donanım ve Pin Eşleşmesi
- **Kontrol Kartı / Shield:** Arduino Uno + CNC Shield v3
- **Sürücüler:** X, Y, Z eksenlerinde A4988; A ekseninde HR4988SQ (A4988 uyumlu)
- **Servo Gücü:** 12V adaptör hattından LM2596 buck dönüştürücü ile 5.0V besleme (ortak GND)
- **EN:** D8
- **X Eksen:** STEP D2, DIR D5
- **Y Eksen:** STEP D3, DIR D6
- **Z Eksen:** STEP D4, DIR D7 (Z-klon jumper çıkarılmış)
- **A Eksen (Bağımsız):** STEP D12 (`SpnEn`), DIR D13 (`SpnDir`)

## Depo İçeriği
- `sketch_dec22a.ino` — 4 eksenli (`X`, `Y`, `Z`, `A`) seri port menülü Arduino yazılımı (`H`, `S`, `T`, `D` komutları)
- `scara_control_gui.py` — Python/Tkinter + `pyserial` kontrol arayüzü
- `SCARA_Ac.bat` — Arayüzü başlatmak için Windows betiği


## Kullanım
1. `sketch_dec22a.ino` dosyasını Arduino IDE ile Arduino Uno'ya yükleyin ve Seri Monitörü kapatın.
2. `pyserial` kurulu değilse `pip install pyserial` komutunu çalıştırın.
3. `SCARA_Ac.bat` (veya `python scara_control_gui.py`) ile arayüzü açın, ilgili COM portunu seçip **Baglan** butonuna basın.
4. Eksen hızlarını (`us`) kaydedip tek eksen (`S`) veya tüm eksenler (`T`) testlerini yapın.

## Geliştirme Notları
- Mekanik montaj, kayış/kasnak gerginliği, LM2596 5V kalibrasyonu ve servo entegrasyonu aşamalı commit'lerle bu depoya eklenecektir.
