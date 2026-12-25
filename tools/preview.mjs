import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const draftPreview = process.argv.includes('--journal-drafts');
const overlay = path.join(root, '.preview', 'journal-site');
const port = Number(process.env.PORT || 4173);
const types = {'.wav':'audio/wav','.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp','.avif':'image/avif','.woff2':'font/woff2','.xml':'application/xml','.txt':'text/plain; charset=utf-8'};
if (draftPreview && !fs.existsSync(path.join(overlay, 'little-elsewhere', 'en', 'journal', 'index.html'))) {
  console.error('Generate the local draft preview first with python tools/build-little-elsewhere.py --journal-preview.');
  process.exit(1);
}
http.createServer((req,res) => {
  try {
    const pathname = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
    let file = path.resolve(root, '.' + pathname);
    const relative = path.relative(root, file);
    if (relative.startsWith('..') || path.isAbsolute(relative) || relative.split(path.sep).some(p=>p.startsWith('.')) || relative.startsWith('tools')) {res.writeHead(403);res.end();return;}
    if (draftPreview) {
      res.setHeader('X-Robots-Tag', 'noindex, nofollow');
      const draftFile = path.join(overlay, relative);
      if (fs.existsSync(draftFile)) {
        const draftIndex = fs.statSync(draftFile).isDirectory() ? path.join(draftFile, 'index.html') : draftFile;
        if (fs.existsSync(draftIndex)) file = draftFile;
      }
    }
    if (fs.existsSync(file) && fs.statSync(file).isDirectory()) {
      file = path.join(file, 'index.html');
      if (!pathname.endsWith('/') && fs.existsSync(file)) {res.writeHead(301,{Location:pathname + '/'});res.end();return;}
    }
    const exists = fs.existsSync(file) && fs.statSync(file).isFile();
    if (!exists) file = path.join(root, '404.html');
    res.writeHead(exists?200:404,{'Content-Type':types[path.extname(file)] || 'application/octet-stream','Cache-Control':'no-store'});
    fs.createReadStream(file).pipe(res);
  } catch {res.writeHead(400);res.end('Bad request');}
}).listen(port,'127.0.0.1',()=>console.log(`${draftPreview ? 'Local Journal draft preview' : 'Local preview'}: http://127.0.0.1:${port}`));
