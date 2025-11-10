#!/usr/bin/env python3
"""Test path_template.py URL handling"""

import sys
import os
import json
import tempfile
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading
import time

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

def start_test_server(directory, port=9999):
    """Start a simple HTTP server in a background thread"""
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=directory, **kwargs)
        
        def log_message(self, format, *args):
            # Suppress log messages
            pass
    
    server = HTTPServer(('localhost', port), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server

def test_url_with_query_params():
    """Test that URLs with query parameters work correctly"""
    print("=" * 70)
    print("Test 1: URL avec paramètres de requête (S3 presigned URL)")
    print("=" * 70)
    
    # Find a test SVG
    test_svg = Path(__file__).parent / "doodle" / "arrow.svg"
    if not test_svg.exists():
        print(f"❌ Fichier SVG de test introuvable: {test_svg}")
        return False
    
    # Start a local server
    server_dir = str(test_svg.parent)
    server = start_test_server(server_dir, 9999)
    time.sleep(1)  # Give server time to start
    
    try:
        # Test URL with query parameters (like S3 presigned URL)
        test_url = (
            f"http://localhost:9999/{test_svg.name}"
            "?X-Amz-Algorithm=AWS4-HMAC-SHA256"
            "&X-Amz-Credential=admin%2F20251110%2Fus-east-1%2Fs3%2Faws4_request"
            "&X-Amz-Date=20251110T051930Z"
            "&X-Amz-Expires=604800"
            "&X-Amz-SignedHeaders=host"
            "&X-Amz-Signature=bb52270035e7d0c48bf24139aec165a905b8e45ab68a45423856c2e1c1e8914d"
        )
        
        print(f"  URL: {test_url[:80]}...")
        
        # Try to create a template from the URL
        from path_template import PathConfigTemplate
        
        output_path = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False).name
        
        try:
            template = PathConfigTemplate.from_svg(test_url, 640, 640)
            template.save(output_path)
            
            # Verify the template was created
            with open(output_path, 'r') as f:
                data = json.load(f)
            
            assert 'path_config' in data, "path_config manquant dans le template"
            assert len(data['path_config']) > 0, "path_config vide"
            
            print(f"  ✅ Template créé avec succès: {len(data['path_config'])} points")
            return True
            
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)
    
    finally:
        server.shutdown()

def test_simple_url():
    """Test a simple URL without query parameters"""
    print("\n" + "=" * 70)
    print("Test 2: URL simple sans paramètres")
    print("=" * 70)
    
    # Find a test SVG
    test_svg = Path(__file__).parent / "doodle" / "arrow.svg"
    if not test_svg.exists():
        print(f"❌ Fichier SVG de test introuvable: {test_svg}")
        return False
    
    # Start a local server
    server_dir = str(test_svg.parent)
    server = start_test_server(server_dir, 9998)
    time.sleep(1)
    
    try:
        test_url = f"http://localhost:9998/{test_svg.name}"
        print(f"  URL: {test_url}")
        
        from path_template import PathConfigTemplate
        
        output_path = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False).name
        
        try:
            template = PathConfigTemplate.from_svg(test_url, 640, 640)
            template.save(output_path)
            
            # Verify the template was created
            with open(output_path, 'r') as f:
                data = json.load(f)
            
            assert 'path_config' in data, "path_config manquant dans le template"
            assert len(data['path_config']) > 0, "path_config vide"
            
            print(f"  ✅ Template créé avec succès: {len(data['path_config'])} points")
            return True
            
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)
    
    finally:
        server.shutdown()

def test_local_file_still_works():
    """Test that local file paths still work"""
    print("\n" + "=" * 70)
    print("Test 3: Fichier local (régression)")
    print("=" * 70)
    
    # Find a test SVG
    test_svg = Path(__file__).parent / "doodle" / "arrow.svg"
    if not test_svg.exists():
        print(f"❌ Fichier SVG de test introuvable: {test_svg}")
        return False
    
    print(f"  Fichier: {test_svg}")
    
    from path_template import PathConfigTemplate
    
    output_path = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False).name
    
    try:
        template = PathConfigTemplate.from_svg(str(test_svg), 640, 640)
        template.save(output_path)
        
        # Verify the template was created
        with open(output_path, 'r') as f:
            data = json.load(f)
        
        assert 'path_config' in data, "path_config manquant dans le template"
        assert len(data['path_config']) > 0, "path_config vide"
        
        print(f"  ✅ Template créé avec succès: {len(data['path_config'])} points")
        return True
        
    finally:
        if os.path.exists(output_path):
            os.unlink(output_path)

if __name__ == "__main__":
    print("\n🧪 Tests de gestion des URLs pour path_template.py\n")
    
    all_passed = True
    
    try:
        # Test 1: URL with query params
        if not test_url_with_query_params():
            all_passed = False
    except Exception as e:
        print(f"  ❌ Échec: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    try:
        # Test 2: Simple URL
        if not test_simple_url():
            all_passed = False
    except Exception as e:
        print(f"  ❌ Échec: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    try:
        # Test 3: Local file (regression test)
        if not test_local_file_still_works():
            all_passed = False
    except Exception as e:
        print(f"  ❌ Échec: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    print("\n" + "=" * 70)
    if all_passed:
        print("✅ Tous les tests sont passés!")
        sys.exit(0)
    else:
        print("❌ Certains tests ont échoué")
        sys.exit(1)
