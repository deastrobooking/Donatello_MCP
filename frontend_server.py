
"""
Simple static file server for React frontend
Serves the Vite dev build on port 5000
"""
from http.server import HTTPServer, SimpleHTTPRequestHandler
import os

class CORSRequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        super().end_headers()

    def do_GET(self):
        # Serve index.html for all routes (SPA routing)
        if not os.path.exists(self.translate_path(self.path)) and not '.' in self.path:
            self.path = '/index.html'
        return super().do_GET()

if __name__ == '__main__':
    os.chdir('frontend/dist')
    server = HTTPServer(('0.0.0.0', 5000), CORSRequestHandler)
    print(f"Frontend server running on http://0.0.0.0:5000")
    server.serve_forever()
