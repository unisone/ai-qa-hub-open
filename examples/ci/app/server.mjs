import { readFile } from "node:fs/promises";
import { createServer } from "node:http";

const assets = new Map([
  ["/", ["index.html", "text/html; charset=utf-8"]],
  ["/route.mjs", ["route.mjs", "text/javascript; charset=utf-8"]],
]);

const server = createServer(async (request, response) => {
  const asset = assets.get(request.url);
  if (request.method !== "GET" || !asset) {
    response.writeHead(404).end();
    return;
  }
  const [file, type] = asset;
  try {
    const content = await readFile(new URL(file, import.meta.url));
    response.writeHead(200, { "Content-Type": type }).end(content);
  } catch {
    response.writeHead(500).end();
  }
});
server.listen(4173, "127.0.0.1");
