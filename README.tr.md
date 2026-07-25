# İhtiyaç Önceliğine Dayalı Yükseklik Kontrol Sistemi

*(English version: [README.md](README.md))*

## Genel Bakış
Bu proje, hedef bir yükseklikte kalmaya çalışan, PID kontrolcülü bir hava aracını simüle ediyor — ama sistem sadece yükseklik hatasına değil, kendi "sağlık" durumuna (batarya seviyesi, motor sıcaklığı) da bakıyor ve kritik bir eşik aşıldığında **kendi kararıyla** önceliğini değiştiriyor. Tasarım, canlı sistemlerin karşılanmayan bir ihtiyaca (örn. hayatta kalma) önceliği kaydırma biçiminden esinleniyor.

## Kontrol Mimarisi

### Temel katman: PID yükseklik kontrolü
Standart bir Oransal-İntegral-Türevsel (PID) kontrolcü, yükseklik hatasını izleyip gereken itkiyi hesaplıyor:
- **P (Oransal):** anlık yükseklik hatasına tepki veriyor.
- **D (Türevsel):** dikey hıza göre tepkiyi yumuşatıp salınımı engelliyor.
- **I (İntegral):** sabit bir bozucu etkiden (simüle edilmiş rüzgar) kaynaklanan kalıcı hatayı sıfırlıyor.

Katsayılar deneyerek ayarlandı (Kp=0.5, Kd=1.0, Ki=0.02) — birkaç deneme değeri arasında aşım ve yerleşme süresi gözlemlenerek seçildi. Daha küçük bir Ki (0.02), daha büyük olandan (0.05) hem daha az aşım hem daha hızlı yerleşme sağladı — "daha agresif katsayı her zaman daha iyi değildir" bulgusunu gösteriyor.

### 1. İhtiyaç Katmanı — Batarya (hedef değiştirme)
Batarya kritik eşiğin altına inince, aracın hedef yüksekliği 10m'den 0m'ye (güvenli iniş) değişiyor. Geçiş anında integral terimi sıfırlanıyor, önceki hedeften kalan birikimin aşırı tepkiye (windup) sebep olmasını engelliyor.

### 2. İhtiyaç Katmanı — Sıcaklık (kapasite sınırlama)
İtki ısı üretiyor; ısı zamanla pasif olarak dağılıyor. Sıcaklık kritik eşiği aşarsa, sistem PID'in "istediğinden" bağımsız olarak izin verilen maksimum itkiyi sınırlıyor. Bu, donanımsal bir kısıtın yazılımın isteğini geçersiz kılması — batarya katmanının hedef değiştirme davranışından farklı bir müdahale türü.

### Güvenlik kapatması
Araç güvenle yere indiğinde ve o anki hedef 0 ise (yani zaten inmesi gerekiyorsa), motor tamamen kapanıyor — boşuna batarya tüketimini ve ısınmayı engelliyor.

## Sonuçlar

**Normal senaryo (kütle = 1.0):**
- Araç 10m'ye tırmanıyor, ayarlanan PID ile orada yerleşiyor.
- t≈15-16s civarında batarya kritik eşiği geçiyor; araç iniş moduna geçip t≈19s civarında düzgünce iniyor.
- Sıcaklık güvenli sınırlar içinde kalıyor (tepe ~27°, kritik eşik 80°) — termal katman hiç tetiklenmiyor.

**Stres testi (kütle = 3.0, `AGIR_YUK_TESTI = True`):**
- 3 kat daha ağır araç, havada durabilmek için çok daha fazla itki gerektiriyor, bu da sıcaklığın ~2 saniye içinde kritik eşiği geçmesine sebep oluyor.
- İtki sınırlaması, yerçekimini dengelemek için gereken itkinin altında bir üst sınır koyuyor — araç yüksekliği sürdüremiyor, neredeyse anında (~3s) iniyor.
- Bu, gerçekçi bir bulguyu ortaya koyuyor: bu motor/termal profil için 3 kat kütle artışı, sürdürülebilir uçuşu fiziksel olarak imkansız kılıyor — bu bir hata değil, geçerli bir tasarım sonucu.

## Kullanılan Araçlar
- Python 3 + Matplotlib

## Dosyalar
- `need_priority_altitude_control_en.py` / `need_priority_altitude_control_tr.py` — tam simülasyon (İngilizce/Türkçe yorum satırlarıyla). Senaryolar arasında geçiş için en üstteki `HEAVY_LOAD_TEST` / `AGIR_YUK_TESTI` değişkenini değiştir.
- `plots_normal/` — normal senaryo için yükseklik, batarya ve sıcaklık grafikleri
- `plots_stress_test/` — stres testi senaryosu için yükseklik, batarya ve sıcaklık grafikleri
