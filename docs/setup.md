# Setup (Windows, with Docker)

EasyEDA Pro runs on Windows. The MCP server is in a Docker container; Node.js does not have to be installed on the computer.

## One-time steps

1. Install and start [Docker Desktop](https://www.docker.com/products/docker-desktop/).
2. Open PowerShell in the project folder and start the container:

   ```powershell
   docker compose up -d --build
   ```

3. In EasyEDA Pro, use **Advanced → Extensions Manager → Import Extension** to load `output\easyeda-bridge-extension.eext`.
4. Turn on **Allow External Interaction** for the extension, then close EasyEDA completely and start it again.

From then on the container starts by itself together with Docker Desktop.

## Schematics

Copies of the EasyEDA projects are in `hardware/devinor-main-board` and `hardware/devinor-handlebar-board`. To open one, copy its folder into the `projects` folder of EasyEDA Pro and open the `.eprj3` file in it.

## Every session

1. Have Docker Desktop and EasyEDA Pro running, and open the project in EasyEDA.
2. Open Claude Code in the project folder as a **local** session; allow the `easyeda` server if asked.
3. In EasyEDA choose **MCP Bridge → Connect Local MCP**. The connection is made only while a Claude session is open.

Gerber, BOM and other outputs are written to the `output` folder.

## Troubleshooting

- **Is the container running:** the output of `docker logs easyeda-mcp` should contain "Waiting for EasyEDA on port 49620".
- **"port is not available" / "access permissions" error:** Windows may have reserved this port. Create a `.env` file in the project folder,
  write `EASYEDA_PORT=49625` (must be between 49620 and 49629) and repeat step 2.
- **No tools for routing tracks on the PCB:** change `TOOL_PROFILE=pro` to `full` in `.mcp.json` and reopen the Claude session.
