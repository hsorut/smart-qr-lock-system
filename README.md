# QR Kod ile Kapı Açma Sistemi (Raspberry Pi)

Bu proje, bir Raspberry Pi ve kamera modülü kullanarak, belirli bir QR kodu tanıyıp doğruladığında servo motor ile bir kapı kilidini açan bir erişim kontrol sistemidir.

Tüm mantık (kamera, QR kod tanıma ve GPIO kontrolü) tek bir Python betiği üzerinden Raspberry Pi'de çalışır.

# Donanım Gereksinimleri

* Raspberry Pi (Zero W, 3, 4 vb.)
* Pi Kamera Modülü (veya USB Web Kamerası)
* **Servo Motor** (Örn: SG90 veya MG90S)
* **Harici 5V Güç Kaynağı** (Servo motor için, örn: 5V adaptör veya 4'lü kalem pil kutusu)
* Jumper Kablolar
* SD Kart (Raspberry Pi OS yüklü)

# Yazılım Gereksinimleri

* **Python 3**
* **Python Kütüphaneleri:**
    * `opencv-python-headless`
    * `numpy` (OpenCV'nin bağımlılığı)
    * `RPi.GPIO`

---

# Kurulum ve Hazırlık

## FAZ 1: Bilgisayar Hazırlığı (Yazılım)

1.  **Raspberry Pi OS'i Hazırla:**
    * `sudo apt update && sudo apt upgrade` komutları ile sistemi güncelleyin.

2.  **Kamerayı Etkinleştir (Pi Kamera kullanıyorsanız):**
    * Terminali açın ve `sudo raspi-config` komutunu çalıştırın.
    * **Interface Options** -> **Camera** seçeneğini "Enable" (Etkinleştir) yapın ve Pi'yi yeniden başlatın.

3.  **Gerekli Python Kütüphanelerini Yükle (Kritik Adım):**
    * Pi üzerindeki Terminal'i açın.
    * Şu komutu çalıştırın:
    ```sh
    pip install opencv-python-headless numpy RPi.GPIO
    ```
    * **Neden?** `opencv-python` kamerayı yönetmek ve QR kodu tanımak için, `RPi.GPIO` ise servo motoru kontrol etmek için gereklidir.

## FAZ 2: Devre Kurulumu (Donanım)

**KRİTİK UYARI: Servo motorlar, Raspberry Pi'nin sağlayabileceğinden daha fazla akım çeker. Servoyu ASLA Pi'nin 5V pininden beslemeyin. Harici bir 5V güç kaynağı kullanın.**


1.  **Kamerayı Bağla:**
    * Pi **kapalıyken** kamera şerit kablosunu Pi üzerindeki "CAMERA" portuna bağlayın.

2.  **Servo Motoru Bağla:**
    * Servonun 3 kablosu vardır: Sinyal (Turuncu/Sarı), VCC (Kırmızı), GND (Kahverengi/Siyah).
    * **Sinyal (Turuncu/Sarı) Kablosu** -> Raspberry Pi **GPIO 18** pinine (veya koddaki `SERVO_PIN` değeri).
    * **VCC (Kırmızı) Kablosu** -> Harici 5V Güç Kaynağının **(+) Artı** ucun.
    * **GND (Kahverengi/Siyah) Kablosu** -> Harici 5V Güç Kaynağının **(-) Eksi** ucuna.

3.  **Ortak Toprak (Common Ground - Zorunlu):**
    * Devrenin sinyal referansının çalışması için **Harici 5V Güç Kaynağının (-) Eksi** ucundan bir kablo daha çekip bunu Raspberry Pi'nin **GND** pinlerinden birine bağlayın.
    * Bu adım atlanırsa servo çalışmaz.

## FAZ 3: Geçerli QR Kodun Oluşturulması

1.  Bu projenin çalışması için `kapi_kilidi.py` dosyasındaki `DOGRU_KOD` değişkeniyle eşleşen bir QR koda ihtiyacınız var.
2.  Varsayılan kod: `IEEE_DEU_SPS_GIRIS`
3.  İnternetteki ücretsiz QR kod oluşturucu sitelerinden birine gidin.
4.  Metin (Text) bölümüne `IEEE_DEU_SPS_GIRIS` yazarak bir QR kod oluşturun.
5.  Bu kodu ya yazdırın ya da telefonunuzun ekranında açın.
6.  (İsteğe bağlı) Kendi gizli kodunuzu kullanmak için `kapi_kilidi.py` dosyasındaki `DOGRU_KOD = "..."` satırını değiştirin ve o metne ait yeni bir QR kod oluşturun.

## FAZ 4: Python Betiğini Çalıştırma

1.  `kapi_kilidi.py` dosyasını Pi'nize kopyalayın.
2.  Terminali açın ve `cd` komutu ile `kapi_kilidi.py` dosyasının bulunduğu klasörün içine gidin.
3.  Şu komutu yazarak programı başlatın:
    ```sh
    python kapi_kilidi.py
    ```

## FAZ 5: Projeyi Test Etme

1.  Programı başlattıktan sonra "Kamera hazır. QR Kod bekleniyor..." mesajını göreceksiniz.
2.  Oluşturduğunuz QR kodu kameraya gösterin.
3.  Kod algılandığında, terminalde "Kod algılandı: IEEE_DEU_SPS_GIRIS" ve ardından "KOD DOĞRU!" yazdığını göreceksiniz.
4.  Servo motor, kilidi açmak için `ACIK_ACI` (90°) konumuna dönecek.
5.  `KAPI_ACIK_SURESI_SN` (5 saniye) bekledikten sonra, servo otomatik olarak `KAPALI_ACI` (0°) konumuna geri dönecektir.