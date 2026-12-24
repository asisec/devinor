// Keeps the container running and forwards EasyEDA's connection to the MCP server.
//
// The server only trusts the EasyEDA desktop client while it listens on loopback,
// and loopback inside a container is unreachable from the host. This forwarder
// closes that gap. compose.yaml publishes the port on the host's 127.0.0.1 only.
import { copyFileSync, rmSync } from 'node:fs';
import { connect, createServer } from 'node:net';

const LISTEN_PORT = 49620;
const SERVER_PORT = Number(process.env.BRIDGE_PORT);
const EXTENSION = 'easyeda-bridge-extension.eext';

// A lock left by a previous run can point at a reused process ID.
rmSync(`${process.env.DATA_DIR}/bridge-listener.lock`, { recursive: true, force: true });

try {
  copyFileSync(`node_modules/easyeda-mcp-pro/${EXTENSION}`, `${process.env.ARTIFACT_DIR}/${EXTENSION}`);
  console.log(`EasyEDA extension copied to the output folder: ${EXTENSION}`);
} catch (error) {
  console.error(`Could not copy the EasyEDA extension: ${error.message}`);
}

const forwarder = createServer((client) => {
  const server = connect(SERVER_PORT, '127.0.0.1');
  client.pipe(server).pipe(client);
  // Refused until an MCP client starts the server; EasyEDA retries on its own.
  client.on('error', () => server.destroy());
  server.on('error', () => client.destroy());
  client.on('close', () => server.destroy());
  server.on('close', () => client.destroy());
});

forwarder.listen(LISTEN_PORT, '0.0.0.0', () => {
  console.log(`Waiting for EasyEDA on port ${LISTEN_PORT}`);
});

for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => process.exit(0));
