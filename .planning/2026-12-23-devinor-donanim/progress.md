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
- Şema: güç girişi ve 95 V kesici çizildi (33 parça, 19 ağ, 72 pin). ERC 0 hata, 8 uyarı; hepsi aynı telde tekrarlanan ad etiketi. Diskteki dosyadan çıkarılan ağlar planla aynı. Görüntü: `output/sema-guc-girisi-95v.png`.
- Şema: besleme ve yedek pil çizildi, 4 yeni sayfa (P2 5 V, P3 12 V, P4 LTO şarjı, P5 kaynak seçici + 3,3 V + 3,8 V; 141 parça). EasyEDA'nın ürettiği ağ listesi elle yazılmış listeyle aynı. ERC 0 hata, 9 uyarı: 8'i P1'deki eski ad etiketleri, 1'i MCU bekleyen `PWR12_EN`. Diskteki dosyalar canlı şemayla aynı. Görüntüler: `output/sema-besleme-*.png`.
- Şema: STM32, sensörler ve araç arayüzü çizildi, 5 yeni sayfa (P6 STM32 ve bellek, P7 hareket ve akü sıcaklığı, P8 yük ölçümü, P9 kontak ve kilit, P10 12 V çıkışlar ve gidon hattı; 159 parça). Toplam 333 parça, 213 ağ; EasyEDA'nın ağ listesi elle yazılmış listeyle aynı. ERC 0 hata, 31 uyarı: 23'ü LTE/GNSS/kamera/ses sayfasını bekleyen STM32 hatları, 8'i P1'deki eski ad etiketleri. STM32 bacak işlevleri ST'nin bacak dosyasıyla denetlendi. P1–P5 dosyaları değişmedi. Görüntüler: `output/sema-stm32.png`, `sema-hareket-aku-sicakligi.png`, `sema-yuk-olcumu.png`, `sema-kontak-kilit.png`, `sema-12v-cikislar-gidon.png`.
- ERC uyarıları giderildi: P1'de 8 tel tek ad etiketiyle yeniden çizildi, P6'da henüz kullanılmayan 23 STM32 bacağı bağlantısız işaretlendi. ERC 0 hata, 0 uyarı.
- P1–P10 ngspice ile denendi; devre EasyEDA'nın ağ listesinden kuruldu. 64 deneme geçti, 2 kaldı, 17 bilgi. Güç çipleri davranış modeli, yazılım yok, gerçek kartta ölçüm yok. Rapor: `output/simulasyon-raporu.html`.
- Simülasyonun bulduğu 3 hata şemada düzeltildi: C134 470 µF (P5, VSYS), D11 SMAJ100A → SMAJ90A (P9), R123 4,7 kΩ + C135 4,7 µF (P2/P3, EN_12V). Toplam 336 parça, 191 ağ. Düzeltmelerden sonra bütün denemeler yinelendi, ERC temiz, P2–P10 disk dosyaları canlı şemayla aynı.
- Deneme betikleri `simulasyon/` klasöründe; ngspice `devinor-ngspice` konteynerinde.
- Şema: LTE, GNSS, kamera modülü ve ses çizildi, 5 yeni sayfa (P11 LTE ve SIM, P12 GNSS, ses kodlayıcı ve mikrofon, P13 kamera modülü, P14 kamera beslemesi ve USB, P15 yükselteç ve siren beslemesi; 157 parça). P6'daki 23 hat bağlandı. Toplam 493 parça, 319 ağ; EasyEDA'nın ağ listesi elle yazılmış listeyle aynı, tek uçlu ağ yok. ERC: 1 kayıt, U27'nin ayak izi yok (PCB adımında çizilecek). P6 ve P11–P15 disk dosyaları canlı şemayla aynı; P1–P5 ve P7–P10 değişmedi.
- Yedek pil + siren + LTE benzetimi yapıldı (`simulasyon/sim_siren.py`, `sim_siren2.py`); eşikler `findings.md` içinde ve P15 notunda. P11–P15'in geri kalanı benzetimde denenmedi.
