# Elektrikli kasalı motosiklet kontrol ünitesi: donanım mimarisi

Sürüm: 1 (23 Aralık 2026). Durum: **onaylandı**, şema çizimi başlamadı.
Kapsam: yalnızca 48 / 60 / 72 V akülü elektrikli kasalı motosikletler.

## Varsayımlar

Bunlar ayrıca belirtilmedi, kabul edildi. Yanlış olan varsa tasarım değişir.

| Konu | Kabul |
|---|---|
| Kasa kapasitesi | 500 kg'a kadar |
| Pazar | Türkiye |
| Adet | 5 prototip, ardından 100+ seri |
| Üretici | JLCPCB (PCB + dizgi) |
| Araç arayüzü | Sürücüde "elektrikli kilit" (kontak) girişi ve geri vites sinyali var |

## Genel yapı

İki PCB ve hazır alınan su geçirmez dış birimler:

- **Ana kart:** 6 katman, yaklaşık 160 × 110 mm. Güç, işlemciler, LTE, ses. Alüminyum IP67 kutuda; anten tarafı plastik.
- **Gidon kartı:** 4 katman, küçük. Parmak izi, NFC, tuş takımı, SOS/iptal düğmesi, hareket sensörü, uyarı LED'i.
- **Dış birimler:** 4 yük hücresi, geri görüş kamerası + ekran, alarm kamerası, korna hoparlör, ultrasonik hoparlör, mikrofon, antenler.

Tek ana kart seçildi, çünkü titreşimde en sık arızalanan yer kartlar arası konnektörlerdir.

```
Akü 36–90 V ─ DC sigorta ─ ters kutup ─ TVS ─ 95 V kesici ─┬─ LM5164 → 5 V (hep açık)
                                                           └─ LM5146 → 12 V (gerektiğinde)
12 V ─ BQ24650 ─ LTO yedek pil ─┐
5 V ────────────────────────────┴─ TPS2121 ─ 3,8 V LTE / 3,3 V STM32
STM32U575 (güvenlik, hep açık) ── UART ── RV1106 modülü (kamera, yalnızca gerektiğinde)
```

İş bölümü: **STM32 güvenlik görevlerini tek başına yürütür** (devrilme, acil arama, çalıştırma kilidi, enerji).
Linux tabanlı kamera işlemcisi çökerse veya kapalıysa acil durum işlevleri etkilenmez.

## Parça seçimleri

Stoklar 23 Aralık 2026'da jlcsearch üzerinden okundu; sipariş öncesi yenilenmeli.

| İşlev | Seçim | JLC stoku | Neden |
|---|---|---|---|
| Ana denetleyici | STM32U575VGT6 | 821 | Düşük uyku akımı, −40…85 °C |
| Kamera işlemcisi | Luckfox Core1106 (RV1106G3) lehimlenebilir modül | çip: 1844 | 1 TOPS yapay zekâ, H.264/H.265; DDR yerleşimi gerekmez |
| Hücresel | SIMCom A7672E-FASE | 1196 | LTE B1/3/5/7/8/20 + GSM 900/1800, ses |
| Konum | u-blox MAX-M10S | 1430 | Arama sırasında da bağımsız çalışır |
| Devrilme | LSM6DSV32X + LIS2DUX12 | 3944 / 4712 | İki farklı sensör birbirini doğrular |
| Yük ölçüm | ADS124S08 | 3852 | 4 hücreyi ayrı okur; dengesiz yükü de görür |
| Hep açık besleme | LM5164 (100 V) | 4349 | Çok düşük boşta akım |
| 12 V besleme | LM5146 (100 V) | 1086 | Yaklaşık 40 W |
| Yedek pil şarjı | BQ24650 | 5102 | Gerilimi ayarlanabilir, LTO'ya uyar |
| Kaynak seçici | TPS2121 | 27029 | Kesintisiz geçiş |
| LTE beslemesi | TPS63020 | 19623 | LTO'nun tüm gerilim aralığında çalışır |
| Ses | TAS5825P | 2786 | Korna hoparlörü sürecek güç |
| NFC | PN7160 | 1457 | Düşük güçte kart algılama |
| Bluetooth | ESP32-C6-MINI-1 | 2096 | Telefonla açma |

