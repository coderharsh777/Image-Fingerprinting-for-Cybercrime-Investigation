# Installation Guide

Complete installation instructions for the Image Fingerprinting System.

## System Requirements

### Minimum Requirements
- **OS**: Windows 10/11 or Linux (Ubuntu 20.04+)
- **Python**: 3.8 or higher
- **RAM**: 4GB
- **Disk Space**: 1GB free space
- **Display**: 1024x768 minimum resolution

### Recommended Requirements
- **OS**: Windows 11 or Linux (Ubuntu 22.04+)
- **Python**: 3.10 or higher
- **RAM**: 8GB or more
- **Disk Space**: 5GB free space
- **Display**: 1920x1080 or higher

## Installation Steps

### 1. Install Python

#### Windows
1. Download Python from [python.org](https://www.python.org/downloads/)
2. Run installer
3. **Important**: Check "Add Python to PATH"
4. Click "Install Now"
5. Verify installation:
   ```bash
   python --version
   ```

#### Linux
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
python3 --version
```

### 2. Download the Project

#### Option A: Git Clone
```bash
git clone https://github.com/your-org/image-fingerprinting.git
cd image-fingerprinting
```

#### Option B: Download ZIP
1. Download ZIP from repository
2. Extract to desired location
3. Open terminal in extracted folder

### 3. Create Virtual Environment (Recommended)

#### Windows
```bash
python -m venv venv
venv\Scripts\activate
```

#### Linux
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- Pillow (10.0.0+) - Image processing
- imagehash (4.3.1+) - Perceptual hashing
- opencv-python (4.8.0+) - Computer vision
- SQLAlchemy (2.0.0+) - Database ORM
- reportlab (4.0.0+) - PDF generation
- pandas (2.0.0+) - Data analysis
- numpy (1.24.0+) - Numerical operations
- And more...

### 5. Verify Installation

```bash
python -c "import PIL, imagehash, cv2, sqlalchemy; print('All dependencies installed successfully!')"
```

If no errors appear, installation is successful!

### 6. Initialize Application

```bash
python main.py --init-db
```

This creates:
- `data/` directory
- `logs/` directory
- `reports/` directory
- `resources/` directory
- Database file

### 7. Generate Sample Images (Optional)

```bash
python scripts/generate_sample_images.py
```

Creates 20+ sample images for testing.

### 8. Run the Application

```bash
python main.py
```

The GUI should open!

## Platform-Specific Instructions

### Windows

#### Install Visual C++ Redistributable
Some dependencies require Visual C++:
1. Download from [Microsoft](https://aka.ms/vs/17/release/vc_redist.x64.exe)
2. Run installer
3. Restart computer if prompted

#### Troubleshooting Windows
- If `pip` not found: Use `python -m pip` instead
- If `tkinter` not working: Reinstall Python with "tcl/tk" option checked
- If permission errors: Run terminal as Administrator

### Linux (Ubuntu/Debian)

#### Install System Dependencies
```bash
sudo apt update
sudo apt install python3-tk python3-dev
sudo apt install libopencv-dev python3-opencv
sudo apt install build-essential
```

#### Troubleshooting Linux
- If `tkinter` not working: `sudo apt install python3-tk`
- If OpenCV errors: `sudo apt install libopencv-dev`
- If permission errors: Check file permissions with `ls -la`

### macOS

#### Install Homebrew (if not installed)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

#### Install Python and Dependencies
```bash
brew install python@3.10
brew install opencv
pip3 install -r requirements.txt
```

## Troubleshooting

### Common Issues

#### 1. "No module named 'tkinter'"

**Windows**:
- Reinstall Python with "tcl/tk and IDLE" option checked

**Linux**:
```bash
sudo apt install python3-tk
```

**macOS**:
```bash
brew install python-tk
```

#### 2. "pip: command not found"

Use `python -m pip` instead of `pip`:
```bash
python -m pip install -r requirements.txt
```

#### 3. "Permission denied" errors

**Windows**: Run terminal as Administrator

**Linux/macOS**:
```bash
sudo chown -R $USER:$USER .
chmod -R 755 .
```

#### 4. OpenCV import errors

**Windows**:
```bash
pip uninstall opencv-python
pip install opencv-python-headless
```

**Linux**:
```bash
sudo apt install libopencv-dev python3-opencv
pip install opencv-python
```

#### 5. "SQLAlchemy version conflict"

```bash
pip uninstall sqlalchemy
pip install sqlalchemy>=2.0.0
```

#### 6. Slow installation

Use a mirror:
```bash
pip install -r requirements.txt -i https://pypi.org/simple
```

### Dependency Conflicts

If you encounter version conflicts:

1. **Clean install**:
   ```bash
   pip uninstall -r requirements.txt -y
   pip install -r requirements.txt
   ```

2. **Use specific versions**:
   ```bash
   pip install pillow==10.0.0 imagehash==4.3.1
   ```

3. **Check compatibility**:
   ```bash
   pip check
   ```

## Offline Installation

### 1. Download packages on internet-connected machine
```bash
pip download -r requirements.txt -d packages/
```

### 2. Transfer `packages/` folder to offline machine

### 3. Install from local packages
```bash
pip install --no-index --find-links=packages/ -r requirements.txt
```

## Development Installation

For development with additional tools:

```bash
pip install -r requirements.txt
pip install pytest pytest-cov black flake8 mypy
```

## Docker Installation (Advanced)

### Create Dockerfile
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "main.py"]
```

### Build and run
```bash
docker build -t image-fingerprinting .
docker run -it -v $(pwd)/data:/app/data image-fingerprinting
```

## Uninstallation

### Remove virtual environment
```bash
# Windows
rmdir /s venv

# Linux/macOS
rm -rf venv
```

### Remove application data
```bash
# Windows
rmdir /s data logs reports

# Linux/macOS
rm -rf data logs reports
```

### Uninstall packages
```bash
pip uninstall -r requirements.txt -y
```

## Upgrade Instructions

### Upgrade to new version

1. **Backup database**:
   ```bash
   cp data/fingerprints.db data/fingerprints.db.backup
   ```

2. **Pull new code**:
   ```bash
   git pull origin main
   ```

3. **Update dependencies**:
   ```bash
   pip install -r requirements.txt --upgrade
   ```

4. **Run migrations** (if any):
   ```bash
   python main.py --init-db
   ```

## Verification Checklist

After installation, verify:

- [ ] Python 3.8+ installed
- [ ] All dependencies installed
- [ ] Virtual environment activated
- [ ] Database initialized
- [ ] Application starts without errors
- [ ] Can add images to database
- [ ] Can search for images
- [ ] Can export reports
- [ ] Logs are being created

## Getting Help

If you encounter issues:

1. **Check logs**: `logs/app.log`
2. **Run diagnostics**:
   ```bash
   python -c "import sys; print(sys.version)"
   pip list
   ```
3. **Search issues**: GitHub issues page
4. **Ask for help**: Include:
   - OS and version
   - Python version
   - Error message
   - Log file excerpt

## Next Steps

After successful installation:

1. Read [QUICKSTART.md](QUICKSTART.md)
2. Generate sample images
3. Try adding and searching images
4. Read [User Manual](docs/USER_MANUAL.md)
5. Explore advanced features

---

**Installation complete!** Ready to start fingerprinting images. 🎉
