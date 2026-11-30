const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = process.env.PORT || 3000;
const ROOT_DIR = __dirname;

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
  '.ttf': 'font/ttf',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
  '.mp4': 'video/mp4',
  '.webm': 'video/webm'
};

const currentUser = {
  id: 1,
  username: "DimasikUser",
  email: "user@example.com",
  isEmailVerified: true,
  role: "user",
  banned: false,
  token: "local-user-session-token-9999",
  hwid: "HWID-84F9-3B21-99A0",
  subtill: "2030-01-01",
  subscriptionActive: true,
  regdate: "2026-11-23",
  hasPromocode: false,
  avatarUrl: null,
  avatarUploadAllowed: true
};

const server = http.createServer((req, res) => {
  // CORS & encoding headers
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', '*');

  if (req.method === 'OPTIONS') {
    res.writeHead(204);
    res.end();
    return;
  }

  // In-memory mock user for local authentication & cabinet
  const parsedUrl = new URL(req.url, 'http://localhost:3000');
  const urlPath = parsedUrl.pathname;
  let safePath = path.normalize(decodeURIComponent(urlPath)).replace(/^(\.\.[\/\\])+/, '');
  
  if (safePath === '/' || safePath === '\\') {
    safePath = '/index.html';
  }

  // Handle dynamic auth endpoints
  if (urlPath.includes('/users/auth/')) {
    const qUsername = parsedUrl.searchParams.get('username');
    const qEmail = parsedUrl.searchParams.get('email');
    const qToken = parsedUrl.searchParams.get('token');

    if (qUsername) currentUser.username = qUsername;
    if (qEmail) currentUser.email = qEmail;
    if (qToken) currentUser.token = qToken;

    if (urlPath.endsWith('logout')) {
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ authStatus: false }));
      return;
    }

    const authResponse = {
      ready: true,
      authStatus: true,
      id: currentUser.id,
      username: currentUser.username,
      email: currentUser.email,
      isEmailVerified: currentUser.isEmailVerified,
      role: currentUser.role,
      banned: currentUser.banned,
      token: currentUser.token,
      hwid: currentUser.hwid,
      subtill: currentUser.subtill,
      subscriptionActive: currentUser.subscriptionActive,
      regdate: currentUser.regdate,
      hasPromocode: currentUser.hasPromocode,
      avatarUrl: currentUser.avatarUrl,
      avatarUploadAllowed: currentUser.avatarUploadAllowed,
      authMessage: urlPath.includes('register') ? 'Account created successfully' : 'Signed in successfully'
    };

    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify(authResponse));
    return;
  }

  // Handle ajax endpoints explicitly as JSON
  if (safePath.startsWith('/ajax') || safePath.startsWith('\\ajax')) {
    const ajaxPath = path.join(ROOT_DIR, safePath);
    if (fs.existsSync(ajaxPath) && fs.statSync(ajaxPath).isFile()) {
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      fs.createReadStream(ajaxPath).pipe(res);
      return;
    }
  }

  let filePath = path.join(ROOT_DIR, safePath);

  // Check if file exists
  if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
    const ext = path.extname(filePath).toLowerCase();
    const contentType = MIME_TYPES[ext] || 'application/octet-stream';
    res.writeHead(200, { 'Content-Type': contentType });
    fs.createReadStream(filePath).pipe(res);
    return;
  }

  // Check in assets folder if requested path didn't include /assets/
  let assetPath = path.join(ROOT_DIR, 'assets', path.basename(safePath));
  if (fs.existsSync(assetPath) && fs.statSync(assetPath).isFile()) {
    const ext = path.extname(assetPath).toLowerCase();
    const contentType = MIME_TYPES[ext] || 'application/octet-stream';
    res.writeHead(200, { 'Content-Type': contentType });
    fs.createReadStream(assetPath).pipe(res);
    return;
  }

  // SPA fallback for HTML routes (e.g. /documents, /sign-in, /cabinet)
  const indexPath = path.join(ROOT_DIR, 'index.html');
  if (fs.existsSync(indexPath)) {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    fs.createReadStream(indexPath).pipe(res);
    return;
  }

  res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
  res.end('404 Not Found');
});

server.listen(PORT, () => {
  console.log(`=========================================`);
  console.log(`  Dimasik Client Website is running!`);
  console.log(`  Local URL: http://localhost:${PORT}`);
  console.log(`=========================================`);
});
