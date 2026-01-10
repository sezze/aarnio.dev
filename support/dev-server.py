#!/usr/bin/env python3
"""
Development server for aarnio.dev.
Serves files from 'public' directory.
Mimics production behavior by serving files from 'public/posts' at root URL.
"""

import http.server
import socketserver
import os
from pathlib import Path

PORT = 8080
PUBLIC_DIR = Path("public").resolve()

class DevHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PUBLIC_DIR), **kwargs)

    def do_GET(self):
        # Remove query string
        path = self.path.split('?')[0]
        
        # Check if file exists at requested path in public/
        file_path = PUBLIC_DIR / path.lstrip('/')
        
        # If directory, look for index.html
        if file_path.is_dir():
            if (file_path / "index.html").exists():
                file_path = file_path / "index.html"
            else:
                # If directory has no index.html, try adding .html to the directory name
                # e.g. /posts -> /posts.html
                html_path = file_path.with_suffix('.html')
                if html_path.exists():
                    file_path = html_path

        # If file doesn't exist, try adding .html extension
        if not file_path.exists() and not file_path.suffix:
            html_path = file_path.with_suffix('.html')
            if html_path.exists():
                file_path = html_path
        
        # If still not found, look in public/posts/
        if not file_path.exists():
            # Try path in posts/
            posts_path = PUBLIC_DIR / "posts" / path.lstrip('/')
            
            # Try adding .html extension in posts/
            if not posts_path.exists() and not posts_path.suffix:
                posts_html_path = posts_path.with_suffix('.html')
                if posts_html_path.exists():
                    posts_path = posts_html_path
            
            if posts_path.exists() and posts_path.is_file():
                file_path = posts_path

        # If we found a file, serve it
        if file_path.exists() and file_path.is_file():
            # Calculate relative path for SimpleHTTPRequestHandler
            try:
                rel_path = file_path.relative_to(PUBLIC_DIR)
                self.path = '/' + str(rel_path)
            except ValueError:
                # Should not happen if logic is correct
                pass
        
        return http.server.SimpleHTTPRequestHandler.do_GET(self)

def run():
    # Change to project root if running from support/
    if Path.cwd().name == "support":
        os.chdir("..")
        
    if not PUBLIC_DIR.exists():
        print(f"Error: Directory '{PUBLIC_DIR}' not found.")
        return

    with socketserver.TCPServer(("", PORT), DevHandler) as httpd:
        print(f"Serving at http://localhost:{PORT}")
        print(f"Serving content from: {PUBLIC_DIR}")
        print("Mimicking production structure (posts at root)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")

if __name__ == "__main__":
    run()
