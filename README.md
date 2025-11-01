# Image Fingerprinting for Cybercrime Investigation

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-lightgrey.svg)](https://github.com)

## Overview

**Image Fingerprinting for Cybercrime Investigation** is a comprehensive digital forensics tool designed to generate, store, and match perceptual hashes (fingerprints) of images. This system helps cybercrime investigators trace illegal image distribution, verify image integrity, and detect tampered or altered versions of images.

### Key Features

- 🔍 **Perceptual Hashing**: Generate robust digital fingerprints using pHash, dHash, and wHash algorithms
- 🎯 **Intelligent Matching**: Find duplicates and slightly altered images using Hamming distance
- 📦 **Batch Processing**: Scan entire folders and fingerprint thousands of images
- 🖥️ **GUI Interface**: User-friendly Tkinter-based interface for investigators
- 💾 **Database Management**: SQLite-based storage with metadata tracking
- 📊 **Export Reports**: Generate PDF and CSV reports of matches
- 🔐 **Tamper Detection**: Identify edited images (crop, rotate, brightness adjustments)
- 📝 **Audit Trail**: Complete logging for forensic chain-of-custody
- 👥 **User Roles**: Support for investigator and admin roles

## Project Structure

```
image-fingerprinting/
├── core/                    # Core fingerprinting engine
│   ├── __init__.py
│   ├── hasher.py           # Perceptual hashing algorithms
│   ├── matcher.py          # Similarity matching engine
│   ├── preprocessor.py     # Image preprocessing
│   └── tamper_detector.py  # Tamper detection module
├── db/                      # Database layer
│   ├── __init__.py
│   ├── models.py           # SQLAlchemy models
│   └── database.py         # Database operations
├── gui/                     # GUI components
│   ├── __init__.py
│   ├── main_window.py      # Main application window
│   ├── database_tab.py     # Database management tab
│   ├── search_tab.py       # Image search tab
│   └── settings_dialog.py  # Settings configuration
├── utils/                   # Utilities
│   ├── __init__.py
│   ├── logger.py           # Logging configuration
│   ├── export.py           # Report generation
│   └── config.py           # Configuration management
├── resources/               # Resources
│   ├── icons/              # Application icons
│   └── sample_images/      # Sample dataset
├── tests/                   # Unit tests
│   ├── test_hasher.py
│   ├── test_matcher.py
│   └── test_database.py
├── docs/                    # Documentation
│   ├── USER_MANUAL.md      # User manual
│   ├── ARCHITECTURE.md     # Architecture documentation
│   └── screenshots/        # Application screenshots
├── data/                    # Data directory
│   └── fingerprints.db     # SQLite database (created on first run)
├── logs/                    # Log files
├── reports/                 # Exported reports
├── main.py                  # Application entry point
├── requirements.txt         # Python dependencies
├── config.ini              # Configuration file
└── README.md               # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Windows or Linux operating system

### Step 1: Clone or Download

```bash
git clone https://github.com/your-org/image-fingerprinting.git
cd image-fingerprinting
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
python main.py
```

## Quick Start

### 1. First Launch

When you first run the application:
- The database will be automatically created
- Default configuration will be loaded
- Sample images can be imported for testing

### 2. Add Images to Database

**Single Image:**
1. Go to "Fingerprint Database" tab
2. Click "Add Image" button
3. Select an image file (JPG, PNG, BMP, etc.)
4. Image is processed and fingerprint stored

**Batch Upload:**
1. Click "Batch Upload" button
2. Select a folder containing images
3. All images are processed automatically
4. Progress bar shows completion status

### 3. Search for Similar Images

1. Go to "Search Image" tab
2. Click "Upload Query Image"
3. Select the image you want to search for
4. Adjust similarity threshold (default: 10)
5. Click "Search" button
6. View results with similarity scores

### 4. Export Results

1. After performing a search
2. Click "Export Report" button
3. Choose format (PDF or CSV)
4. Select save location
5. Report is generated with all match details

## Usage Guide

### Perceptual Hashing

The system uses three complementary hashing algorithms:

- **pHash (Perceptual Hash)**: Robust against minor modifications like compression, scaling
- **dHash (Difference Hash)**: Fast and efficient for detecting duplicates
- **wHash (Wavelet Hash)**: Excellent for detecting scaled/resized images

### Similarity Threshold

The Hamming distance threshold determines match sensitivity:

- **0-5**: Very strict (only near-identical images)
- **6-10**: Moderate (recommended for most cases)
- **11-15**: Lenient (catches more variations)
- **16+**: Very lenient (may include false positives)

### Interpreting Results

Results show:
- **Similarity Score**: Lower is more similar (0 = identical)
- **Match Status**: ✓ Match or ✗ No Match
- **Thumbnail**: Visual preview of matched image
- **Metadata**: Filename, path, date added, file size

## Configuration

Edit `config.ini` to customize settings:

```ini
[Database]
path = data/fingerprints.db
backup_enabled = true

[Matching]
default_threshold = 10
algorithm_weights = phash:0.5,dhash:0.3,whash:0.2

[Processing]
resize_width = 512
resize_height = 512
max_batch_size = 1000

[GUI]
theme = default
window_width = 1200
window_height = 800

[Logging]
level = INFO
file = logs/app.log
max_size_mb = 10

[Export]
default_format = pdf
output_dir = reports/
include_thumbnails = true
```

## Features in Detail

### 1. Perceptual Hashing Engine

- **Preprocessing**: Automatic resize and grayscale conversion
- **Multi-Algorithm**: Combines pHash, dHash, and wHash
- **Metadata Extraction**: EXIF data, file properties
- **Error Handling**: Graceful handling of corrupted images

### 2. Similarity Matching

- **Hamming Distance**: Bit-level comparison
- **Threshold-Based**: Configurable sensitivity
- **Multi-Algorithm Fusion**: Weighted combination of hash types
- **Ranked Results**: Sorted by similarity score

### 3. Tamper Detection

- **Error Level Analysis (ELA)**: Detects JPEG compression artifacts
- **Metadata Analysis**: Checks for editing software signatures
- **Dimension Changes**: Identifies cropping/resizing
- **Color Histogram**: Detects brightness/contrast adjustments

### 4. Database Management

- **SQLite Backend**: Lightweight and portable
- **Full-Text Search**: Search by filename or metadata
- **Bulk Operations**: Add/remove multiple entries
- **Database Backup**: Automatic backup functionality
- **Statistics**: View database size, entry count, storage usage

### 5. User Interface

#### Main Window
- Clean, intuitive layout
- Menu bar: File, Edit, Tools, Help
- Status bar: Operation progress and statistics
- Toolbar: Quick access buttons

#### Database Tab
- View all fingerprinted images
- Grid or list view options
- Sort by date, name, or size
- Filter and search capabilities
- Add/remove entries

#### Search Tab
- Drag-and-drop query image
- Real-time similarity slider
- Results grid with thumbnails
- Detailed match information
- Export functionality

#### Settings Dialog
- Database configuration
- Matching parameters
- Processing options
- UI preferences
- Logging settings

## Performance

### Benchmarks (on standard laptop)

- **Hashing Speed**: ~100 images/second
- **Search Speed**: <2 seconds for 1000 images
- **Database Size**: ~1KB per image fingerprint
- **Memory Usage**: <200MB for typical operations

### Optimization Tips

1. Use batch processing for large collections
2. Adjust image resize dimensions for faster processing
3. Enable database indexing for faster searches
4. Regular database maintenance (vacuum, reindex)

## Security & Privacy

### Data Protection

- Local storage only (no cloud uploads)
- Encrypted database option available
- Secure deletion of sensitive data
- Audit logs for all operations

### Chain of Custody

- Complete audit trail
- Timestamp all operations
- User attribution
- Export audit logs for legal proceedings

## Troubleshooting

### Common Issues

**Issue**: Application won't start
- **Solution**: Check Python version (3.8+), reinstall dependencies

**Issue**: Images not loading
- **Solution**: Verify file format (JPG, PNG, BMP supported), check file permissions

**Issue**: Slow search performance
- **Solution**: Reduce database size, optimize threshold, rebuild database index

**Issue**: No matches found
- **Solution**: Increase threshold, verify image quality, check hash algorithms

### Error Messages

- `Database connection failed`: Check database path in config.ini
- `Unsupported file format`: Convert image to JPG/PNG
- `Memory error`: Reduce batch size in settings
- `Permission denied`: Run with appropriate file permissions

## Development

### Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test file
python -m pytest tests/test_hasher.py

# Run with coverage
python -m pytest --cov=core --cov=db tests/
```

### Code Style

```bash
# Format code
black .

# Lint code
flake8 .

# Type checking
mypy core/ db/ utils/
```

### Adding New Features

1. Create feature branch
2. Implement changes with tests
3. Update documentation
4. Submit pull request

## API Reference

### Core Module

```python
from core.hasher import ImageHasher

# Initialize hasher
hasher = ImageHasher()

# Compute hashes for single image
hashes = hasher.compute_hashes('path/to/image.jpg')
# Returns: {'phash': '...', 'dhash': '...', 'whash': '...'}

# Batch process folder
results = hasher.batch_process('path/to/folder/')
```

### Database Module

```python
from db.database import Database

# Initialize database
db = Database('data/fingerprints.db')

# Add fingerprint
db.add_fingerprint(
    filename='image.jpg',
    filepath='/path/to/image.jpg',
    phash='...',
    dhash='...',
    whash='...',
    metadata={'size': 1024, 'format': 'JPEG'}
)

# Search by hash
matches = db.search_similar(query_hash, threshold=10)
```

### Matcher Module

```python
from core.matcher import ImageMatcher

# Initialize matcher
matcher = ImageMatcher(threshold=10)

# Find matches
matches = matcher.find_matches(query_hash, database_hashes)
# Returns: [(id, similarity_score, metadata), ...]
```

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Write tests for new features
4. Ensure all tests pass
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- **imagehash** library for perceptual hashing algorithms
- **Pillow** for image processing
- **SQLAlchemy** for database management
- Digital forensics community for best practices

## Support

For issues, questions, or contributions:

- **GitHub Issues**: [Report bugs or request features](https://github.com/your-org/image-fingerprinting/issues)
- **Email**: support@forensics-tools.com
- **Documentation**: [Full documentation](https://docs.forensics-tools.com)

## Roadmap

### Version 1.1 (Planned)
- [ ] PostgreSQL support for large deployments
- [ ] Advanced tamper detection algorithms
- [ ] Machine learning-based similarity scoring
- [ ] REST API for integration

### Version 1.2 (Planned)
- [ ] Video frame fingerprinting
- [ ] Distributed processing support
- [ ] Cloud storage integration
- [ ] Mobile app companion

---

**Version**: 1.0.0  
**Last Updated**: November 2025  
**Status**: Production Ready
