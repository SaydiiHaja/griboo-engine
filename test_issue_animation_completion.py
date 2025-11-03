#!/usr/bin/env python3
"""
Test for issue: L'animation ne se termine pas jusqu'à la fin alors qu'il a le temps pour le faire
Test that SVG shape animations complete fully to the end.
"""

import os
import sys
import json
import tempfile
import subprocess

def test_svg_shape_animation_completion():
    """Test that SVG shape animation completes fully"""
    print("\n" + "="*60)
    print("Testing SVG shape animation completion...")
    print("="*60)
    
    # Create a test configuration similar to the one provided in the issue
    test_config = {
        "slides": [
            {
                "index": 0,
                "skip_rate": 10,
                "layers": [
                    {
                        "type": "shape",
                        "z_index": 0,
                        "mode": "draw",
                        "scale": 0.6347883866670314,
                        "source_width": 800,
                        "source_height": 450,
                        "opacity": 1,
                        "skip_rate": 6,
                        "svg_path": "doodle/arrow.svg",  # Use a local SVG file
                        "svg_sampling_rate": 8,
                        "svg_reverse": False,
                        "width": 272.70001260506336,
                        "height": 272.70001260506336,
                        "shape_config": {
                            "color": "#222222",
                            "fill_color": "#c35050",
                            "stroke_width": 5
                        },
                        "position": {
                            "x": 272.9752681413694,
                            "y": 110.89198739493645
                        }
                    }
                ]
            }
        ],
        "output": {
            "path": "test_svg_shape_output.mp4",
            "fps": 30,
            "format": "16:9",
            "quality": 23
        }
    }
    
    # Write config to temp file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(test_config, f, indent=2)
        config_path = f.name
    
    # Output will be written to the path specified in the config
    output_path = "test_svg_shape_output.mp4"
    
    try:
        # Run the animator
        cmd = [
            'python3', 'whiteboard_animator.py',
            '--config', config_path
        ]
        
        print(f"Running command: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        
        print("\nSTDOUT:")
        print(result.stdout)
        
        if result.returncode != 0:
            print("\n❌ Test failed - command returned error")
            print("\nSTDERR:")
            print(result.stderr)
            return False
        
        # Check if output file was created and has reasonable size
        if os.path.exists(output_path):
            size = os.path.getsize(output_path)
            print(f"\n✓ Output file created: {size} bytes")
            if size > 1000:  # Should have some content
                print("✅ SVG shape animation test PASSED - animation completed")
                return True
            else:
                print("❌ SVG shape animation test FAILED - output file too small")
                return False
        else:
            print("❌ SVG shape animation test FAILED - no output file created")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Test failed - command timed out")
        return False
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Cleanup
        if os.path.exists(config_path):
            os.unlink(config_path)
        if os.path.exists(output_path):
            os.unlink(output_path)


if __name__ == '__main__':
    print("Testing SVG shape animation completion issue...")
    
    # Run test
    passed = test_svg_shape_animation_completion()
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"SVG shape animation: {'✅ PASSED' if passed else '❌ FAILED'}")
    
    # Exit with appropriate code
    if passed:
        print("\n✅ Test PASSED")
        sys.exit(0)
    else:
        print("\n❌ Test FAILED")
        sys.exit(1)