Elenenler: **LTC7801** (140 V, teknik olarak daha iyi; 10 adet, ~18 $), **LM5169** (120 V; 6 adet),
**ESP32-P4** ve **AHD kamera çözücü çipleri** (JLC aramasında bulunamadı).

## Özellik kararları

1. **Ağırlık:** Kasa ile şasi arasına 4 adet IP68 paslanmaz yük hücresi. Kesin değer araç dururken alınır; sürüşte
   ivmeölçerle süzülmüş yaklaşık değer gösterilir. Hedef ±%2–3 (prototipte doğrulanacak). Mekanik bağlantı kiti şarttır.
2. **Çalıştırma:** Kapasitif parmak izi. Yedekler: NFC kart, PIN, telefon (Bluetooth) ve **elektronikten bağımsız mekanik anahtar**.
   Kilit yalnızca araç dururken devreye girer; seyir hâlinde yazılım hatası dahil hiçbir durumda motor kesilmez.
3. **Geri görüş:** Hazır AHD kamera doğrudan su geçirmez ekrana gider; kart yalnızca geri vites sinyaliyle beslemeyi açar.
   Görüntü işlemciye bağlı değildir, gecikme ve açılış süresi yoktur.
4. **Devrilme:** Açı + darbe + hareketsizlik birlikte aranır → sesli soru ve 30 sn geri sayım → iptal edilmezse yakınlara
   SMS + konum + sesli arama. SOS düğmesi de yalnızca yakınları arar. **112 bu sürümde devre dışıdır.**
5. **Hayvan kovucu:** 18–25 kHz taramalı ultrasonik + 2–8 kHz duyulabilir ses + çakar ışık; düğmeyle, süre sınırlı.
   Yalnızca tek frekanslı ultrasona güvenilmedi: literatürde sonuçlar tutarsız ve hayvanlar alışıyor. "Kesin kovar" vaadi verilmemeli.
6. **Alarm:** Sarsıntı veya hareket → kamera açılır → insan algılanırsa siren, kayıt ve telefona görüntü. 2 USB kamera girişi.
   Akü sökülmesi ayrı bir alarmdır.
7. **Enerji:** Aşağıda.

## Enerji hesabı

Tahmindir; prototipte ölçülecek. LTE bekleme akımı benzer sınıftaki bir modülün belgesinden alındı.

| Durum | Sonuç |
|---|---|
| Alarm modu (günde 10 kamera olayı dahil) | Yaklaşık 0,9 Wh/gün |
| 30 günde aküden çekilen | 48 V 20 Ah'de ~%3, 60 V 45 Ah'de ~%1 |
| Yedek pil | 2S2P LTO, 14,4 Wh; kullanılabilir ~10 Wh |
| Acil senaryo (20 dk arama + 2 dk siren) | ~1,2 Wh |
| Kalanla konum takibi | Yaklaşık 3–4 hafta |

LTO seçildi, çünkü soğukta şarja ve çok sayıda çevrime dayanır (satıcı verilerinde 10.000+ çevrim).
Ana akü düşük gerilim eşiğine inince ünite ana aküyü bırakır ve yalnızca yedekle çalışır.

## Gerilim aralığı

| Paket | Tam dolu |
|---|---|
| 72 V kurşun asit | 88,8 V |
| 72 V LFP (24S) | 87,6 V |
| 72 V NMC (20S) | 84,0 V |
| 48 V alt sınır | ~36–42 V |

LM5164 ve LM5146'nın mutlak sınırı 100 V'tur; marj dardır. Bu nedenle 200 V MOSFET'li bir kesici 95 V üzerinde girişi ayırır,
bu sırada ünite yedek pilden çalışır. Bu blok ilk doğrulanacak devredir.

## Gözden kaçan elektrikli araç riskleri

