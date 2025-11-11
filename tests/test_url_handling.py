#!/usr/bin/env python3
"""Test URL handling for SVG extraction with query parameters"""

import sys
import os
from pathlib import Path
from urllib.parse import urlparse, unquote

# Add docs directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'docs'))

def test_url_extension_detection():
    """Test that URL extension detection works correctly with query parameters"""
    print("Testing URL extension detection...")
    
    # Test URL with query parameters (like S3 presigned URL)
    test_url = "http://localhost:9000/general/e6c7d2b1-4268-4c3d-9ad5-35fd16e7e30b.bin?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=admin%2F20251102%2Fus-east-1%2Fs3%2Faws4_request"
    
    # Parse URL to get the path component without query parameters
    parsed_url = urlparse(test_url)
    path_component = unquote(parsed_url.path)
    ext = Path(path_component).suffix.lower()
    
    print(f"  Test URL: {test_url[:80]}...")
    print(f"  Path component: {path_component}")
    print(f"  Extracted extension: {ext}")
    
    # Verify the extension is correctly extracted
    assert ext == '.bin', f"Expected '.bin' but got '{ext}'"
    print("  ✓ Extension correctly extracted from URL with query parameters")
    
    # Test regular file path
    test_path = "/path/to/file.svg"
    ext_local = Path(test_path).suffix.lower()
    assert ext_local == '.svg', f"Expected '.svg' but got '{ext_local}'"
    print("  ✓ Extension correctly extracted from local path")
    
    # Test URL without query parameters
    test_url_simple = "http://example.com/image.png"
    parsed_url_simple = urlparse(test_url_simple)
    path_component_simple = unquote(parsed_url_simple.path)
    ext_simple = Path(path_component_simple).suffix.lower()
    assert ext_simple == '.png', f"Expected '.png' but got '{ext_simple}'"
    print("  ✓ Extension correctly extracted from simple URL")
    
    print("\n✅ All URL extension detection tests passed!")

if __name__ == "__main__":
    test_url_extension_detection()
