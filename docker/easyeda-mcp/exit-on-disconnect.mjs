// "docker exec" leaves the server running after the MCP client goes away,
// so stop it as soon as the client closes stdin.
let stopping = false;
function stop() {
  if (stopping) return;
  stopping = true;
  process.kill(process.pid, 'SIGTERM');
}
process.stdin.once('end', stop);
process.stdin.once('close', stop);
