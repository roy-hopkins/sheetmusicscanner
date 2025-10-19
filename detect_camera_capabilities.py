"""
Utility script to detect camera capabilities and maximum resolution.
"""
import cv2
import json

def test_camera_resolution(camera_index=0):
    """Test various resolutions to find the maximum supported by the camera."""
    
    # Common resolutions to test (width, height)
    test_resolutions = [
        (7680, 4320),  # 8K
        (3840, 2160),  # 4K UHD
        (2560, 1440),  # 2K QHD
        (1920, 1080),  # 1080p Full HD
        (1280, 720),   # 720p HD
        (640, 480),    # VGA
    ]
    
    print(f"Testing camera {camera_index}...")
    print("-" * 60)
    
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        print(f"Error: Could not open camera {camera_index}")
        return None
    
    supported_resolutions = []
    max_resolution = None
    
    for width, height in test_resolutions:
        # Try to set resolution
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        
        # Check what resolution was actually set
        actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Read a test frame to verify it works
        try:
            ret, frame = cap.read()
            
            if ret and frame is not None:
                actual_frame_height, actual_frame_width = frame.shape[:2]
                
                resolution_name = get_resolution_name(actual_width, actual_height)
                
                print(f"Requested: {width}x{height} -> Got: {actual_width}x{actual_height} "
                      f"(Frame: {actual_frame_width}x{actual_frame_height}) [{resolution_name}] ✓")
                
                # Store unique supported resolutions
                res_tuple = (actual_width, actual_height)
                if res_tuple not in supported_resolutions:
                    supported_resolutions.append(res_tuple)
                    
                    if max_resolution is None or (actual_width * actual_height) > (max_resolution[0] * max_resolution[1]):
                        max_resolution = res_tuple
        except Exception as e:
            print(f"Requested: {width}x{height} -> Error reading frame: {str(e)[:50]}...")
    
    cap.release()
    
    print("-" * 60)
    print(f"\nSupported resolutions found: {len(supported_resolutions)}")
    for width, height in supported_resolutions:
        print(f"  {width}x{height} ({get_resolution_name(width, height)})")
    
    if max_resolution:
        print(f"\n✨ Maximum resolution: {max_resolution[0]}x{max_resolution[1]} "
              f"({get_resolution_name(max_resolution[0], max_resolution[1])})")
        print(f"   Megapixels: {(max_resolution[0] * max_resolution[1]) / 1_000_000:.2f} MP")
    
    return max_resolution

def get_resolution_name(width, height):
    """Get common name for resolution."""
    resolutions = {
        (7680, 4320): "8K UHD",
        (3840, 2160): "4K UHD",
        (2560, 1440): "2K QHD",
        (1920, 1080): "1080p Full HD",
        (1280, 720): "720p HD",
        (640, 480): "VGA",
    }
    return resolutions.get((width, height), "Custom")

def update_config_with_max_resolution(max_resolution):
    """Update config.json with maximum resolution."""
    if max_resolution is None:
        print("\nCould not determine maximum resolution.")
        return
    
    config_path = "config.json"
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        old_width = config["camera_resolution"]["width"]
        old_height = config["camera_resolution"]["height"]
        
        config["camera_resolution"]["width"] = max_resolution[0]
        config["camera_resolution"]["height"] = max_resolution[1]
        
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"\n✅ Updated config.json:")
        print(f"   Old resolution: {old_width}x{old_height}")
        print(f"   New resolution: {max_resolution[0]}x{max_resolution[1]}")
        print(f"\nRestart the scanner application to use the new resolution.")
        
    except Exception as e:
        print(f"\n❌ Error updating config: {e}")

if __name__ == "__main__":
    print("Camera Capability Detector")
    print("=" * 60)
    
    max_res = test_camera_resolution(camera_index=0)
    
    if max_res:
        response = input("\nUpdate config.json with maximum resolution? (y/n): ")
        if response.lower() == 'y':
            update_config_with_max_resolution(max_res)
    
    print("\nDone!")
