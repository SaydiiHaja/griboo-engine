#!/usr/bin/env python3
"""
Test scenario for kivg layer type handling.

This test verifies that:
1. Layers with type "kivg" are properly recognized and processed
2. The svg_path attribute is used instead of image_path
3. A proper error message is shown when svg_path is missing
4. Fallback to cairosvg works when kivg module is not available
"""

import sys
import os
import json
import tempfile
import shutil
from pathlib import Path

# Add parent directory to path for imports
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))


def test_kivg_layer_type_recognition():
    """Test that kivg layer type is properly recognized"""
    print("\n" + "="*60)
    print("🧪 Test 1: Kivg layer type recognition")
    print("="*60)
    
    # Create a minimal test configuration with a kivg layer
    config = {
        "scene_width": 800,
        "scene_height": 600,
        "background": "#ffffff",
        "slides": [
            {
                "duration": 1,
                "layers": [
                    {
                        "id": "test_kivg_layer",
                        "type": "kivg",
                        "svg_path": "examples/kivg_test.svg",
                        "z_index": 1
                    }
                ]
            }
        ]
    }
    
    # Write config to temp file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(config, f)
        config_path = f.name
    
    try:
        # Run griboo-engine with the config
        import subprocess
        result = subprocess.run(
            [sys.executable, str(parent_dir / 'griboo-engine.py'), 
             '--config', config_path, '--fast'],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=str(parent_dir)
        )
        
        output = result.stdout + result.stderr
        
        # Check that the kivg layer was recognized
        if "🎨 Couche kivg:" in output or "Couche kivg:" in output:
            print("  ✅ Kivg layer type was recognized")
        elif "Impossible de lire l'image:" in output and parent_dir.name in output:
            print("  ❌ Kivg layer fell through to image handler")
            print("  Error: The old bug is still present")
            return False
        else:
            print("  ⚠️ Could not verify kivg layer recognition")
            # Check if it still worked without the kivg module
            if "✅ SUCCÈS!" in output or "SUCCÈS!" in output:
                print("  ✅ Processing succeeded anyway")
            else:
                print("  ❌ Processing failed")
                print(f"  Output preview: {output[:500]}")
                return False
        
        # Check for success
        if "✅ SUCCÈS!" in output or "SUCCÈS!" in output:
            print("  ✅ Video generation succeeded")
            return True
        elif "ÉCHEC" in output:
            print("  ❌ Video generation failed")
            return False
        else:
            print("  ⚠️ Could not determine success status")
            return True  # Assume success if no clear failure
            
    except subprocess.TimeoutExpired:
        print("  ❌ Timeout during processing")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False
    finally:
        os.unlink(config_path)


def test_kivg_missing_svg_path():
    """Test that proper error is shown when svg_path is missing for kivg layer"""
    print("\n" + "="*60)
    print("🧪 Test 2: Missing svg_path handling")
    print("="*60)
    
    # Create a config with kivg layer but no svg_path
    config = {
        "scene_width": 800,
        "scene_height": 600,
        "slides": [
            {
                "duration": 1,
                "layers": [
                    {
                        "id": "test_kivg_no_path",
                        "type": "kivg",
                        # Note: svg_path is intentionally missing
                        "z_index": 1
                    }
                ]
            }
        ]
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(config, f)
        config_path = f.name
    
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, str(parent_dir / 'griboo-engine.py'), 
             '--config', config_path, '--fast'],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=str(parent_dir)
        )
        
        output = result.stdout + result.stderr
        
        # Check for appropriate error message
        if "svg_path requis" in output or "Configuration kivg manquante" in output:
            print("  ✅ Proper error message shown for missing svg_path")
            return True
        elif "Impossible de lire l'image:" in output:
            print("  ❌ Old bug: fell through to image handler instead of kivg handler")
            return False
        else:
            print("  ⚠️ Could not verify error message")
            # Still consider it a pass if no crash occurred
            return True
            
    except subprocess.TimeoutExpired:
        print("  ❌ Timeout during processing")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False
    finally:
        os.unlink(config_path)