1. **Geri kazanımlı fren + BMS kesmesi:** BMS aküyü ayırdığında motor hattı 100 V'u aşabilir. Önlem: 95 V kesici.
2. **DC sigorta:** Sıradan araç sigortaları 32–58 V DC içindir; 72 V'ta ark söndüremeyebilir. En az 125 V DC sigorta kullanılacak.
3. **60 V üstü dokunma riski:** Tam dolu 60/72 V paket, yaygın 60 V DC güvenli gerilim sınırını aşar. Kartta ayrı yüksek gerilim bölgesi ve sıvı koruması olacak.
4. **Kaza sonrası gaz:** Devrilen araçta motor dönmeye devam edebilir. Devrilme kesinleşip araç durunca sürüş izni kapatılır.
5. **Akü yangını:** Akü kutusuna 2 sıcaklık sensörü girişi eklendi; ısınma alarm üretir.
6. **Motor sürücüsü gürültüsü:** Yük hücresi, ses ve GNSS'i bozar. Ekranlı kablo, diferansiyel ölçüm, tek noktadan toprak.
7. **Akü hırsızlığı:** Bu araçlarda akü değerli parçadır; sökülme alarmı yedek pille çalışır.
8. **Sessiz araç:** Yaya uyarı sesi aynı hoparlörle, ek donanımsız sağlanabilir.

## Yasal (hukuki doğrulama gerekir)

- **112:** Bu sürümde yok; ne otomatik ne düğmeyle aranır. Aynı LTE modülü yeterli olduğu için ileride donanım değişmeden
  eklenebilir. Kişisel bir cihazın 112'yi kendiliğinden aramasına dair açık bir kural bulunamadı; eklenmeden önce hukuki görüş gerekir.
- **SIM / IMEI:** Turkcell duyurusuna göre bazı M2M cihaz türlerinde birebir IMEI–SIM eşleştirmesi 1 Nisan 2026'da başladı. Operatörle netleştirilmeli.
- **KVKK:** Parmak izi verisi yalnızca sensörde kalır, buluta gitmez. Kamera için aydınlatma metni gerekir.
- **Belgelendirme:** CE/RED, araç EMC (ECE R10) ve radyo ekipmanı siber güvenlik şartları (EN 18031) incelenmeli.

## Açık doğrulamalar

Yerleşim (PCB) başlamadan kapanmalı:

- [ ] 95 V kesici: 150 V darbe testi
- [ ] Core1106 / RV1106 çalışma sıcaklığı aralığı (belge bulunamadı)
- [ ] A7672E-FASE ile Türk operatörlerinde VoLTE sesli arama
- [ ] IP67 parmak izi modülü: yaygın R503 yalnızca IP65
- [ ] Hedef araçların sürücü bağlantı şeması; kablo renkleri ve sinyal seviyeleri markaya göre değişiyor
- [ ] LTO hücre veri sayfası ve seri üretim tedarikçisi

## Kaynaklar

- [LM5164](https://www.ti.com/lit/ds/symlink/lm5164.pdf), [LM5146](https://www.ti.com/lit/ds/symlink/lm5146.pdf), [LTC7801](https://www.analog.com/en/products/ltc7801.html), [LM5169-Q1](https://www.ti.com/product/LM5169-Q1)
- [Core1106](https://www.waveshare.com/core1106.htm), [A7672 bant listesi](https://www.rbtronic.com.ua/simcom/LTE/A7672/A7670_SIM7070_A7672X_Series_Compatible_Design_V1.02.pdf), [EG915N bekleme akımı](https://developer.quectel.com/wp-content/uploads/2024/09/Quectel_EG915N_Series_QuecOpen_Hardware_Design_V1.1.pdf)
- [LTO hücre](https://www.acada.eu/en/shop/200226-battery-cell-lto-24v-1500mah-weldable-40549/document/226), [R503](https://www.adafruit.com/products/4651)
- [Ses ile caydırma, 2024](https://informahealthcare.com/doi/full/10.1080/09524622.2024.2377552), [Alışma etkisi](https://www.mdpi.com/2673-4133/6/4/79)
- [Turkcell M2M duyurusu](https://www.turkcell.com.tr/hakkimizda/duyurular/btk-yeni-m2m-duzenlemeleri), [Araç içi 112 yönetmeliği](https://www.alomaliye.com/2016/08/19/112-tabanli-arac-ici-acil-cagri-sistemleri/)
