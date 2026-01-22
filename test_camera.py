import cv2
import time

def test_camera():
    print("Testing Camera Access...")
    
    # Try multiple indices and backends
    indices = [0, 1]
    backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]
    
    for idx in indices:
        for backend in backends:
            print(f"\nTrying Camera Index {idx} with Backend {backend}...")
            cap = cv2.VideoCapture(idx, backend)
            
            if cap.isOpened():
                print("  SUCCESS: Camera opened!")
                ret, frame = cap.read()
                if ret and frame is not None:
                    print(f"  SUCCESS: Frame captured! Resolution: {frame.shape}")
                    cap.release()
                    return True
                else:
                    print("  WARNING: Camera opened but returned empty frame.")
                cap.release()
            else:
                print("  FAILED: Could not open camera.")
                
    print("\n[CONCLUSION] Could not initialize ANY camera.")
    return False

if __name__ == "__main__":
    test_camera()
