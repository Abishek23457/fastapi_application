from PIL import Image
import os

def remove_border(image_path):
    try:
        img = Image.open(image_path)
        # Check if 0,0 is blue-ish (the border color)
        # The border looks like a gradient/glow, usually blue/cyan
        # We can implement a simple crop. 
        # Assuming the border is added by the tool, it might be a specific size.
        # Let's try to auto-crop by finding the bounding box of non-border content?
        # Or just checking corners.
        
        # Let's check the corner pixel
        p = img.getpixel((0, 0))
        print(f"Checking {os.path.basename(image_path)} pixel (0,0): {p}")
        
        # If it's a screenshot, (0,0) is usually part of the web page (often white or dark gray)
        # If it's the "AI border", it might be blue/transparent/colored.
        
        # Heuristic: If we detect the frame, we crop.
        # Let's assume a fixed border size if detected, or use bbox.
        # For now, let's just REPORT the colors to decide how to crop.
        
    except Exception as e:
        print(f"Error processing {image_path}: {e}")

images = [
    r"C:/Users/abish/.gemini/antigravity/brain/dd755a01-4453-4fe2-9caf-5071020f7035/no_tanstack_logos_1765864414289.png",
    r"C:/Users/abish/.gemini/antigravity/brain/dd755a01-4453-4fe2-9caf-5071020f7035/updated_footer_1765864808359.png",
    r"C:/Users/abish/.gemini/antigravity/brain/dd755a01-4453-4fe2-9caf-5071020f7035/docs_final_1765865489774.png",
    r"C:/Users/abish/.gemini/antigravity/brain/dd755a01-4453-4fe2-9caf-5071020f7035/redoc_final_verification_1765865601068.png",
    r"C:/Users/abish/.gemini/antigravity/brain/dd755a01-4453-4fe2-9caf-5071020f7035/health_check_response_1765863971190.png"
]

for img_path in images:
    if os.path.exists(img_path):
        remove_border(img_path)
    else:
        print(f"File not found: {img_path}")
