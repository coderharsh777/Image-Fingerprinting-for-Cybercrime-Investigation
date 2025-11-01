# Image Fingerprinting System - Architecture Documentation

## System Overview

The Image Fingerprinting System is designed as a modular, desktop application for digital forensics. It follows a layered architecture with clear separation of concerns.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     GUI Layer (Tkinter)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Main Window  │  │ Database Tab │  │  Search Tab  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Application Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Hasher     │  │   Matcher    │  │ Preprocessor │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│  ┌──────────────┐  ┌──────────────┐                         │
│  │Tamper Detect │  │   Exporter   │                         │
│  └──────────────┘  └──────────────┘                         │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                     Data Layer                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Database   │  │    Models    │  │    Config    │      │
│  │  (SQLite)    │  │ (SQLAlchemy) │  │              │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                  External Libraries                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  imagehash   │  │    Pillow    │  │   OpenCV     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

## Module Breakdown

### 1. Core Module (`core/`)

#### `hasher.py` - Image Hasher
**Purpose**: Generate perceptual hashes for images

**Key Components**:
- `ImageHasher` class
  - `compute_phash()`: Perceptual hash
  - `compute_dhash()`: Difference hash
  - `compute_whash()`: Wavelet hash
  - `compute_average_hash()`: Average hash
  - `batch_process()`: Parallel processing
  - `scan_folder()`: Recursive folder scanning

**Dependencies**:
- `imagehash`: Hash computation
- `PIL`: Image loading
- `concurrent.futures`: Parallel processing

**Flow**:
```
Image File → Preprocessor → Hash Algorithms → Hash Strings
```

#### `matcher.py` - Image Matcher
**Purpose**: Find similar images using Hamming distance

**Key Components**:
- `ImageMatcher` class
  - `hamming_distance()`: Calculate bit differences
  - `calculate_similarity_score()`: Weighted scoring
  - `find_matches()`: Search database
  - `find_duplicates()`: Detect duplicate groups

**Algorithm**:
```python
similarity_score = Σ(hamming_distance(hash_i) × weight_i)
match = similarity_score ≤ threshold
```

#### `preprocessor.py` - Image Preprocessor
**Purpose**: Normalize images for consistent hashing

**Operations**:
1. Load image (handle various formats)
2. Convert to RGB if necessary
3. Resize to target dimensions
4. Convert to grayscale (optional)
5. Extract EXIF metadata

**Flow**:
```
Raw Image → Format Check → Resize → Grayscale → Normalized Image
```

#### `tamper_detector.py` - Tamper Detector
**Purpose**: Detect image manipulation

**Techniques**:
1. **Error Level Analysis (ELA)**
   - Re-compress image at known quality
   - Compare with original
   - Highlight differences

2. **Metadata Analysis**
   - Check EXIF for editing software
   - Verify timestamps
   - Detect inconsistencies

3. **Clone Detection**
   - Use ORB feature detector
   - Match features to themselves
   - Find duplicated regions

4. **Noise Analysis**
   - Divide image into blocks
   - Calculate noise variance
   - Detect inconsistencies

### 2. Database Module (`db/`)

#### `models.py` - Data Models
**Purpose**: Define database schema

**Models**:

**Fingerprint**:
```python
- id: Primary key
- filename, filepath: File information
- file_size, width, height, format: Image properties
- phash, dhash, whash, ahash: Perceptual hashes
- exif_data: JSON metadata
- created_at, updated_at: Timestamps
- added_by, notes, tags: User data
```

**AuditLog**:
```python
- id: Primary key
- timestamp: When action occurred
- user: Who performed action
- action: What was done (ADD, DELETE, SEARCH, etc.)
- target_type, target_id: What was affected
- details: Additional information
- success: Whether action succeeded
```

#### `database.py` - Database Operations
**Purpose**: Handle all database interactions

**Key Methods**:
- `add_fingerprint()`: Insert new fingerprint
- `get_fingerprint()`: Retrieve by ID
- `get_all_fingerprints()`: List all entries
- `search_by_filename()`: Search by name
- `delete_fingerprint()`: Remove entry
- `update_fingerprint()`: Modify entry
- `get_statistics()`: Database metrics
- `log_action()`: Audit trail
- `backup()`: Create backup
- `vacuum()`: Optimize database

**Technology**: SQLAlchemy ORM with SQLite backend

### 3. GUI Module (`gui/`)

#### `main_window.py` - Main Application Window
**Purpose**: Primary user interface

**Components**:
- Menu bar (File, Tools, Help)
- Tabbed interface (Database, Search)
- Status bar with statistics

**Responsibilities**:
- Initialize application
- Coordinate between tabs
- Handle menu actions
- Display status updates

#### `database_tab.py` - Database Management Tab
**Purpose**: View and manage fingerprint database

**Features**:
- Treeview of all fingerprints
- Add single image
- Batch upload from folder
- Remove selected entries
- Search by filename
- View details and thumbnail

**UI Components**:
- Toolbar with action buttons
- Sortable treeview
- Details panel with thumbnail
- Search box

#### `search_tab.py` - Image Search Tab
**Purpose**: Search for similar images

**Features**:
- Upload query image
- Adjust similarity threshold
- Perform search
- View ranked results
- Export results to report

**UI Components**:
- Query image panel
- Threshold slider
- Results treeview
- Export buttons

**Search Flow**:
```
Query Image → Compute Hashes → Search Database → Rank Results → Display
```

#### `settings_dialog.py` - Settings Configuration
**Purpose**: Configure application settings

