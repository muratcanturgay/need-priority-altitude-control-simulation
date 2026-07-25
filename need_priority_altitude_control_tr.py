"""
İhtiyaç Önceliğine Dayalı Yükseklik Kontrol Sistemi Simülasyonu
PID kontrolcü + batarya (hedef değiştirme) + sıcaklık (kapasite sınırlama) katmanları

Senaryo: Bir hava aracı, hedef bir yükseklikte kalmaya çalışıyor. Sistem, yükseklik
hatasının yanı sıra kendi "sağlık" durumunu (batarya, motor sıcaklığı) da izliyor ve
gerekirse önceliğini kendi kararıyla değiştiriyor - tıpkı canlı bir organizmanın
karşılanmayan bir ihtiyaca öncelik vermesi gibi.

Kullanım: Aşağıdaki AGIR_YUK_TESTI değişkenini True/False yaparak iki farklı
senaryo (normal uçuş / stres testi) çalıştırabilirsin.
"""

import matplotlib.pyplot as plt

# =========================================================
# SENARYO AYARI: Normal uçuş mu, ağır yük stres testi mi?
# =========================================================
AGIR_YUK_TESTI = False   # True yaparsan, araç 3 kat daha ağır olur (stres testi)

# --- Fiziksel sabitler ---
dt = 0.1
kutle = 3.0 if AGIR_YUK_TESTI else 1.0
yercekimi = 9.8
ruzgar = -0.5

# --- PID kontrolcü katsayıları (deneyerek ayarlandı, bkz. README) ---
hedef_yukseklik = 10.0
Kp = 0.5
Kd = 1.0
Ki = 0.02

# --- Batarya (1. ihtiyaç katmanı: hedefi değiştirir) ---
batarya = 100.0
batarya_tuketim_hizi = 0.05
batarya_kritik_seviye = 20.0

# --- Sıcaklık (2. ihtiyaç katmanı: kapasiteyi sınırlar) ---
sicaklik = 20.0
isinma_katsayisi = 0.15
soguma_katsayisi = 1.5
sicaklik_kritik = 80.0
guvenli_itki_siniri = 11.0

# --- Başlangıç durumu ---
yukseklik = 0.0
hiz = 0.0
toplam_hata = 0.0

zaman_listesi = []
yukseklik_listesi = []
batarya_listesi = []
sicaklik_listesi = []
mod_listesi = []

zaman = 0.0
for adim in range(400):

    # --- İhtiyaç önceliği kontrolü: batarya kritikse hedefi değiştir ---
    if batarya < batarya_kritik_seviye:
        gecerli_hedef = 0.0
        if mod_listesi and mod_listesi[-1] == "normal":
            toplam_hata = 0.0   # mod değişiminde eski integral birikimini sıfırla
        mod = "acil"
    else:
        gecerli_hedef = hedef_yukseklik
        mod = "normal"

    # --- PID hesaplaması ---
    hata = gecerli_hedef - yukseklik
    toplam_hata = toplam_hata + hata * dt
    itki = yercekimi * kutle + Kp * hata - Kd * hiz + Ki * toplam_hata

    # --- Sıcaklık sınırlaması: donanımsal kısıt, PID'in isteğini geçersiz kılar ---
    if sicaklik > sicaklik_kritik:
        itki = min(itki, guvenli_itki_siniri)

    # --- Güvenlik: araç zaten yerde ve hedefi 0 ise, motoru tamamen kapat ---
    yerde_ve_guvende = (yukseklik <= 0.01 and gecerli_hedef == 0.0)
    if yerde_ve_guvende:
        itki = 0.0

    # --- Batarya tüketimi ---
    batarya = batarya - batarya_tuketim_hizi * abs(itki)
    batarya = max(batarya, 0.0)

    # --- Sıcaklık güncellemesi (ısınma - soğuma) ---
    sicaklik = sicaklik + isinma_katsayisi * abs(itki) - soguma_katsayisi
    sicaklik = max(sicaklik, 20.0)

    # --- Fizik: kuvvet -> ivme -> hız -> yükseklik ---
    net_kuvvet = itki - yercekimi * kutle + ruzgar
    ivme = net_kuvvet / kutle
    hiz = hiz + ivme * dt
    yukseklik = yukseklik + hiz * dt

    # --- Yer sınırı: araç yerin altına inemez ---
    if yukseklik < 0:
        yukseklik = 0.0
        hiz = 0.0

    zaman_listesi.append(zaman)
    yukseklik_listesi.append(yukseklik)
    batarya_listesi.append(batarya)
    sicaklik_listesi.append(sicaklik)
    mod_listesi.append(mod)
    zaman += dt

# =========================================================
# Belirli zaman noktalarındaki kesin değerleri yazdır
# =========================================================
kontrol_saniyeleri = [2, 5, 8, 10, 15, 20, 25, 30]
for s in kontrol_saniyeleri:
    indeks = int(s / dt)
    print(f"t={s}s -> Yükseklik={yukseklik_listesi[indeks]:.2f}, "
          f"Sıcaklık={sicaklik_listesi[indeks]:.2f}, "
          f"Batarya={batarya_listesi[indeks]:.2f}, Mod={mod_listesi[indeks]}")

# =========================================================
# Grafikler
# =========================================================
plt.figure()
plt.plot(zaman_listesi, yukseklik_listesi, label="Araç Yüksekliği")
plt.axhline(y=hedef_yukseklik, color='red', linestyle='--', label="Normal Hedef (10m)")
plt.xlabel("Zaman (saniye)")
plt.ylabel("Yükseklik (metre)")
plt.title("İhtiyaç Önceliğine Göre Yükseklik Davranışı")
plt.legend()
plt.grid(True)
plt.show()

plt.figure()
plt.plot(zaman_listesi, batarya_listesi, color='orange')
plt.axhline(y=batarya_kritik_seviye, color='red', linestyle='--', label="Kritik Seviye")
plt.xlabel("Zaman (saniye)")
plt.ylabel("Batarya (%)")
plt.title("Zamanla Batarya Tüketimi")
plt.legend()
plt.grid(True)
plt.show()

plt.figure()
plt.plot(zaman_listesi, sicaklik_listesi, color='purple')
plt.axhline(y=sicaklik_kritik, color='red', linestyle='--', label="Kritik Seviye")
plt.xlabel("Zaman (saniye)")
plt.ylabel("Sıcaklık (derece)")
plt.title("Zamanla Motor Sıcaklığı")
plt.legend()
plt.grid(True)
plt.show()
