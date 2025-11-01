"""
Generate Sample Images for Testing

Creates a set of sample images with duplicates and variations
for demonstrating the image fingerprinting system.
"""

import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random

# Create output directory
OUTPUT_DIR = 'resources/sample_images'
os.makedirs(OUTPUT_DIR, exist_ok=True)

def create_solid_color_image(filename, color, size=(400, 400)):
    """Create a solid color image."""
    img = Image.new('RGB', size, color=color)
    img.save(os.path.join(OUTPUT_DIR, filename))
    print(f"Created: {filename}")

def create_gradient_image(filename, color1, color2, size=(400, 400)):
    """Create a gradient image."""
    img = Image.new('RGB', size)
    draw = ImageDraw.Draw(img)
    
    for y in range(size[1]):
        r = int(color1[0] + (color2[0] - color1[0]) * y / size[1])
        g = int(color1[1] + (color2[1] - color1[1]) * y / size[1])
        b = int(color1[2] + (color2[2] - color1[2]) * y / size[1])
        draw.line([(0, y), (size[0], y)], fill=(r, g, b))
    
    img.save(os.path.join(OUTPUT_DIR, filename))
    print(f"Created: {filename}")

def create_pattern_image(filename, pattern_type='checkerboard', size=(400, 400)):
    """Create a patterned image."""
    img = Image.new('RGB', size, color='white')
    draw = ImageDraw.Draw(img)
    
    if pattern_type == 'checkerboard':
        square_size = 50
        for i in range(0, size[0], square_size):
            for j in range(0, size[1], square_size):
                if (i // square_size + j // square_size) % 2 == 0:
                    draw.rectangle([i, j, i+square_size, j+square_size], fill='black')
    
    elif pattern_type == 'stripes':
        stripe_width = 40
        for i in range(0, size[0], stripe_width * 2):
            draw.rectangle([i, 0, i+stripe_width, size[1]], fill='blue')
    
    elif pattern_type == 'circles':
        for _ in range(20):
            x = random.randint(0, size[0])
            y = random.randint(0, size[1])
            r = random.randint(20, 60)
            color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
            draw.ellipse([x-r, y-r, x+r, y+r], fill=color)
    
    img.save(os.path.join(OUTPUT_DIR, filename))
    print(f"Created: {filename}")

def create_text_image(filename, text, size=(400, 400)):
    """Create an image with text."""
    img = Image.new('RGB', size, color='white')
    draw = ImageDraw.Draw(img)
    
    # Try to use a font, fall back to default if not available
    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except:
        font = ImageFont.load_default()
    
    # Calculate text position
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size[0] - text_width) // 2
    y = (size[1] - text_height) // 2
    
    draw.text((x, y), text, fill='black', font=font)
    img.save(os.path.join(OUTPUT_DIR, filename))
    print(f"Created: {filename}")

def create_modified_version(original_filename, new_filename, modification='resize'):
    """Create a modified version of an image."""
    original_path = os.path.join(OUTPUT_DIR, original_filename)
    new_path = os.path.join(OUTPUT_DIR, new_filename)
    
    img = Image.open(original_path)
    
    if modification == 'resize':
        img = img.resize((300, 300))
    elif modification == 'rotate':
        img = img.rotate(45, expand=True)
    elif modification == 'brightness':
        from PIL import ImageEnhance
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(1.5)
    elif modification == 'blur':
        img = img.filter(ImageFilter.GaussianBlur(radius=5))
    elif modification == 'crop':
        width, height = img.size
        img = img.crop((50, 50, width-50, height-50))
    
    img.save(new_path)
    print(f"Created modified: {new_filename} ({modification})")

def main():
    """Generate all sample images."""
    print("Generating sample images...")
    print("=" * 50)
    
    # 1. Solid color images
    print("\n1. Creating solid color images...")
    create_solid_color_image('red_solid.jpg', 'red')
    create_solid_color_image('blue_solid.jpg', 'blue')
    create_solid_color_image('green_solid.jpg', 'green')
    
    # 2. Gradient images
    print("\n2. Creating gradient images...")
    create_gradient_image('gradient_red_blue.jpg', (255, 0, 0), (0, 0, 255))
    create_gradient_image('gradient_green_yellow.jpg', (0, 255, 0), (255, 255, 0))
    
    # 3. Pattern images
    print("\n3. Creating pattern images...")
    create_pattern_image('checkerboard.jpg', 'checkerboard')
    create_pattern_image('stripes.jpg', 'stripes')
    create_pattern_image('circles.jpg', 'circles')
    
    # 4. Text images
    print("\n4. Creating text images...")
    create_text_image('text_hello.jpg', 'HELLO')
    create_text_image('text_world.jpg', 'WORLD')
    create_text_image('text_test.jpg', 'TEST')
    
    # 5. Create duplicates (exact copies)
    print("\n5. Creating duplicate images...")
    img = Image.open(os.path.join(OUTPUT_DIR, 'red_solid.jpg'))
    img.save(os.path.join(OUTPUT_DIR, 'red_solid_duplicate.jpg'))
    print("Created: red_solid_duplicate.jpg (exact duplicate)")
    
    img = Image.open(os.path.join(OUTPUT_DIR, 'checkerboard.jpg'))
    img.save(os.path.join(OUTPUT_DIR, 'checkerboard_duplicate.jpg'))
    print("Created: checkerboard_duplicate.jpg (exact duplicate)")
    
    # 6. Create modified versions
    print("\n6. Creating modified versions...")
    create_modified_version('blue_solid.jpg', 'blue_solid_resized.jpg', 'resize')
    create_modified_version('gradient_red_blue.jpg', 'gradient_red_blue_rotated.jpg', 'rotate')
    create_modified_version('circles.jpg', 'circles_bright.jpg', 'brightness')
    create_modified_version('stripes.jpg', 'stripes_blurred.jpg', 'blur')
    create_modified_version('checkerboard.jpg', 'checkerboard_cropped.jpg', 'crop')
    
    print("\n" + "=" * 50)
    print(f"Sample image generation complete!")
    print(f"Total images created: {len(os.listdir(OUTPUT_DIR))}")
    print(f"Location: {os.path.abspath(OUTPUT_DIR)}")
    print("\nImage categories:")
    print("  - Exact duplicates: 2 pairs")
    print("  - Modified versions: 5 images")
    print("  - Unique images: remaining")
    print("\nUse these images to test:")
    print("  1. Exact duplicate detection")
    print("  2. Similar image matching")
    print("  3. Modified image detection")
    print("  4. Batch processing")

if __name__ == '__main__':
    main()
