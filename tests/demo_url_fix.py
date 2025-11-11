#!/usr/bin/env python3
"""
Demo script showing how to use path_template.py with URLs
This demonstrates the fix for the issue where URLs with query parameters
(like S3 presigned URLs) were failing due to shell parsing and lack of URL support.
"""

import sys
import os
import json
import tempfile
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading
import time

sys.path.insert(0, os.path.dirname(__file__))

def start_demo_server(directory, port=8888):
    """Start a simple HTTP server for demonstration"""
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=directory, **kwargs)
        
        def log_message(self, format, *args):
            pass  # Suppress logs
    
    server = HTTPServer(('localhost', port), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server

def demo():
    print("=" * 80)
    print("🎯 DEMONSTRATION: URL Support for path_template.py")
    print("=" * 80)
    print()
    print("This demo shows how the fix allows path_template.py to work with URLs")
    print("including S3 presigned URLs with query parameters.")
    print()
    
    # Find a test SVG
    test_svg = Path(__file__).parent / "doodle" / "arrow.svg"
    if not test_svg.exists():
        print(f"❌ Test SVG not found: {test_svg}")
        return
    
    # Start local server
    print("📡 Starting local HTTP server on port 8888...")
    server = start_demo_server(str(test_svg.parent), 8888)
    time.sleep(1)
    
    try:
        # Example 1: Simple URL
        print("\n" + "─" * 80)
        print("Example 1: Simple URL (no query parameters)")
        print("─" * 80)
        simple_url = f"http://localhost:8888/{test_svg.name}"
        print(f"URL: {simple_url}")
        print()
        
        from path_template import PathConfigTemplate
        
        temp_output = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False).name
        try:
            template = PathConfigTemplate.from_svg(simple_url, 640, 640)
            template.save(temp_output)
            
            with open(temp_output, 'r') as f:
                data = json.load(f)
            
            print(f"✅ Success! Created template with {len(data['path_config'])} points")
        finally:
            if os.path.exists(temp_output):
                os.unlink(temp_output)
        
        # Example 2: URL with query parameters (like S3 presigned URL)
        print("\n" + "─" * 80)
        print("Example 2: URL with query parameters (S3 presigned URL simulation)")
        print("─" * 80)
        s3_like_url = (
            f"http://localhost:8888/{test_svg.name}"
            "?X-Amz-Algorithm=AWS4-HMAC-SHA256"
            "&X-Amz-Credential=admin%2F20251110%2Fus-east-1%2Fs3%2Faws4_request"
            "&X-Amz-Date=20251110T051930Z"
            "&X-Amz-Expires=604800"
            "&X-Amz-SignedHeaders=host"
            "&X-Amz-Signature=bb52270035e7d0c48bf24139aec165a905b8e45ab68a45423856c2e1c1e8914d"
        )
        print(f"URL: {s3_like_url[:80]}...")
        print()
        
        temp_output = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False).name
        try:
            template = PathConfigTemplate.from_svg(s3_like_url, 640, 640)
            template.save(temp_output)
            
            with open(temp_output, 'r') as f:
                data = json.load(f)
            
            print(f"✅ Success! Created template with {len(data['path_config'])} points")
        finally:
            if os.path.exists(temp_output):
                os.unlink(temp_output)
        
        # Example 3: Command-line usage
        print("\n" + "─" * 80)
        print("Example 3: Command-line usage (with proper quoting)")
        print("─" * 80)
        print()
        print("When using from command line, URLs with special characters must be quoted:")
        print()
        print('  ✅ CORRECT:')
        print('     python path_template.py create "http://example.com/shape.svg?token=abc&user=xyz" output.json 640 640')
        print()
        print('  ❌ INCORRECT (shell will misinterpret the & character):')
        print('     python path_template.py create http://example.com/shape.svg?token=abc&user=xyz output.json 640 640')
        print()
        print("The quotes prevent the shell from interpreting & as a job control operator.")
        
    finally:
        server.shutdown()
    
    print("\n" + "=" * 80)
    print("✅ DEMONSTRATION COMPLETE")
    print("=" * 80)
    print()
    print("Summary of changes:")
    print("  • Added URL download support using requests library")
    print("  • Proper handling of URLs with query parameters")
    print("  • Automatic temporary file management with cleanup")
    print("  • Support for both http:// and https:// protocols")
    print("  • Timeout protection (30 seconds)")
    print()

if __name__ == "__main__":
    demo()
