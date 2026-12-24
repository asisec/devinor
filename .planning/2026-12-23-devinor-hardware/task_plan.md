# Task Plan: Elektrikli kasalı motosiklet kontrol ünitesi

## Goal
48/60/72 V elektrikli kasalı motosikletler için dış ortama dayanıklı, JLCPCB'de üretilebilir PCBA. Mimari: `docs/architecture.md`.

## Next Step
Phase 3: Gidon kartı şeması. Başlamadan karar: Bluetooth (ESP32-C6) gidon kartının denetleyicisi mi olacak? (`findings.md`)

## Current Phase
Phase 3

## Phases

### Phase 1: Skill hazırlığı ve araştırma
- [x] 5 skill seçildi, incelendi, kuruldu
- [x] MCP durumu kontrol edildi (bağlı değil)
- [x] Mimari taslağı ve stok kontrolü
- **Status:** complete

### Phase 2: Onay ve MCP bağlantısı
- [x] Mimari kullanıcı tarafından onaylandı
- [x] MCP sunucusu Docker'a alındı, sahte EasyEDA istemcisiyle denendi
- [x] MCP kullanıcı bilgisayarında çalışıyor
- **Status:** complete

### Phase 3: Şema (EasyEDA Pro)
- [x] Güç girişi ve 95 V kesici (EasyEDA projesi `devinor-main-board`, sayfa P1)
- [x] Besleme ve yedek pil (sayfa P2–P5)
- [x] STM32, sensörler, araç arayüzü (sayfa P6–P10)
- [x] ERC uyarıları giderildi; P1–P10 simülasyonda denendi, çıkan 3 tasarım hatası düzeltildi (`docs/simulation-report.html`)
- [x] LTE, GNSS, kamera modülü, ses (sayfa P11–P15; P6'daki 23 hat bağlandı)
- [x] P11–P15 simülasyonda denendi, çıkan 3 tasarım hatası düzeltildi; P1–P10 yeni ağ listesiyle yinelendi
- [ ] LTE ve gidon akımları belli olunca 5 V güç payını yeniden dene
- [ ] Gidon kartı
- [ ] ERC ve easyeda-schematic-review temiz
- **Status:** in_progress

### Phase 4: PCB yerleşimi
- [ ] docs/architecture.md açık doğrulamaları kapandı
- [x] U27 (Luckfox Core1106) ayak izi çizildi; ERC 0 kayıt
- [ ] U27 altında 24×24 mm boşluk (slot) bırak; modülün altında 1,3 mm yüksek parçalar var
- [ ] Lehim pastası katmanını denetle: birçok kütüphane ayak izinde pasta payı -3937 (pastasız olabilir)
- [ ] Yerleşim, yönlendirme, DRC temiz
- **Status:** pending

### Phase 5: Üretim dosyaları
- [ ] Gerber, BOM, CPL; stok yenilendi (jlcpcb)
- [ ] Sipariş yalnızca kullanıcı onayıyla
- **Status:** pending

## Decisions Made
| Decision | Rationale |
|----------|-----------|
| Tüm mimari kararlar `docs/architecture.md` içinde | Tek kaynak, tekrar yok |
| MCP sunucusu Docker'da çalışır, EasyEDA Pro Windows'ta | Kullanıcı kararı |
| 112 araması bu sürümde devre dışı (otomatik ve düğme) | Kullanıcı kararı |
| Commit mesajları İngilizce; Claude yazar veya ortak yazar olarak eklenmez | Kullanıcı kararı |
| Kod, yorumlar ve bütün dosya adları İngilizce; yorum yalnızca gerekli yerde | Kullanıcı kararı |

## Errors Encountered
| Error | Resolution |
|-------|------------|
| lcsc skill'i tek başına çalışmıyor (eksik modül) | Kurulmadı; stok jlcsearch API ile kontrol edildi |
