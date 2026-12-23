# Task Plan: Elektrikli kasalı motosiklet kontrol ünitesi

## Goal
48/60/72 V elektrikli kasalı motosikletler için dış ortama dayanıklı, JLCPCB'de üretilebilir PCBA. Mimari: `docs/mimari.md`.

## Next Step
Kullanıcının Windows bilgisayarında yerel oturum aç, köprü eklentisini kur ve `easyeda_bridge_status` ile bağlantıyı doğrula.

## Current Phase
Phase 2

## Phases

### Phase 1: Skill hazırlığı ve araştırma
- [x] 5 skill seçildi, incelendi, kuruldu
- [x] MCP durumu kontrol edildi (bağlı değil)
- [x] Mimari taslağı ve stok kontrolü
- **Status:** complete

### Phase 2: Onay ve MCP bağlantısı
- [x] Mimari kullanıcı tarafından onaylandı
- [x] `.mcp.json` eklendi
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
| 112 araması bu sürümde devre dışı (otomatik ve düğme) | Kullanıcı kararı |
| Commit mesajları İngilizce; Claude yazar veya ortak yazar olarak eklenmez | Kullanıcı kararı |

## Errors Encountered
| Error | Resolution |
|-------|------------|
| lcsc skill'i tek başına çalışmıyor (eksik modül) | Kurulmadı; stok jlcsearch API ile kontrol edildi |