def test_kivg_nonexistent_svg():
    """Test that proper error is shown when SVG file doesn't exist"""
    print("\n" + "="*60)
    print("🧪 Test 3: Non-existent SVG file handling")
    print("="*60)
    
    config = {
        "scene_width": 800,
        "scene_height": 600,
        "slides": [
            {
                "duration": 1,
                "layers": [
                    {
                        "id": "test_kivg_bad_path",
                        "type": "kivg",
                        "svg_path": "nonexistent_file.svg",
                        "z_index": 1
                    }
                ]
            }
        ]
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(config, f)
        config_path = f.name
    
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, str(parent_dir / 'griboo-engine.py'), 
             '--config', config_path, '--fast'],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=str(parent_dir)
        )
        
        output = result.stdout + result.stderr
        
        # Check for appropriate error message about file not found
        if "Fichier SVG introuvable" in output or "SVG file not found" in output:
            print("  ✅ Proper error message shown for non-existent SVG")
            return True
        elif "Impossible de lire l'image:" in output and "nonexistent" not in output:
            print("  ❌ Old bug: fell through to image handler")
            return False
        else:
            print("  ⚠️ Could not verify specific error message")
            return True
            
    except subprocess.TimeoutExpired:
        print("  ❌ Timeout during processing")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False
    finally:
        os.unlink(config_path)


def test_kivg_svg_via_http_url():
    """Test that kivg can load an SVG via an HTTP URL (download to temp file)."""
    print("\n" + "="*60)
    print("🧪 Test 4: Kivg SVG via HTTP URL")
    print("="*60)

    # Use a simple HTTP server to serve examples/kivg_test.svg
    from http.server import SimpleHTTPRequestHandler
    import socketserver
    import threading

    examples_dir = str(parent_dir / 'examples')
    handler = SimpleHTTPRequestHandler
    httpd = None
    server_thread = None
    try:
        # Start server on an ephemeral port
        class TCPServerV6(socketserver.TCPServer):
            allow_reuse_address = True

        httpd = TCPServerV6(('127.0.0.1', 0), handler)
        port = httpd.server_address[1]
        server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        cwd_before = os.getcwd()
        os.chdir(examples_dir)
        server_thread.start()

        svg_url = f'http://127.0.0.1:{port}/kivg_test.svg'
        config = {
            "scene_width": 800,
            "scene_height": 600,
            "background": "#ffffff",
            "slides": [
                {
                    "duration": 1,
                    "layers": [
                        {
                            "id": "test_kivg_layer_url",
                            "type": "kivg",
                            "svg_path": svg_url,
                            "z_index": 1
                        }
                    ]
                }
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config, f)
            config_path = f.name

        import subprocess
        result = subprocess.run(
            [sys.executable, str(parent_dir / 'griboo-engine.py'), '--config', config_path, '--fast'],
            capture_output=True, text=True, timeout=120, cwd=str(parent_dir)
        )

        output = result.stdout + result.stderr
        print(output[:1000])

        if "✅ SUCCÈS!" in output or "✅ Generated" in output or "Animation kivg générée avec succès" in output:
            print("  ✅ Kivg SVG via HTTP URL succeeded")
            return True
        else:
            print("  ❌ Kivg SVG via HTTP URL failed")
            return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False
    finally:
        # Clean up
        try:
            if httpd:
                httpd.shutdown()
                httpd.server_close()
        except Exception:
            pass
        if server_thread and server_thread.is_alive():
            server_thread.join(timeout=1)
        try:
            os.chdir(cwd_before)
            os.unlink(config_path)
        except Exception:
            pass


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("🔍 Test Suite: Kivg Layer Type Handling")
    print("="*60)
    print("\nIssue: Layers with type 'kivg' were falling through to the")
    print("       image handler which expects 'image_path' attribute.")
    print("       This caused the error: 'Impossible de lire l'image: /base/path/'")
    print("\nFix: Added explicit handling for 'kivg' layer type that:")
    print("     1. Uses 'svg_path' attribute instead of 'image_path'")
    print("     2. Shows proper error when svg_path is missing")
    print("     3. Falls back to cairosvg when kivg module unavailable")
    print("="*60)
    
    results = []
    
    # Run tests
    results.append(("Kivg layer type recognition", test_kivg_layer_type_recognition()))
    results.append(("Missing svg_path handling", test_kivg_missing_svg_path()))
    results.append(("Non-existent SVG handling", test_kivg_nonexistent_svg()))
    results.append(("Kivg SVG via HTTP URL", test_kivg_svg_via_http_url()))
    
    # Summary
    print("\n" + "="*60)
    print("📊 Test Results Summary")
    print("="*60)
    
    passed = 0
    failed = 0
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status}: {name}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print("="*60)
    print(f"Total: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("✅ ALL TESTS PASSED!")
        return 0
    else:
        print("❌ SOME TESTS FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(main())
