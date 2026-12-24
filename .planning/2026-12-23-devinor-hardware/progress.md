# Progress

## 2026-12-23
- 5 skill kuruldu, MCP durumu ve parça stokları kontrol edildi, mimari taslağı yazıldı.
- Mimari ve MCP onaylandı; 112 devre dışı bırakıldı. MCP sunucusu EasyEDA olmadan denendi, açılıyor.
- Şema çizimi başlamadı. Sonraki adım: yerel oturumda köprü bağlantısı.
- Varsayılan dal `main` oldu; tüm çalışma bu dalda sürer. Eski kopyalar yeniden indirilmeli.

## 2026-12-24
- MCP sunucusu Docker'a taşındı; Linux'ta uçtan uca denendi. Windows ve gerçek EasyEDA ile henüz denenmedi.
- GitHub işlemleri kullanıcı isteğiyle bir süre askıdaydı; aynı gün kullanıcı isteğiyle yeniden açıldı, çalışma `main` dalına gönderiliyor.
- Windows'ta denendi: konteyner kuruldu, 49620 portu Windows'tan erişilebilir, MCP sunucusu 119 araçla yanıt veriyor. Bu bilgisayarda Docker Desktop yok; Docker WSL Ubuntu içinde, PATH'teki bir `docker.cmd` sarmalayıcısı üzerinden çalışıyor.
- Köprü gerçek EasyEDA Pro 4.1.128 ile doğrulandı: `easyeda_bridge_status` `connected: true`. Eklenti yüklendikten sonra "Disabled" geliyor; Extensions Manager → Installed içinde "Enabled" yapılıp Config sekmesinde "Allow interactive with external" işaretlenmeli. Menü: Advanced → MCP Bridge; otomatik bağlanma açık.
- Şema: güç girişi ve 95 V kesici çizildi (33 parça, 19 ağ, 72 pin). ERC 0 hata, 8 uyarı; hepsi aynı telde tekrarlanan ad etiketi. Diskteki dosyadan çıkarılan ağlar planla aynı. Görüntü: `docs/schematic/p01-power-input-95v.png`.
- Şema: besleme ve yedek pil çizildi, 4 yeni sayfa (P2 5 V, P3 12 V, P4 LTO şarjı, P5 kaynak seçici + 3,3 V + 3,8 V; 141 parça). EasyEDA'nın ürettiği ağ listesi elle yazılmış listeyle aynı. ERC 0 hata, 9 uyarı: 8'i P1'deki eski ad etiketleri, 1'i MCU bekleyen `PWR12_EN`. Diskteki dosyalar canlı şemayla aynı. Görüntüler: `docs/schematic/p02`…`p05`.
- Şema: STM32, sensörler ve araç arayüzü çizildi, 5 yeni sayfa (P6 STM32 ve bellek, P7 hareket ve akü sıcaklığı, P8 yük ölçümü, P9 kontak ve kilit, P10 12 V çıkışlar ve gidon hattı; 159 parça). Toplam 333 parça, 213 ağ; EasyEDA'nın ağ listesi elle yazılmış listeyle aynı. ERC 0 hata, 31 uyarı: 23'ü LTE/GNSS/kamera/ses sayfasını bekleyen STM32 hatları, 8'i P1'deki eski ad etiketleri. STM32 bacak işlevleri ST'nin bacak dosyasıyla denetlendi. P1–P5 dosyaları değişmedi. Görüntüler: `docs/schematic/p06-stm32.png`, `docs/schematic/p07-motion-battery-temperature.png`, `docs/schematic/p08-load-cells.png`, `docs/schematic/p09-key-lock.png`, `docs/schematic/p10-12v-outputs-handlebar.png`.
- ERC uyarıları giderildi: P1'de 8 tel tek ad etiketiyle yeniden çizildi, P6'da henüz kullanılmayan 23 STM32 bacağı bağlantısız işaretlendi. ERC 0 hata, 0 uyarı.
- P1–P10 ngspice ile denendi; devre EasyEDA'nın ağ listesinden kuruldu. 64 deneme geçti, 2 kaldı, 17 bilgi. Güç çipleri davranış modeli, yazılım yok, gerçek kartta ölçüm yok. Rapor: `docs/simulation-report.html`.
- Simülasyonun bulduğu 3 hata şemada düzeltildi: C134 470 µF (P5, VSYS), D11 SMAJ100A → SMAJ90A (P9), R123 4,7 kΩ + C135 4,7 µF (P2/P3, EN_12V). Toplam 336 parça, 191 ağ. Düzeltmelerden sonra bütün denemeler yinelendi, ERC temiz, P2–P10 disk dosyaları canlı şemayla aynı.
- Deneme betikleri `simulation/` klasöründe; ngspice `devinor-ngspice` konteynerinde.
- Şema: LTE, GNSS, kamera modülü ve ses çizildi, 5 yeni sayfa (P11 LTE ve SIM, P12 GNSS, ses kodlayıcı ve mikrofon, P13 kamera modülü, P14 kamera beslemesi ve USB, P15 yükselteç ve siren beslemesi; 157 parça). P6'daki 23 hat bağlandı. Toplam 493 parça, 319 ağ; EasyEDA'nın ağ listesi elle yazılmış listeyle aynı, tek uçlu ağ yok. ERC: 1 kayıt, U27'nin ayak izi yok (PCB adımında çizilecek). P6 ve P11–P15 disk dosyaları canlı şemayla aynı; P1–P5 ve P7–P10 değişmedi.
- Yedek pil + siren + LTE benzetimi yapıldı (`simulation/sim_siren.py`, `sim_siren2.py`); eşikler `findings.md` içinde ve P15 notunda. P11–P15'in geri kalanı benzetimde denenmedi.
- U27 kamera modülünün ayak izi çizildi (112 bacak, 30×30 mm, 1,00 mm aralık, ortada 24×24 mm boşluk). ERC 0 kayıt.
- P11–P15 simülasyonda denendi; 3 tasarım hatası bulundu ve şemada düzeltildi: SIM koruması D18 SMF05C → D18 + D27 USBLC6-2SC6 (P11), anten besleme direnci R133'e paralel R160 47 Ω (P12), siren çeviricisi C212 220 µF + R157 4,3 kΩ + C210 68 nF + C211 1 nF (P15). Yeni devrelerde 39 deneme geçti, 2 bilgi.
- P1–P10 denemeleri yeni ağ listesiyle yinelendi: 64 geçti, 2 kaldı (önceden bilinen sınır durumları), 17 bilgi. Toplam 496 parça, 319 ağ; ERC 0, ağ listesi planla aynı, disk doğrulandı. Gerçek kartta ölçüm yok.
- Çalışma GitHub'a gönderildi (`main`): EasyEDA projesi `hardware/devinor-main-board`, sayfa görüntüleri `docs/schematic`, rapor `docs/simulation-report.html`.
- Simülasyon kodu, yorumlar ve bütün dosya ve klasör adları İngilizceye çevrildi; gereksiz yorumlar silindi. EasyEDA projesinin adı `devinor-main-board` oldu (496 parça, 319 ağ, ERC 0; bağlantılar aynı). Belgelerin metni Türkçe kaldı.
- Çeviriden sonra bütün denemeler yinelendi: 103 geçti, 2 kaldı, 19 bilgi; sayılar öncekiyle aynı. Kilit ve kamera denemelerinin aynı dosya adını (`k_short`) kullanması düzeltildi.
