# Task Plan: Elektrikli kasalı motosiklet kontrol ünitesi

## Goal
48/60/72 V elektrikli kasalı motosikletler için dış ortama dayanıklı, JLCPCB'de üretilebilir PCBA. Mimari: `docs/mimari.md`.

## Next Step
Kullanıcıdan mimari onayını ve EasyEDA Pro MCP kurulum onayını al.

## Current Phase
Phase 2

## Phases

### Phase 1: Skill hazırlığı ve araştırma
- [x] 5 skill seçildi, incelendi, kuruldu
- [x] MCP durumu kontrol edildi (bağlı değil)
- [x] Mimari taslağı ve stok kontrolü
- **Status:** complete

### Phase 2: Onay ve MCP bağlantısı
- [ ] Mimari kullanıcı tarafından onaylandı
- [ ] MCP kullanıcı bilgisayarında çalışıyor
- **Status:** in_progress

### Phase 3: Şema (EasyEDA Pro)
- [ ] Güç girişi ve 95 V kesici (önce)
- [ ] Besleme ve yedek pil
- [ ] STM32, sensörler, araç arayüzü
- [ ] LTE, GNSS, kamera modülü, ses
- [ ] Gidon kartı
- [ ] ERC ve easyeda-schematic-review temiz
- **Status:** pending

### Phase 4: PCB yerleşimi
- [ ] docs/mimari.md açık doğrulamaları kapandı
- [ ] Yerleşim, yönlendirme, DRC temiz
- **Status:** pending

### Phase 5: Üretim dosyaları
- [ ] Gerber, BOM, CPL; stok yenilendi (jlcpcb)
- [ ] Sipariş yalnızca kullanıcı onayıyla
- **Status:** pending

## Decisions Made
| Decision | Rationale |
|----------|-----------|
| Tüm mimari kararlar `docs/mimari.md` içinde | Tek kaynak, tekrar yok |

## Errors Encountered
| Error | Resolution |
|-------|------------|
| lcsc skill'i tek başına çalışmıyor (eksik modül) | Kurulmadı; stok jlcsearch API ile kontrol edildi |
