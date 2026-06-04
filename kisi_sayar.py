import cv2
import threading
import time
import os
import json
from datetime import datetime,timedelta
from ultralytics import solutions
from collections import deque
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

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

son_kayit_gunu = datetime.now().strftime("%Y-%m-%d")
# giris cikis verilerini dosyaya yaz
def veriyi_dosyaya_yaz(giris_sayisi, cikis_sayisi):
	bugun = datetime.now().strftime("%Y-%m-%d")
	dosya_adi = f"sayim_{bugun}.csv"
	su_an = datetime.now().strftime("%H:%M:%S")
	if not os.path.exists(dosya_adi):
		with open(dosya_adi, "w", encoding="utf-8") as f:
			f.write("Zaman,Giris,Cikis\n")		
	with open(dosya_adi, "a", encoding="utf-8") as f:
		f.write(f"{su_an},{giris_sayisi},{cikis_sayisi}\n")
		
# Ayarları dosyadan yukle
def ayarlari_yukle():
	with open("ayarlar.json", "r", encoding="utf-8") as f:
		return json.load(f)
# ayarlarda verilen değerlere göre kontrol yap
def kurallari_kontrol_et(su_an):
    global son_giris_uyari_zamani, son_cikis_uyari_zamani
    limit_suresi = ayarlar["kontrol_periyodu_saniye"]
    cooldown_suresi = ayarlar["mail_cooldown_saniye"]
    eski_zaman_siniri = su_an - timedelta(seconds=limit_suresi)
    while giris_zamanlari and giris_zamanlari[0] < eski_zaman_siniri:
        giris_zamanlari.popleft()
    while cikis_zamanlari and cikis_zamanlari[0] < eski_zaman_siniri:
        cikis_zamanlari.popleft()
		
    son_giris_sayisi = len(giris_zamanlari)
    son_cikis_sayisi = len(cikis_zamanlari)
	
    if son_giris_sayisi >= ayarlar["maks_giris_siniri"]:
        if su_an - son_giris_uyari_zamani > timedelta(seconds=cooldown_suresi):
            konu = "Kamera Sistemi - Giriş Limiti Uyarısı!"
            mesaj = f"{ayarlar['uyari_mesaji_giris']}\nZaman: {su_an.strftime('%d.%m.%Y %H:%M:%S')}\nSon {limit_suresi//60} dakikadaki giriş sayısı: {son_giris_sayisi}"
            mail_gonder(konu,mesaj)
            son_giris_uyari_zamani = su_an
        print(f"[{su_an.strftime('%H:%M:%S')}] {ayarlar['uyari_mesaji_giris']} (Mevcut: {son_giris_sayisi})")
    if son_cikis_sayisi >= ayarlar["maks_cikis_siniri"]:
        if su_an - son_cikis_uyari_zamani > timedelta(seconds=cooldown_suresi):
            konu = "Kamera Sistemi - Çıkış Limiti Uyarısı!"
            mesaj = f"{ayarlar['uyari_mesaji_cikis']}\nZaman: {su_an.strftime('%d.%m.%Y %H:%M:%S')}\nSon {limit_suresi//60} dakikadaki çıkış sayısı: {son_cikis_sayisi}"
            mail_gonder(konu,mesaj)
            son_cikis_uyari_zamani = su_an
        print(f"[{su_an.strftime('%H:%M:%S')}] {ayarlar['uyari_mesaji_cikis']} (Mevcut: {son_cikis_sayisi})")
# mail gönderme fonksiyonu
def _mail_gonder_isci_fonksiyon(konu, mesaj_icerigi):
    try:
        msg = MIMEMultipart()
        msg['From'] = ayarlar["gonderen_mail"]
        msg['To'] = ayarlar["alici_mail"]
        msg['Subject'] = konu
        msg.attach(MIMEText(mesaj_icerigi, 'plain', 'utf-8'))
        server = smtplib.SMTP(ayarlar["smtp_server"], ayarlar["smtp_port"])
        server.starttls()
        server.login(ayarlar["gonderen_mail"], ayarlar["gonderen_sifre"])
        server.sendmail(ayarlar["gonderen_mail"], ayarlar["alici_mail"], msg.as_string())
        server.quit()
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Uyarı maili başarıyla gönderildi")
    except Exception as e:
        print(f"Mail gönderme hatası: {e}")
def mail_gonder(konu,mesaj_icerigi):
    if not ayarlar.get("mail_gonderilsin_mi",False):
        return
    isci = threading.Thread(target=_mail_gonder_isci_fonksiyon, args=(konu,mesaj_icerigi))
    isci.daemon = True
    isci.start()

ayarlar = ayarlari_yukle()

#zaman penceresi için kuyruk
giris_zamanlari = deque()
cikis_zamanlari = deque()

# Mail cooldown takibi için değişkenler
son_giris_uyari_zamani = datetime.min
son_cikis_uyari_zamani = datetime.min
# 1. RTSP Adresinizi ve Sayım Bölgesini Tanımlayın
# Örnek format: "rtsp://username:password@ip_address:port/h264Preview_01_main"
RTSP_URL = "rtsp://localhost:8554/canli_mozaik"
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
	

    su_an_dt = datetime.now()		
    su_anki_gun = su_an_dt.strftime("%Y-%m-%d")
    if su_anki_gun != son_kayit_gunu:
        sayici.in_count = 0
        sayici.out_count = 0
        giris_zamanlari.clear()
        cikis_zamanlari.clear()
        sayici.classwise_count.clear()
        onceki_giris = 0
        onceki_cikis = 0
    # Kareyi sayım motoruna gönderin ve işlenmiş kareyi alın
    sonuc = sayici(frame)
    islenmis_kare = sonuc.plot_im
	
    guncel_giris = sonuc.in_count
    guncel_cikis = sonuc.out_count
	
	# Eğer sayılarda bir değişiklik olduysa yeni satır ekle
    if guncel_giris != son_giris:
        for _ in range(guncel_giris - son_giris):
            giris_zamanlari.append(su_an_dt)
        veriyi_dosyaya_yaz(guncel_giris, guncel_cikis)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Dosya Güncellendi -> Giriş: {guncel_giris}")
        son_giris = guncel_giris
		
    if guncel_cikis != son_cikis:
        for _ in range(guncel_cikis - son_cikis):
            cikis_zamanlari.append(su_an_dt)
        son_cikis = guncel_cikis
        veriyi_dosyaya_yaz(guncel_giris, guncel_cikis)
		
    kurallari_kontrol_et(su_an_dt)
    print(sonuc)
    # Not: solutions.ObjectCounter(show=True) kullanıldığında 
    # kütüphane otomatik olarak cv2.imshow penceresi açar.
    cv2.imshow("Canli Kamera Sayim Sistemi",islenmis_kare)
    # 'q' tuşuna basılırsa döngüden çık
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# 5. Kaynakları Kapatın
yayin.durdur()
cv2.destroyAllWindows()
