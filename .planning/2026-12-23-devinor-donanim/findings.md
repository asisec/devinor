# Findings

- EasyEDA Pro kullanıcının Windows bilgisayarında çalışır; bulut oturumu ona erişemez. Çizim yerel oturumda yapılmalı.
- MCP: `easyeda-mcp-pro` 1.30.3, `.mcp.json` içinde (Windows için `cmd /c`). Node 24.x veya 26.x ister.
- Node 24 ile denendi: `pro` 119 araç, `full` 136 araç. PCB'de iz çizme yalnızca `full` profilde; Phase 4'te `TOOL_PROFILE` değiştirilecek.
- Yedek: EasyEDA istemcisi 4.1.70+ içindeki resmî sunucu, `easyeda-pro --mcp stdio`.
- Parça, stok, enerji ve risk bulguları: `docs/mimari.md`.
