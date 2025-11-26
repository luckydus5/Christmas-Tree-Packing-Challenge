# Build and Run Scripts

## PowerShell Scripts (Windows)

### build.ps1 - Setup and install
```powershell
# Create virtual environment if not exists
if (-not (Test-Path "venv")) {
    python -m venv venv
}

# Activate venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

Write-Host "Setup complete! Environment is activated." -ForegroundColor Green
```

### run_baseline.ps1 - Generate baseline
```powershell
# Activate environment
.\venv\Scripts\Activate.ps1

# Create output directory
New-Item -ItemType Directory -Force -Path "submissions" | Out-Null

# Run baseline
python main.py baseline --output submissions/baseline.csv --strategy spiral

Write-Host "`nBaseline generated: submissions/baseline.csv" -ForegroundColor Green
```

### run_optimize.ps1 - Run optimization
```powershell
# Activate environment
.\venv\Scripts\Activate.ps1

# Create output directory
New-Item -ItemType Directory -Force -Path "submissions" | Out-Null

# Run optimization
python main.py optimize --method sa --output submissions/optimized.csv

Write-Host "`nOptimized submission: submissions/optimized.csv" -ForegroundColor Green
```

### run_tests.ps1 - Run tests
```powershell
# Activate environment
.\venv\Scripts\Activate.ps1

# Run pytest
pytest tests/ -v --tb=short

if ($LASTEXITCODE -eq 0) {
    Write-Host "`nAll tests passed!" -ForegroundColor Green
} else {
    Write-Host "`nSome tests failed!" -ForegroundColor Red
}
```

## Usage

Save each script above as a .ps1 file in the project root, then:

```powershell
# First time setup
.\build.ps1

# Generate baseline
.\run_baseline.ps1

# Optimize submission
.\run_optimize.ps1

# Run tests
.\run_tests.ps1
```

## Alternative: Use run.py

```powershell
# Setup
python run.py setup

# Generate baseline
python run.py baseline

# Optimize
python run.py optimize

# Analyze
python run.py analyze

# Tests
python run.py test
```
