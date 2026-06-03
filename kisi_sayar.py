import cv2
import threading
import time
import os
from datetime import datetime
from ultralytics import solutions

class RTSPAkimYakalayici:
    """RTSP yayınından en güncel kareyi gecikmesiz yakalayan sınıf"""
    def __init__(self, rtsp_adresi):
        self.cap = cv2.VideoCapture(rtsp_adresi)
        # RTSP için düşük gecikme ve buffer temizleme ayarları
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.durum, self.kare = self.cap.read()
        self.calisiyor = True
        self.thread = threading.Thread(target=self.guncelle, args=())
        self.thread.daemon = True
        self.thread.start()

    def guncelle(self):
        while self.calisiyor:
            if self.cap.isOpened():
                self.durum, gecici_kare = self.cap.read()
                if self.durum:
                    self.kare = gecici_kare
            time.sleep(0.01) # İşlemciyi yormamak için kısa bekleme

    def oku(self):
        return self.durum, self.kare

    def durdur(self):
        self.calisiyor = False
        self.cap.release()
def veriyi_dosyaya_yaz(giris_sayisi, cikis_sayisi):
	bugun = datetime.now().strftime("%Y-%m-%d")
	dosya_adi = f"sayim_{bugun}.csv"
	su_an = datetime.now().strftime("%H:%M:%S")
	if not os.path.exists(dosya_adi):
		with open(dosya_adi, "w", encoding="utf-8") as f:
			f.write("Zaman,Giris,Cikis\n")		
	with open(dosya_adi, "a", encoding="utf-8") as f:
		f.write(f"{su_an},{giris_sayisi},{cikis_sayisi}\n")
# 1. RTSP Adresinizi ve Sayım Bölgesini Tanımlayın
# Örnek format: "rtsp://username:password@ip_address:port/h264Preview_01_main"
RTSP_URL = "rtsp://simplertspserverip:8554/canli_mozaik"
# Kameranızın çözünürlüğüne göre bu koordinatları güncelleyin
bolge_noktalari = [(10, 700), (1000, 250)]

# 2. Akışı başlatın ve video özelliklerini alın
yayin = RTSPAkimYakalayici(RTSP_URL)
time.sleep(2) # Kameranın bağlanması için süre tanıyın

durum, ilk_kare = yayin.oku()
assert durum, "RTSP yayınına bağlanılamadı! Lütfen URL adresini ve ağınızı kontrol edin."
h, w, _ = ilk_kare.shape

# 3. ObjectCounter (Nesne Sayıcı) Bileşenini Başlatın
sayici = solutions.ObjectCounter(
    model="yolo11n.pt",       # Canlı yayın için en hızlı model (YOLO11 Nano)
    region=bolge_noktalari,   # Sayım yapılacak alan koordinatları
    classes=[0],              # Sadece insanları say (person)
    show=False,                # Canlı önizleme penceresini açar
	conf=0.20,
	iou=0.45,
)

print("Sayım işlemi başladı. Çıkmak için önizleme penceresinde 'q' tuşuna basın.")
kare_sayaci = 0
ATLAMA_ARALIGI = 3
islenmis_kare = None
son_giris = 0
son_cikis = 0
# 4. Canlı İşleme Döngüsü
while True:
    durum, frame = yayin.oku()
    if not durum or frame is None:
        continue
    # Kareyi sayım motoruna gönderin ve işlenmiş kareyi alın
    sonuc = sayici(frame)
    islenmis_kare = sonuc.plot_im
    guncel_giris = sonuc.in_count
    guncel_cikis = sonuc.out_count
	
	# Eğer sayılarda bir değişiklik olduysa yeni satır ekle
    if guncel_giris != son_giris or guncel_cikis != son_cikis:
        veriyi_dosyaya_yaz(guncel_giris, guncel_cikis)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Dosya Güncellendi -> Giriş: {guncel_giris} | Çıkış: {guncel_cikis}")
        son_giris = guncel_giris
        son_cikis = guncel_cikis
    # Not: solutions.ObjectCounter(show=True) kullanıldığında 
    # kütüphane otomatik olarak cv2.imshow penceresi açar.
    cv2.imshow("Canli Kamera Sayim Sistemi",islenmis_kare)
    # 'q' tuşuna basılırsa döngüden çık
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# 5. Kaynakları Kapatın
yayin.durdur()
cv2.destroyAllWindows()
