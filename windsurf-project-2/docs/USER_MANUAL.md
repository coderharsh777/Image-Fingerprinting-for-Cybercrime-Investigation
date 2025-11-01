# Image Fingerprinting System - User Manual

## Table of Contents

1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Main Interface](#main-interface)
4. [Fingerprint Database Tab](#fingerprint-database-tab)
5. [Search Image Tab](#search-image-tab)
6. [Settings](#settings)
7. [Reports and Export](#reports-and-export)
8. [Best Practices](#best-practices)
9. [Troubleshooting](#troubleshooting)

---

## Introduction

The Image Fingerprinting System is a digital forensics tool designed for cybercrime investigators to:
- Generate perceptual hashes (fingerprints) of images
- Store and manage a database of image fingerprints
- Search for similar or duplicate images
- Detect tampered or altered images
- Generate forensic reports

### Key Concepts

**Perceptual Hash**: A digital fingerprint that captures the visual content of an image. Unlike cryptographic hashes, perceptual hashes are similar for visually similar images.

**Hamming Distance**: A measure of similarity between two hashes. Lower distance means more similar images.

**Threshold**: The maximum Hamming distance for considering two images as matches. Lower threshold = stricter matching.

---

## Getting Started

### First Launch

1. **Start the Application**
   ```bash
   python main.py
   ```

2. **Initial Setup**
   - The database will be created automatically in `data/fingerprints.db`
   - Default configuration will be loaded from `config.ini`
   - Log files will be created in `logs/`

3. **Main Window**
   - The application opens with two tabs: "Fingerprint Database" and "Search Image"
   - Status bar at the bottom shows database statistics

---

## Main Interface

### Menu Bar

#### File Menu
- **Add Image**: Add a single image to the database
- **Batch Upload**: Add multiple images from a folder
- **Export Database**: Export all fingerprints to CSV
- **Backup Database**: Create a backup of the database
- **Exit**: Close the application

#### Tools Menu
- **Find Duplicates**: Scan database for duplicate images
- **Database Statistics**: View database size and entry count
- **Audit Log**: View all operations performed
- **Settings**: Configure application settings

#### Help Menu
- **User Manual**: Open this manual
- **About**: View application information

### Status Bar

- **Left**: Current operation status
- **Right**: Database statistics (total images, database size)

---

## Fingerprint Database Tab

### Overview

This tab displays all images in the fingerprint database and allows you to add or remove entries.

### Adding Images

#### Single Image
1. Click **"Add Image"** button
2. Select an image file (JPG, PNG, BMP, GIF, TIFF, WEBP)
3. The image is processed and added to the database
4. A success message shows the assigned ID

#### Batch Upload
1. Click **"Batch Upload"** button
2. Select a folder containing images
3. All supported images in the folder (and subfolders) are processed
4. Progress window shows processing status
5. Summary shows how many images were successfully added

### Viewing Database Entries

The database view shows:
- **ID**: Unique identifier
- **Filename**: Name of the image file
- **Size**: File size in MB
- **Dimensions**: Width x Height in pixels
- **Added**: Date and time when added

### Details Panel

When you select an entry:
- **Thumbnail**: Visual preview of the image
- **Details**: Complete information including:
  - File path
  - Perceptual hashes (pHash, dHash, wHash)
  - EXIF metadata
  - Who added the image

### Searching Database

1. Enter search term in the search box
2. Press Enter or click **"Search"**
3. Results are filtered by filename
4. Click **"Refresh"** to show all entries again

### Removing Entries

1. Select an entry in the list
2. Click **"Remove Selected"**
3. Confirm the deletion
4. Entry is removed from database (original file is not deleted)

---

## Search Image Tab

### Overview

This tab allows you to search for similar images in the database.

### Uploading Query Image

1. Click **"Upload Query Image"**
2. Select the image you want to search for
3. Thumbnail and metadata are displayed
4. **"Search"** button becomes enabled

### Setting Search Parameters

**Similarity Threshold Slider**
- Range: 0-20 (default: 10)
- **0-5**: Very strict (only near-identical images)
- **6-10**: Moderate (recommended for most cases)
- **11-15**: Lenient (catches more variations)
- **16-20**: Very lenient (may include false positives)

### Performing Search

1. Ensure query image is loaded
2. Adjust threshold if needed
3. Click **"Search"** button
4. Progress window appears during search
5. Results are displayed when complete

### Understanding Results

Results table shows:
- **Rank**: Position in results (1 = best match)
- **Filename**: Name of matching image
- **Similarity**: Percentage similarity (higher = more similar)
- **Match Quality**: Qualitative rating
  - Excellent (0-3)
  - Very Good (4-7)
  - Good (8-10)
  - Fair (11-15)
  - Poor (16-20)
- **Dimensions**: Image size
- **Path**: Full file path

### Viewing Matched Images

- Double-click any result to open the image in your default viewer
- Compare with query image to verify match

### Clearing Search

Click **"Clear"** to:
- Remove query image
- Clear search results
- Reset for new search

---

## Settings

Access via **Tools → Settings**

### Matching Settings

**Default Threshold**
- Set the default Hamming distance threshold
- Range: 0-64
- Lower = stricter matching

**Algorithm Weights**
- Adjust importance of each hash algorithm
- pHash: Good for general similarity
- dHash: Fast for duplicates
- wHash: Best for scaled images
- Weights must sum to 1.0

### Processing Settings

**Resize Dimensions**
- Width and height for preprocessing
- Default: 512x512 pixels
- Larger = more detail, slower processing

**Convert to Grayscale**
- Enable/disable grayscale conversion
- Recommended: Enabled for consistency

**Max Batch Size**
- Maximum images to process in one batch
- Default: 1000

**Worker Threads**
- Number of parallel processing threads
- Default: 4
- Increase for faster batch processing

### GUI Settings

**Window Size**
- Set default window dimensions
- Minimum: 800x600

**Thumbnail Size**
- Size of image thumbnails
- Default: 150 pixels

### Saving Settings

1. Adjust settings as needed
2. Click **"Save"** to apply changes
3. Click **"Reset to Defaults"** to restore defaults
4. Click **"Cancel"** to discard changes

---

## Reports and Export

### Exporting Search Results

After performing a search:

1. Click **"Export Results"** button
2. Choose format:
   - **PDF**: Detailed report with thumbnails
   - **CSV**: Spreadsheet format for analysis

**PDF Report Includes:**
- Report metadata (date, query image, threshold)
- All matching images with details
- Thumbnails for visual verification
- Similarity scores and match quality

**CSV Export Includes:**
- All result data in tabular format
- Easy to import into Excel or other tools

### Exporting Database

Via **File → Export Database**:
- Exports all fingerprints to CSV
- Includes all metadata and hashes
- Useful for backup or external analysis

### Audit Log Export

Via **Tools → Audit Log**:
- View all operations performed
- Export to CSV for forensic documentation
- Maintains chain of custody

---

## Best Practices

### For Investigators

1. **Document Everything**
   - Use audit logs to maintain chain of custody
   - Export reports for case files
   - Backup database regularly

2. **Threshold Selection**
   - Start with default threshold (10)
   - Adjust based on case requirements
   - Lower threshold for exact matches
   - Higher threshold for modified images

3. **Batch Processing**
   - Process evidence in batches
   - Organize images by case or source
   - Use descriptive filenames

4. **Verification**
   - Always visually verify matches
   - Don't rely solely on similarity scores
   - Document false positives

### For Database Management

1. **Regular Maintenance**
   - Backup database weekly
   - Remove outdated entries
   - Monitor database size

2. **Organization**
   - Use consistent naming conventions
   - Add notes to important entries
   - Tag images by case or category

3. **Performance**
   - Keep database size manageable (<10,000 images)
   - Use appropriate batch sizes
   - Adjust worker threads based on CPU

---

## Troubleshooting

### Common Issues

#### Application Won't Start

**Problem**: Error on launch

**Solutions**:
- Check Python version (3.8+ required)
- Reinstall dependencies: `pip install -r requirements.txt`
- Check logs in `logs/app.log`

#### Images Not Loading

**Problem**: "Failed to load image" error

**Solutions**:
- Verify file format is supported
- Check file is not corrupted
- Ensure file permissions are correct
- Try converting to JPG format

#### Slow Search Performance

**Problem**: Search takes too long

**Solutions**:
- Reduce database size
- Increase threshold slightly
- Adjust worker threads in settings
- Consider database optimization

#### No Matches Found

**Problem**: Expected matches not appearing

**Solutions**:
- Increase similarity threshold
- Check query image quality
- Verify images are in database
- Try different hash algorithms

#### Database Errors

**Problem**: "Database connection failed"

**Solutions**:
- Check database path in config.ini
- Ensure data directory exists
- Verify file permissions
- Try database backup and restore

### Error Messages

**"Unsupported file format"**
- Convert image to JPG, PNG, or BMP
- Check file extension matches actual format

**"Memory error"**
- Reduce batch size in settings
- Close other applications
- Process fewer images at once

**"Permission denied"**
- Run with appropriate permissions
- Check file/folder access rights
- Move files to accessible location

### Getting Help

1. Check log files in `logs/` directory
2. Review error messages carefully
3. Consult README.md for setup issues
4. Contact support with:
   - Error message
   - Steps to reproduce
   - Log file excerpt
   - System information

---

## Keyboard Shortcuts

- **Ctrl+O**: Add Image
- **Ctrl+B**: Batch Upload
- **Ctrl+F**: Focus search box
- **Ctrl+R**: Refresh database
- **F5**: Refresh current view
- **Ctrl+Q**: Exit application

---

## Appendix: Technical Details

### Supported Image Formats

- JPEG/JPG
- PNG
- BMP
- GIF
- TIFF
- WebP

### Hash Algorithms

**pHash (Perceptual Hash)**
- Based on DCT (Discrete Cosine Transform)
- Robust against compression, scaling, color adjustments
- 64-bit hash (8x8 DCT)

**dHash (Difference Hash)**
- Based on gradient between adjacent pixels
- Fast computation
- Good for exact duplicates

**wHash (Wavelet Hash)**
- Based on Haar wavelet transform
- Excellent for scaled/resized images
- More computationally intensive

### Database Schema

**Fingerprints Table**
- id (Primary Key)
- filename, filepath
- file_size, width, height, format
- phash, dhash, whash, ahash
- exif_data (JSON)
- created_at, updated_at
- added_by, notes, tags

**Audit Log Table**
- id (Primary Key)
- timestamp, user, action
- target_type, target_id
- details, success, error_message

---

**Version**: 1.0.0  
**Last Updated**: November 2025  
**For Support**: Refer to README.md
