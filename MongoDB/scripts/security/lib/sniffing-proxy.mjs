import net from "node:net";

/**
 * Passive on-path observer used by attack A4 (network eavesdropping).
 *
 * The proxy listens on 127.0.0.1:<ephemeral>, forwards every byte unchanged to the
 * MongoDB host port and keeps a copy of both directions. It never terminates TLS,
 * so it sees exactly what a sniffer on the wire would see: plaintext OP_MSG frames
 * for C0-C2 and TLS records for C3+.
 */
export async function startSniffingProxy({ targetHost, targetPort }) {
  const clientToServer = [];
  const serverToClient = [];
  const sockets = new Set();

  const server = net.createServer((client) => {
    const upstream = net.connect({ host: targetHost, port: targetPort });
    sockets.add(client);
    sockets.add(upstream);
    client.on("data", (chunk) => {
      clientToServer.push(Buffer.from(chunk));
      upstream.write(chunk);
    });
    upstream.on("data", (chunk) => {
      serverToClient.push(Buffer.from(chunk));
      client.write(chunk);
    });
    const close = () => {
      client.destroy();
      upstream.destroy();
      sockets.delete(client);
      sockets.delete(upstream);
    };
    client.on("error", close);
    upstream.on("error", close);
    client.on("close", close);
    upstream.on("close", close);
  });

  await new Promise((resolve, reject) => {
    server.once("error", reject);
    server.listen(0, "127.0.0.1", resolve);
  });

  return {
    port: server.address().port,
    captured() {
      return {
        clientToServer: Buffer.concat(clientToServer),
        serverToClient: Buffer.concat(serverToClient)
      };
    },
    async stop() {
      for (const socket of sockets) socket.destroy();
      await new Promise((resolve) => server.close(resolve));
    }
  };
}

/** Heuristic: does the capture start with a TLS handshake record (content type 0x16, version 0x03xx)? */
export function looksLikeTls(buffer) {
  return buffer.length >= 3 && buffer[0] === 0x16 && buffer[1] === 0x03;
}
