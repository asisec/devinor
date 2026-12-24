# Kurulum (Windows, Docker ile)

EasyEDA Pro Windows'ta çalışır. MCP sunucusu Docker konteynerindedir; bilgisayara Node.js kurmak gerekmez.

## Bir kez yapılacaklar

1. [Docker Desktop](https://www.docker.com/products/docker-desktop/) kur ve aç.
2. Proje klasöründe PowerShell açıp konteyneri başlat:

   ```powershell
   docker compose up -d --build
   ```

3. EasyEDA Pro'da **Advanced → Extensions Manager → Import Extension** ile `output\easyeda-bridge-extension.eext` dosyasını yükle.
4. Eklentide **Allow External Interaction** seçeneğini aç, EasyEDA'yı tamamen kapatıp yeniden başlat.

Konteyner bundan sonra Docker Desktop ile birlikte kendiliğinden açılır.

## Ana kart şeması

EasyEDA projesinin kopyası `hardware/devinor-main-board` klasöründedir. Açmak için klasörü EasyEDA Pro'nun `projects` klasörüne kopyala ve `devinor-main-board.eprj3` dosyasını aç.

## Her çalışmada

1. Docker Desktop ve EasyEDA Pro açık olsun; EasyEDA'da projeyi aç.
2. Claude Code'u proje klasöründe **yerel** oturum olarak aç, sorarsa `easyeda` sunucusuna izin ver.
3. EasyEDA'da **MCP Bridge → Connect Local MCP** seç. Bağlantı yalnızca Claude oturumu açıkken kurulur.

Gerber, BOM ve diğer çıktılar `output` klasörüne yazılır.

## Sorun giderme

- **Konteyner çalışıyor mu:** `docker logs easyeda-mcp` çıktısında "Waiting for EasyEDA on port 49620" yazmalı.
- **"port is not available" / "access permissions" hatası:** Windows bu portu ayırmış olabilir. Proje klasöründe `.env` dosyası
  oluşturup `EASYEDA_PORT=49625` yaz (49620–49629 arası olmalı) ve 2. adımı tekrarla.
- **PCB'de iz çizme araçları yok:** `.mcp.json` içinde `TOOL_PROFILE=pro` değerini `full` yap ve Claude oturumunu yeniden aç.
