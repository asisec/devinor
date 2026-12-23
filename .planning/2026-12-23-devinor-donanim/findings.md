# Findings

- EasyEDA Pro kullanıcının Windows bilgisayarında çalışır; bulut oturumu ona erişemez. Çizim yerel oturumda yapılmalı.
- MCP adayı: `easyeda-mcp-pro` 1.30.3 (Node 24.x veya 26.x). Şema için `pro`, PCB yönlendirme için `full` profil.
- Yedek: EasyEDA istemcisi 4.1.70+ içindeki resmî sunucu, `easyeda-pro --mcp stdio`.
- Parça, stok, enerji ve risk bulguları: `docs/mimari.md`.
