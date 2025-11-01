# Quick Start Guide

Get up and running with the Image Fingerprinting System in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages:
- Pillow (image processing)
- imagehash (perceptual hashing)
- opencv-python (computer vision)
- SQLAlchemy (database)
- reportlab (PDF generation)
- and more...

## Step 2: Generate Sample Images (Optional)

```bash
python scripts/generate_sample_images.py
```

This creates 20+ sample images in `resources/sample_images/` including:
- Exact duplicates
- Modified versions (resized, rotated, brightened, etc.)
- Various patterns and colors

## Step 3: Run the Application

```bash
python main.py
```

The application will:
- Create the database automatically
- Load configuration from `config.ini`
- Open the main window

## Step 4: Add Images to Database

### Option A: Single Image
1. Click **"Add Image"** button
2. Select an image file
3. Wait for processing
4. Image fingerprint is stored

### Option B: Batch Upload
1. Click **"Batch Upload"** button
2. Select the `resources/sample_images` folder
3. All images are processed automatically
4. View progress in the dialog

## Step 5: Search for Similar Images

1. Go to **"Search Image"** tab
2. Click **"Upload Query Image"**
3. Select an image to search for
4. Adjust threshold slider (default: 10)
5. Click **"Search"** button
6. View results with similarity scores

## Step 6: Export Results

After a search:
1. Click **"Export Results"**
2. Choose PDF or CSV format
3. Save the report

## Common Tasks

### Find Duplicates
- **Tools → Find Duplicates**
- Scans entire database for duplicate images

### View Database Statistics
- **Tools → Database Statistics**
- Shows total images, database size

### Adjust Settings
- **Tools → Settings**
- Configure threshold, processing options, GUI preferences

### Backup Database
- **File → Backup Database**
- Create a backup copy of your database

## Testing the System

### Test Exact Duplicates
1. Add `red_solid.jpg` to database
2. Add `red_solid_duplicate.jpg` to database
3. Search for either image
4. Should find the other with 100% similarity

### Test Modified Images
1. Add `blue_solid.jpg` to database
2. Add `blue_solid_resized.jpg` to database
3. Search for original
4. Should find resized version with high similarity

### Test Different Images
1. Add `red_solid.jpg` to database
2. Search for `blue_solid.jpg`
3. Should find no matches (or very low similarity)

## Troubleshooting

### "Module not found" error
```bash
pip install -r requirements.txt
```

### "Database connection failed"
- Check that `data/` directory exists
- Verify write permissions

### Images not loading
- Ensure file format is supported (JPG, PNG, BMP, GIF, TIFF, WebP)
- Check file is not corrupted

### Slow performance
- Reduce batch size in settings
- Increase worker threads
- Use smaller images

## Next Steps

- Read the **User Manual** (`docs/USER_MANUAL.md`)
- Review **Architecture** (`docs/ARCHITECTURE.md`)
- Run unit tests: `python -m pytest tests/`
- Explore advanced features

## Key Concepts

**Perceptual Hash**: A fingerprint that captures visual content
- Similar images have similar hashes
- Robust against minor modifications

**Hamming Distance**: Measures hash similarity
- 0 = identical
- 1-10 = very similar
- 11-20 = somewhat similar
- 20+ = different

**Threshold**: Maximum distance for a match
- Lower = stricter (fewer false positives)
- Higher = lenient (more matches, more false positives)

## Support

- Issues: Check `logs/app.log`
- Documentation: `docs/` folder
- Tests: `tests/` folder

---

**Ready to investigate!** 🔍
