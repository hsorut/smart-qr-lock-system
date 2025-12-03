import cv2
import RPi.GPIO as GPIO
import time

# --- Ayarlar ---
KAMERA_INDEKSI = 0         
SERVO_PIN = 18             
DOGRU_KOD = "IEEE_DEU_SPS_GIRIS" 

# --- Servo Açı Ayarları ---
KAPALI_ACI = 0
ACIK_ACI = 90
KAPI_ACIK_SURESI_SN = 5 

def setup_gpio():
    """GPIO pinlerini ve PWM'i ayarlar."""
    GPIO.setmode(GPIO.BCM) 
    GPIO.setup(SERVO_PIN, GPIO.OUT)
    
   
    pwm = GPIO.PWM(SERVO_PIN, 50)
    pwm.start(0) 
    print("GPIO ve Servo PWM ayarlandı.")
    return pwm

def set_angle(pwm, angle):
    """Servo motoru belirtilen açıya getirir."""
    # Bu formül, 50Hz PWM için standart %2 (0°) ile %12 (180°) aralığına göredir
    duty_cycle = (angle / 18.0) + 2.0
    
    GPIO.output(SERVO_PIN, True)
    pwm.ChangeDutyCycle(duty_cycle)
    print(f"Servo Açı: {angle}° (Duty Cycle: {duty_cycle:.2f})")
    time.sleep(1) 
    
    
    GPIO.output(SERVO_PIN, False)
    pwm.ChangeDutyCycle(0)

def main():
    pwm = setup_gpio()
    
    
    set_angle(pwm, KAPALI_ACI)

    
    kamera = cv2.VideoCapture(KAMERA_INDEKSI)
    if not kamera.isOpened():
        print(f"HATA: Kamera ({KAMERA_INDEKSI}) başlatılamadı.")
        print("Kameranın bağlı olduğundan ve raspi-config'den etkinleştirildiğinden emin olun.")
        GPIO.cleanup()
        return

    qrDetector = cv2.QRCodeDetector()
    print("Kamera hazır. QR Kod bekleniyor... (Çıkış için CTRL+C)")

    kilit_acik = False
    son_acma_zamani = 0

    try:
        while True:
            # Kameradan bir kare oku
            basari, kare = kamera.read()
            if not basari:
                print("HATA: Kameradan kare okunamadı.")
                time.sleep(1)
                continue

            # QR kodu algıla ve çöz
            # data = çözülen metin, bbox = kodun köşe koordinatları
            data, bbox, _ = qrDetector.detectAndDecode(kare)

            if data:
                print(f"Kod algılandı: {data}")
                
                
                if data == DOGRU_KOD and not kilit_acik:
                    print(f"KOD DOĞRU! Eşleşme sağlandı: {data}")
                    print("Kapı açılıyor...")
                    set_angle(pwm, ACIK_ACI)
                    
                    kilit_acik = True
                    son_acma_zamani = time.time()
                
                elif data != DOGRU_KOD:
                    print("GEÇERSİZ KOD! Erişim reddedildi.")
                    
                
            
            if kilit_acik and (time.time() - son_acma_zamani > KAPI_ACIK_SURESI_SN):
                print("Kapı kapatılıyor...")
                set_angle(pwm, KAPALI_ACI)
                kilit_acik = False
                
                time.sleep(2) 
            
            # (İsteğe bağlı) Görüntüyü ekranda göstermek için:
            cv2.imshow("Kamera Akisi", kare)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except KeyboardInterrupt:
        print("\nProgram kullanıcı tarafından sonlandırıldı.")
    finally:
        # Program kapanırken her şeyi temizle
        print("Temizlik yapılıyor... Servo kapatılıyor.")
        set_angle(pwm, KAPALI_ACI)
        pwm.stop()
        GPIO.cleanup()
        kamera.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()