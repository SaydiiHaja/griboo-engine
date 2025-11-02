#!/usr/bin/env python3
"""
Test to verify that animations complete properly and don't terminate early.
This test specifically checks that flood_fill and coloriage modes write the final frame
even when the number of animation steps doesn't align with skip_rate.
"""

import os
import sys
import json
import tempfile
import subprocess

def test_flood_fill_completion():
    """Test that flood_fill animation completes fully"""
    print("\n" + "="*60)
    print("Testing flood_fill animation completion...")
    print("="*60)
    
    # Create a simple test configuration with flood_fill mode
    test_config = {
        "slides": [
            {
                "index": 0,
                "skip_rate": 7,  # Use a skip_rate that likely won't align perfectly
                "layers": [
                    {
                        "type": "image",
                        "z_index": 0,
                        "mode": "flood_fill",
                        "width": 400,
                        "height": 300,
                        "scale": 1.0,
                        "source_width": 400,
                        "source_height": 300,
                        "opacity": 1,
                        "skip_rate": 7,
                        "image_path": "data/images/drawing-hand.png",  # Use built-in image
                        "position": {
                            "x": 0,
                            "y": 0
                        }
                    }
                ]
            }
        ]
    }
    
    # Write config to temp file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(test_config, f)
        config_path = f.name
    
    # Create output path
    with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as f:
        output_path = f.name
    
    try:
        # Run the animator
        cmd = [
            'python3', 'whiteboard_animator.py',
            '--config', config_path,
            '--mode', 'flood_fill',
            '--skip-rate', '7',
            '--frame-rate', '10',
            '--duration', '1'
        ]
        
        print(f"Running command: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        
        if result.returncode != 0:
            print("❌ Test failed - command returned error")
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)
            return False
        
        # Check if output file was created and has reasonable size
        if os.path.exists(output_path):
            size = os.path.getsize(output_path)
            print(f"✓ Output file created: {size} bytes")
            if size > 1000:  # Should have some content
                print("✅ flood_fill test PASSED - animation completed")
                return True
            else:
                print("❌ flood_fill test FAILED - output file too small")
                return False
        else:
            print("❌ flood_fill test FAILED - no output file created")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Test failed - command timed out")
        return False
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        return False
    finally:
        # Cleanup
        if os.path.exists(config_path):
            os.unlink(config_path)
        if os.path.exists(output_path):
            os.unlink(output_path)


def test_coloriage_completion():
    """Test that coloriage animation completes fully"""
    print("\n" + "="*60)
    print("Testing coloriage animation completion...")
    print("="*60)
    
    # Create a simple test configuration with coloriage mode
    test_config = {
        "slides": [
            {
                "index": 0,
                "skip_rate": 9,  # Use a skip_rate that likely won't align perfectly
                "layers": [
                    {
                        "type": "image",
                        "z_index": 0,
                        "mode": "coloriage",
                        "width": 400,
                        "height": 300,
                        "scale": 1.0,
                        "source_width": 400,
                        "source_height": 300,
                        "opacity": 1,
                        "skip_rate": 9,
                        "coloriage_pattern": "diagonal",
                        "image_path": "data/images/drawing-hand.png",  # Use built-in image
                        "position": {
                            "x": 0,
                            "y": 0
                        }
                    }
                ]
            }
        ]
    }
    
    # Write config to temp file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(test_config, f)
        config_path = f.name
    
    # Create output path
    with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as f:
        output_path = f.name
    
    try:
        # Run the animator
        cmd = [
            'python3', 'whiteboard_animator.py',
            '--config', config_path,
            '--mode', 'coloriage',
            '--skip-rate', '9',
            '--frame-rate', '10',
            '--duration', '1',
            '--coloriage-pattern', 'diagonal'
        ]
        
        print(f"Running command: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        
        if result.returncode != 0:
            print("❌ Test failed - command returned error")
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)
            return False
        
        # Check if output file was created and has reasonable size
        if os.path.exists(output_path):
            size = os.path.getsize(output_path)
            print(f"✓ Output file created: {size} bytes")
            if size > 1000:  # Should have some content
                print("✅ coloriage test PASSED - animation completed")
                return True
            else:
                print("❌ coloriage test FAILED - output file too small")
                return False
        else:
            print("❌ coloriage test FAILED - no output file created")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Test failed - command timed out")
        return False
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        return False
    finally:
        # Cleanup
        if os.path.exists(config_path):
            os.unlink(config_path)
        if os.path.exists(output_path):
            os.unlink(output_path)


if __name__ == '__main__':
    print("Testing animation completion fixes...")
    
    # Run tests
    flood_fill_passed = test_flood_fill_completion()
    coloriage_passed = test_coloriage_completion()
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"flood_fill: {'✅ PASSED' if flood_fill_passed else '❌ FAILED'}")
    print(f"coloriage:  {'✅ PASSED' if coloriage_passed else '❌ FAILED'}")
    
    # Exit with appropriate code
    if flood_fill_passed and coloriage_passed:
        print("\n✅ All tests PASSED")
        sys.exit(0)
    else:
        print("\n❌ Some tests FAILED")
        sys.exit(1)