**Categories**:
1. **Matching**: Threshold, algorithm weights
2. **Processing**: Resize, grayscale, batch size, threads
3. **GUI**: Window size, thumbnail size

**Validation**:
- Algorithm weights must sum to 1.0
- Reasonable ranges for all values
- Save to config.ini

### 4. Utils Module (`utils/`)

#### `logger.py` - Logging Configuration
**Purpose**: Setup application logging

**Features**:
- Rotating file handler
- Console output (optional)
- Configurable log levels
- Formatted output

**Log Levels**:
- DEBUG: Detailed diagnostic information
- INFO: General informational messages
- WARNING: Warning messages
- ERROR: Error messages
- CRITICAL: Critical errors

#### `config.py` - Configuration Management
**Purpose**: Load and manage settings

**Features**:
- Read from config.ini
- Type-safe getters (int, float, bool, string)
- Default values
- Save modifications
- Parse complex settings (algorithm weights)

#### `export.py` - Report Exporter
**Purpose**: Generate reports in various formats

**Formats**:

**PDF**:
- Professional layout
- Metadata table
- Result details
- Image thumbnails
- Page breaks

**CSV**:
- Tabular format
- All result data
- Easy to import

**Libraries**:
- `reportlab`: PDF generation
- `csv`: CSV export
- `PIL`: Thumbnail creation

## Data Flow

### Adding Image to Database

```
1. User selects image file
2. ImagePreprocessor loads and normalizes image
3. ImageHasher computes all hash types
4. Metadata extracted (EXIF, file info)
5. Database.add_fingerprint() stores data
6. AuditLog records action
7. GUI refreshes display
```

### Searching for Similar Images

```
1. User uploads query image
2. ImageHasher computes query hashes
3. Database.get_all_fingerprints() retrieves all entries
4. ImageMatcher.find_matches() compares hashes
   a. Calculate Hamming distance for each algorithm
   b. Apply algorithm weights
   c. Compare to threshold
   d. Rank by similarity score
5. Results displayed in GUI
6. User can export results
```

### Batch Processing

```
1. User selects folder
2. ImageHasher.scan_folder() finds all images
3. ThreadPoolExecutor processes in parallel
   a. Each worker processes subset of images
   b. Progress tracked
4. Results collected
5. Database.add_fingerprint() for each success
6. Summary displayed
```

## Performance Considerations

### Optimization Strategies

1. **Parallel Processing**
   - ThreadPoolExecutor for batch operations
   - Configurable worker threads
   - Progress tracking

2. **Database Indexing**
   - Indexes on hash columns
   - Efficient queries
   - Prepared statements

3. **Caching**
   - Preprocessed images cached during session
   - Configuration cached
   - Thumbnail caching

4. **Memory Management**
   - Batch size limits
   - Streaming for large datasets
   - Garbage collection

### Scalability

**Current Limits**:
- Recommended: <10,000 images
- Maximum: ~100,000 images (with performance degradation)

**For Larger Datasets**:
- Consider PostgreSQL instead of SQLite
- Implement BK-tree for faster search
- Add distributed processing
- Use approximate nearest neighbor algorithms

## Security Considerations

### Data Protection

1. **Local Storage**
   - All data stored locally
   - No cloud uploads
   - User controls access

2. **Audit Trail**
   - All operations logged
   - Timestamps and user attribution
   - Forensic chain of custody

3. **Input Validation**
   - File type checking
   - Size limits
   - Error handling

### Privacy

1. **PII Handling**
   - EXIF data may contain location
   - User responsible for data handling
   - Export controls

2. **Access Control**
   - File system permissions
   - Database encryption (optional)
   - Secure deletion

## Error Handling

### Strategy

1. **Graceful Degradation**
   - Continue on individual failures
   - Log errors
   - Inform user

2. **User Feedback**
   - Clear error messages
   - Suggested solutions
   - Log file references

3. **Recovery**
   - Transaction rollback
   - Database backup
   - State restoration

## Testing Strategy

### Unit Tests

- Core algorithms (hashing, matching)
- Database operations
- Preprocessing functions

### Integration Tests

- End-to-end workflows
- GUI interactions
- Database integrity

### Performance Tests

- Batch processing speed
- Search performance
- Memory usage

## Future Enhancements

### Planned Features

1. **Advanced Search**
   - BK-tree implementation
   - Approximate nearest neighbor
   - GPU acceleration

2. **Additional Algorithms**
   - ColorHash for color-based matching
   - Deep learning embeddings
   - Video frame fingerprinting

3. **Collaboration**
   - Multi-user support
   - Shared databases
   - Role-based access control

4. **Integration**
   - REST API
   - Command-line interface
   - Plugin system

## Dependencies

### Core Dependencies

- **Python 3.8+**: Programming language
- **Pillow**: Image processing
- **imagehash**: Perceptual hashing
- **OpenCV**: Computer vision
- **SQLAlchemy**: ORM
- **tkinter**: GUI (built-in)

### Optional Dependencies

- **reportlab**: PDF generation
- **pandas**: Data analysis
- **numpy**: Numerical operations
- **scipy**: Scientific computing

## Deployment

### Requirements

- Python 3.8 or higher
- 4GB RAM minimum
- 1GB disk space
- Windows/Linux OS

### Installation

```bash
pip install -r requirements.txt
python main.py
```

### Configuration

- Edit `config.ini` for settings
- Adjust paths as needed
- Configure logging

---

**Version**: 1.0.0  
**Last Updated**: November 2025  
**Architecture**: Modular, Layered, Desktop Application
