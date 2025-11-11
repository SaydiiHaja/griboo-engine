#!/usr/bin/env python3
"""
Comprehensive test script to verify:
1. path_extractor module is available
2. flood_fill animation works
3. coloriage animation works (horizontal, vertical, diagonal)
4. path_follow with shape extraction from SVG works
"""

import os
import sys
import subprocess
import time

def run_command(cmd, description):
    """Run a command and report results"""
    print("\n" + "="*70)
    print(f"🧪 TEST: {description}")
    print("="*70)
    print(f"Command: {' '.join(cmd)}")
    print()
    
    start_time = time.time()
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120
        )
        elapsed = time.time() - start_time
        
        # Check if path_extractor warning appears
        if "⚠️ path_extractor module non disponible" in result.stdout:
            print("❌ FAILED: path_extractor module still not available!")
            print(result.stdout)
            return False
        
        # Check for success indicators
        if result.returncode == 0 or "✅" in result.stdout:
            print(f"✅ SUCCESS (completed in {elapsed:.1f}s)")
            
            # Show relevant output lines
            output_lines = result.stdout.split('\n')
            important_lines = [
                line for line in output_lines
                if any(marker in line for marker in ['✅', '🎬', '📝', '🖌️', '⚠️', 'path_extractor'])
            ]
            
            if important_lines:
                print("\nKey output:")
                for line in important_lines[-10:]:  # Show last 10 important lines
                    print(f"  {line}")
            
            return True
        else:
            print(f"❌ FAILED (exit code: {result.returncode})")
            print("\nStdout:")
            print(result.stdout[-500:] if len(result.stdout) > 500 else result.stdout)
            if result.stderr:
                print("\nStderr:")
                print(result.stderr[-500:] if len(result.stderr) > 500 else result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print(f"❌ FAILED: Command timed out after 120s")
        return False
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False

def main():
    """Run all feature tests"""
    print("\n" + "🎬 "*30)
    print("WHITEBOARD ANIMATOR - COMPREHENSIVE FEATURE TEST")
    print("🎬 "*30 + "\n")
    
    # Change to repo directory
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(repo_dir)
    
    tests = [
        {
            "name": "Flood Fill Animation",
            "config": "examples/test_flood_fill.json",
            "description": "Testing flood_fill mode with SVG"
        },
        {
            "name": "Coloriage Horizontal",
            "config": "examples/test_coloriage_horizontal.json",
            "description": "Testing coloriage mode with horizontal pattern"
        },
        {
            "name": "Coloriage Vertical",
            "config": "examples/test_coloriage_vertical.json",
            "description": "Testing coloriage mode with vertical pattern"
        },
        {
            "name": "Coloriage Diagonal",
            "config": "examples/test_coloriage_diagonal.json",
            "description": "Testing coloriage mode with diagonal pattern"
        },
        {
            "name": "Shape Path Follow",
            "config": "examples/test_shape_path_follow.json",
            "description": "Testing path_follow with auto-extracted SVG shape"
        }
    ]
    
    results = []
    
    for test in tests:
        cmd = [
            sys.executable,
            "whiteboard_animator.py",
            "--config",
            test["config"]
        ]
        
        success = run_command(cmd, f"{test['name']}: {test['description']}")
        results.append((test["name"], success))
        
        # Short pause between tests
        time.sleep(1)
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print("\n" + "="*70)
    print(f"TOTAL: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED!")
    else:
        print(f"⚠️  {total - passed} test(s) failed")
    
    print("="*70)
    
    # List generated videos
    save_dir = "save_videos"
    if os.path.exists(save_dir):
        videos = [f for f in os.listdir(save_dir) if f.endswith('.mp4')]
        if videos:
            print(f"\n📹 Generated {len(videos)} video(s) in {save_dir}/:")
            for video in sorted(videos)[-5:]:  # Show last 5
                video_path = os.path.join(save_dir, video)
                size_mb = os.path.getsize(video_path) / (1024 * 1024)
                print(f"   - {video} ({size_mb:.1f} MB)")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
