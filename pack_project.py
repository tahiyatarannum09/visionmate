import shutil
import os
import datetime

def make_zip():
    # Source: Current Directory
    src_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Destination: Desktop
    # Go up two levels from FT/FT -> FT -> Desktop?
    # Actually let's just put it in the same dir for now to avoid permission issues, 
    # or try to put it on the Desktop if possible.
    # User path: c:\Users\HP\Desktop\FT\FT
    # Desktop: c:\Users\HP\Desktop
    
    desktop_path = os.path.join(os.environ['USERPROFILE'], 'Desktop')
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    zip_name = f"OrbitShare_v2_{timestamp}"
    output_path = os.path.join(desktop_path, zip_name)
    
    print(f"Zipping {src_dir} to {output_path}.zip...")
    
    shutil.make_archive(output_path, 'zip', src_dir)
    print(f"Created: {output_path}.zip")

if __name__ == "__main__":
    make_zip()
