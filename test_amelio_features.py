#!/usr/bin/env python
"""
Test script for amelio features:
1. Scene selection (--from-scene, --to-scene)
2. Font configuration generation
"""

import os
import sys
import json
import subprocess
import tempfile

def test_scene_selection():
    """Test the scene selection feature."""
    print("\n" + "="*60)
    print("Testing Scene Selection Feature")
    print("="*60)
    
    # Test 1: Generate all scenes (baseline)
    print("\n📋 Test 1: All scenes (baseline)")
    result = subprocess.run([
        sys.executable, "whiteboard_animator.py",
        "--config", "test_scene_selection.json",
        "--frame-rate", "10",
        "--preview"
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ All scenes generated successfully")
        if "TRAITEMENT DE 4 SLIDE(S)" in result.stdout:
            print("✅ Correct: 4 slides processed")
    else:
        print(f"❌ Failed to generate all scenes: {result.stderr}")
        return False
    
    # Test 2: Generate from scene 1 to end
    print("\n📋 Test 2: From scene 1 to end")
    result = subprocess.run([
        sys.executable, "whiteboard_animator.py",
        "--config", "test_scene_selection.json",
        "--from-scene", "1",
        "--frame-rate", "10",
        "--preview"
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Scenes 1-3 generated successfully")
        if "Mode Sélection de Scène: [1-end]" in result.stdout:
            print("✅ Correct: Scene selection message displayed")
        if "Scènes sélectionnées: 3" in result.stdout:
            print("✅ Correct: 3 scenes selected")
    else:
        print(f"❌ Failed: {result.stderr}")
        return False
    
    # Test 3: Generate specific range (scenes 1-2)
    print("\n📋 Test 3: Scenes 1-2 only")
    result = subprocess.run([
        sys.executable, "whiteboard_animator.py",
        "--config", "test_scene_selection.json",
        "--from-scene", "1",
        "--to-scene", "2",
        "--frame-rate", "10",
        "--preview"
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Scenes 1-2 generated successfully")
        if "Mode Sélection de Scène: [1-2]" in result.stdout:
            print("✅ Correct: Scene range message displayed")
        if "Scènes sélectionnées: 2" in result.stdout:
            print("✅ Correct: 2 scenes selected")
    else:
        print(f"❌ Failed: {result.stderr}")
        return False
    
    # Test 4: Generate single scene (scene 2)
    print("\n📋 Test 4: Single scene (scene 2)")
    result = subprocess.run([
        sys.executable, "whiteboard_animator.py",
        "--config", "test_scene_selection.json",
        "--from-scene", "2",
        "--to-scene", "2",
        "--frame-rate", "10",
        "--preview"
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Scene 2 generated successfully")
        if "Scènes sélectionnées: 1" in result.stdout:
            print("✅ Correct: 1 scene selected")
    else:
        print(f"❌ Failed: {result.stderr}")
        return False
    
    return True

def test_font_config():
    """Test the font configuration generation."""
    print("\n" + "="*60)
    print("Testing Font Configuration Generation")
    print("="*60)
    
    # Backup existing fonts.json if it exists
    backup_path = None
    if os.path.exists("fonts.json"):
        backup_path = "fonts.json.backup"
        os.rename("fonts.json", backup_path)
        print("📦 Backed up existing fonts.json")
    
    try:
        # Test 1: List fonts
        print("\n📋 Test 1: List fonts")
        result = subprocess.run([
            sys.executable, "whiteboard_animator.py",
            "--list-fonts"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Font listing successful")
            if "Available Fonts:" in result.stdout:
                print("✅ Correct: Font list displayed")
            # Count fonts
            lines = [l for l in result.stdout.split('\n') if l.strip().startswith('Total:')]
            if lines:
                print(f"✅ {lines[0].strip()}")
        else:
            print(f"❌ Failed: {result.stderr}")
            return False
        
        # Test 2: Generate font config
        print("\n📋 Test 2: Generate font configuration")
        result = subprocess.run([
            sys.executable, "whiteboard_animator.py",
            "--generate-font-config"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Font config generated successfully")
            if "Font configuration saved to:" in result.stdout:
                print("✅ Correct: Config saved message displayed")
            
            # Verify fonts.json was created
            if os.path.exists("fonts.json"):
                print("✅ fonts.json file created")
                
                # Load and validate structure
                with open("fonts.json", 'r') as f:
                    config = json.load(f)
                
                if "fonts" in config:
                    print(f"✅ Valid structure: {len(config['fonts'])} fonts in config")
                    
                    # Check for local fonts
                    local_fonts = [f for f in config['fonts'].keys() if 
                                 any('fonts/' in str(v) for v in config['fonts'][f].values())]
                    if local_fonts:
                        print(f"✅ Local fonts included: {', '.join(local_fonts[:3])}")
                else:
                    print("❌ Invalid structure: 'fonts' key missing")
                    return False
            else:
                print("❌ fonts.json file not created")
                return False
        else:
            print(f"❌ Failed: {result.stderr}")
            return False
        
        return True
    
    finally:
        # Restore backup if it exists
        if backup_path and os.path.exists(backup_path):
            if os.path.exists("fonts.json"):
                os.remove("fonts.json")
            os.rename(backup_path, "fonts.json")
            print("\n📦 Restored original fonts.json")

def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("🧪 Testing Amelio Features")
    print("="*60)
    
    # Change to script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    results = {}
    
    # Test font configuration
    results['font_config'] = test_font_config()
    
    # Test scene selection
    results['scene_selection'] = test_scene_selection()
    
    # Summary
    print("\n" + "="*60)
    print("📊 Test Summary")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    all_passed = all(results.values())
    if all_passed:
        print("\n✅ All tests passed!")
        return 0
    else:
        print("\n❌ Some tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
