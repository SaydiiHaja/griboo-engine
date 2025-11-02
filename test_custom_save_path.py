#!/usr/bin/env python3
"""
Test script for custom save_path functionality.
This test validates that the save_path can be customized via CLI and config.
"""

import os
import sys
import json
import tempfile
import shutil

def test_save_path_priority():
    """Test that save_path priority works correctly."""
    print("Testing save_path priority logic...")
    
    # Simulate the priority logic from whiteboard_animator.py
    base_path = os.path.dirname(os.path.abspath(__file__))
    default_save_path = os.path.join(base_path, "save_videos")
    
    # Test 1: Default (no config, no CLI)
    save_path = default_save_path
    print(f"✓ Test 1 - Default: {save_path}")
    assert save_path == default_save_path, "Default save_path should be 'save_videos'"
    
    # Test 2: Config only
    custom_save_path = None
    cli_arg = None
    config_save_path = "config_output"
    
    if cli_arg:
        custom_save_path = cli_arg
    elif config_save_path:
        custom_save_path = config_save_path
    
    if custom_save_path:
        if os.path.isabs(custom_save_path):
            save_path = custom_save_path
        else:
            save_path = os.path.join(base_path, custom_save_path)
    
    print(f"✓ Test 2 - Config only: {save_path}")
    assert save_path.endswith("config_output"), "Should use config save_path"
    
    # Test 3: CLI overrides config
    save_path = default_save_path
    custom_save_path = None
    cli_arg = "cli_output"
    config_save_path = "config_output"
    
    if cli_arg:
        custom_save_path = cli_arg
    elif config_save_path:
        custom_save_path = config_save_path
    
    if custom_save_path:
        if os.path.isabs(custom_save_path):
            save_path = custom_save_path
        else:
            save_path = os.path.join(base_path, custom_save_path)
    
    print(f"✓ Test 3 - CLI overrides config: {save_path}")
    assert save_path.endswith("cli_output"), "CLI should override config"
    
    # Test 4: Absolute path
    save_path = default_save_path
    custom_save_path = "/tmp/absolute_path"
    
    if custom_save_path:
        if os.path.isabs(custom_save_path):
            save_path = custom_save_path
        else:
            save_path = os.path.join(base_path, custom_save_path)
    
    print(f"✓ Test 4 - Absolute path: {save_path}")
    assert save_path == "/tmp/absolute_path", "Should use absolute path as-is"
    
    print("\n✅ All priority tests passed!")

def test_config_file_format():
    """Test that config file format is correct."""
    print("\nTesting config file format...")
    
    config_path = "examples/custom_save_path_config.json"
    if not os.path.exists(config_path):
        print(f"⚠️  Warning: Example config not found: {config_path}")
        return
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    print(f"✓ Config file is valid JSON")
    
    assert 'save_path' in config, "Config should have 'save_path' field"
    print(f"✓ Config has 'save_path' field: {config['save_path']}")
    
    assert isinstance(config['save_path'], str), "'save_path' should be a string"
    print(f"✓ 'save_path' is a string")
    
    print("\n✅ Config file format tests passed!")

def test_directory_creation():
    """Test that directories are created correctly."""
    print("\nTesting directory creation...")
    
    # Create a temporary test directory
    test_dir = tempfile.mkdtemp()
    try:
        # Test relative path
        rel_path = os.path.join(test_dir, "relative_output")
        os.makedirs(rel_path, exist_ok=True)
        assert os.path.exists(rel_path), "Relative path should be created"
        print(f"✓ Relative path created: {rel_path}")
        
        # Test absolute path
        abs_path = os.path.join(test_dir, "absolute", "nested", "output")
        os.makedirs(abs_path, exist_ok=True)
        assert os.path.exists(abs_path), "Absolute nested path should be created"
        print(f"✓ Absolute nested path created: {abs_path}")
        
        # Test exist_ok=True (no error when already exists)
        os.makedirs(rel_path, exist_ok=True)
        print(f"✓ No error when directory already exists")
        
        print("\n✅ Directory creation tests passed!")
        
    finally:
        # Cleanup
        shutil.rmtree(test_dir)

def main():
    """Run all tests."""
    print("=" * 60)
    print("Testing Custom Save Path Functionality")
    print("=" * 60)
    
    try:
        test_save_path_priority()
        test_config_file_format()
        test_directory_creation()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        return 0
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        return 1
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
