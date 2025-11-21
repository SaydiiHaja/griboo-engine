import cv2
import numpy as np
import os
import sys
import json
import shutil

# Add parent directory to path to import griboo-engine
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Mock arguments class
class MockArgs:
    def __init__(self):
        self.image_paths = []
        self.split_len = 15
        self.frame_rate = 30
        self.skip_rate = 8
        self.bg_skip_rate = 20
        self.duration = 3
        self.mode = 'draw'
        self.coloriage_pattern = 'horizontal'
        self.aspect_ratio = 'original'
        self.quality = 23
        self.watermark = None
        self.watermark_position = 'bottom-right'
        self.watermark_opacity = 0.5
        self.watermark_scale = 0.1
        self.export_json = False
        self.transition = 'erase_board'  # Testing this transition
        self.transition_duration = 2.0
        self.audio_config = None
        self.background_music = None
        self.music_volume = 0.5
        self.music_fade_in = 0
        self.music_fade_out = 0
        self.enable_typewriter_sound = False
        self.enable_drawing_sound = False
        self.from_scene = None
        self.to_scene = None

def create_test_images():
    # Create two simple test images
    img1 = np.ones((720, 1280, 3), dtype=np.uint8) * 255
    cv2.putText(img1, "SCENE 1", (400, 360), cv2.FONT_HERSHEY_SIMPLEX, 4, (0, 0, 255), 5)
    cv2.circle(img1, (640, 360), 200, (255, 0, 0), 5)
    
    img2 = np.ones((720, 1280, 3), dtype=np.uint8) * 255
    cv2.putText(img2, "SCENE 2", (400, 360), cv2.FONT_HERSHEY_SIMPLEX, 4, (0, 255, 0), 5)
    cv2.rectangle(img2, (300, 200), (980, 520), (0, 0, 0), 5)
    
    os.makedirs("test_data", exist_ok=True)
    cv2.imwrite("test_data/scene1.png", img1)
    cv2.imwrite("test_data/scene2.png", img2)
    
    return ["test_data/scene1.png", "test_data/scene2.png"]

def test_erase_transition():
    print("🧪 Testing erase_board transition...")
    
    # Create test images
    image_paths = create_test_images()
    
    # Import process_multiple_images from griboo-engine
    # We need to import it dynamically because of the hyphen in the filename
    import importlib.util
    spec = importlib.util.spec_from_file_location("griboo_engine", "griboo-engine.py")
    griboo_engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(griboo_engine)
    
    # Run processing
    result = griboo_engine.process_multiple_images(
        image_paths,
        split_len=15,
        frame_rate=30,
        object_skip_rate=8,
        bg_object_skip_rate=20,
        main_img_duration=1,
        transition='erase_board',
        transition_duration=2.0,
        save_path_param="test_output"
    )
    
    if result['status']:
        print(f"✅ Test passed! Video generated at: {result['message']}")
        return True
    else:
        print(f"❌ Test failed: {result['message']}")
        return False

if __name__ == "__main__":
    success = test_erase_transition()
    # Cleanup
    # shutil.rmtree("test_data", ignore_errors=True)
    sys.exit(0 if success else 1)
