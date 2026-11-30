import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, unquote, parse_qs
import json

PORT = int(os.environ.get('PORT', 3000))
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

current_user = {
    "id": 1,
    "username": "DimasikUser",
    "email": "user@example.com",
    "isEmailVerified": True,
    "role": "user",
    "banned": False,
    "token": "local-user-session-token-9999",
    "hwid": "HWID-84F9-3B21-99A0",
    "subtill": "2030-01-01",
    "subscriptionActive": True,
    "regdate": "2026-11-23",
    "hasPromocode": False,
    "avatarUrl": None,
    "avatarUploadAllowed": True
}

MIME_TYPES = {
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
}

class SPAServer(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, HEAD, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.end_headers()

    def do_HEAD(self):
        self.handle_request(is_head=True)

    def do_GET(self):
        self.handle_request(is_head=False)

    def do_POST(self):
        self.handle_request(is_head=False)

    def handle_request(self, is_head=False):
        parsed = urlparse(self.path)
        clean_path = unquote(parsed.path).lstrip('/')
        if not clean_path:
            clean_path = 'index.html'

        # Dynamic auth endpoints
        if 'users/auth/' in clean_path:
            query = parse_qs(parsed.query)
            if 'username' in query:
                current_user['username'] = query['username'][0]
            if 'email' in query:
                current_user['email'] = query['email'][0]
            if 'token' in query:
                current_user['token'] = query['token'][0]

            if clean_path.endswith('logout'):
                resp = json.dumps({"authStatus": False}).encode('utf-8')
            else:
                resp_obj = {
                    "ready": True,
                    "authStatus": True,
                    "id": current_user["id"],
                    "username": current_user["username"],
                    "email": current_user["email"],
                    "isEmailVerified": current_user["isEmailVerified"],
                    "role": current_user["role"],
                    "banned": current_user["banned"],
                    "token": current_user["token"],
                    "hwid": current_user["hwid"],
                    "subtill": current_user["subtill"],
                    "subscriptionActive": current_user["subscriptionActive"],
                    "regdate": current_user["regdate"],
                    "hasPromocode": current_user["hasPromocode"],
                    "avatarUrl": current_user["avatarUrl"],
                    "avatarUploadAllowed": current_user["avatarUploadAllowed"],
                    "authMessage": "Account created successfully" if "register" in clean_path else "Signed in successfully"
                }
                resp = json.dumps(resp_obj).encode('utf-8')

            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(resp)))
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            if not is_head:
                self.wfile.write(resp)
            return

        target_file = os.path.join(ROOT_DIR, clean_path)

        if clean_path.startswith('ajax') and os.path.exists(target_file) and os.path.isfile(target_file):
            with open(target_file, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(content)))
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            if not is_head:
                self.wfile.write(content)
            return

        if not (os.path.exists(target_file) and os.path.isfile(target_file)):
            asset_fallback = os.path.join(ROOT_DIR, 'assets', os.path.basename(clean_path))
            if os.path.exists(asset_fallback) and os.path.isfile(asset_fallback):
                target_file = asset_fallback
            else:
                target_file = os.path.join(ROOT_DIR, 'index.html')

        if os.path.exists(target_file) and os.path.isfile(target_file):
            _, ext = os.path.splitext(target_file)
            content_type = MIME_TYPES.get(ext.lower(), 'application/octet-stream')

            try:
                with open(target_file, 'rb') as f:
                    content = f.read()
                self.send_response(200)
                self.send_header('Content-Type', content_type)
                self.send_header('Content-Length', str(len(content)))
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                if not is_head:
                    self.wfile.write(content)
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                if not is_head:
                    self.wfile.write(f"500 Internal Error: {e}".encode())
        else:
            self.send_response(404)
            self.end_headers()
            if not is_head:
                self.wfile.write(b"404 Not Found")

    def log_message(self, format, *args):
        pass

if __name__ == '__main__':
    httpd = HTTPServer(('0.0.0.0', PORT), SPAServer)
    print("=" * 45)
    print("  Dimasik Client Website is running!")
    print(f"  Local URL: http://localhost:{PORT}")
    print("=" * 45)
    httpd.serve_forever()
