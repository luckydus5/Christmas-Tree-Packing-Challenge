# Quick Setup and Run Script for Windows PowerShell
# Christmas Tree Packing Challenge

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Christmas Tree Packing Challenge" -ForegroundColor Green
Write-Host " Quick Setup & Run" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-not (Test-Path "venv")) {
    Write-Host "[1/4] Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Error creating virtual environment!" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "[1/4] Virtual environment already exists" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "[2/4] Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Install dependencies
Write-Host "[3/4] Installing dependencies..." -ForegroundColor Yellow
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "Error installing dependencies!" -ForegroundColor Red
    exit 1
}

Write-Host "[4/4] Setup complete!" -ForegroundColor Green
Write-Host ""

# Create necessary directories
New-Item -ItemType Directory -Force -Path "submissions" | Out-Null
New-Item -ItemType Directory -Force -Path "experiments" | Out-Null

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " What would you like to do?" -ForegroundColor White
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Generate baseline submission (2-5 min)" -ForegroundColor White
Write-Host "2. Analyze sample submission" -ForegroundColor White
Write-Host "3. Run unit tests" -ForegroundColor White
Write-Host "4. Optimize submission with SA (30-60 min)" -ForegroundColor White
Write-Host "5. Show help" -ForegroundColor White
Write-Host "6. Exit" -ForegroundColor White
Write-Host ""

$choice = Read-Host "Enter your choice (1-6)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "Generating baseline submission..." -ForegroundColor Green
        Write-Host ""
        python main.py baseline --output submissions/baseline.csv --strategy spiral
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "✓ Success! Baseline saved to: submissions/baseline.csv" -ForegroundColor Green
            Write-Host ""
            Write-Host "Next steps:" -ForegroundColor Cyan
            Write-Host "  - Upload submissions/baseline.csv to Kaggle" -ForegroundColor White
            Write-Host "  - Or analyze it: python main.py analyze --submission submissions/baseline.csv" -ForegroundColor White
        }
    }
    
    "2" {
        Write-Host ""
        Write-Host "Analyzing sample submission..." -ForegroundColor Green
        Write-Host ""
        python main.py analyze --submission sample_submission.csv --output-dir experiments/sample_analysis
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "✓ Analysis complete! Check experiments/sample_analysis/" -ForegroundColor Green
        }
    }
    
    "3" {
        Write-Host ""
        Write-Host "Running unit tests..." -ForegroundColor Green
        Write-Host ""
        pytest tests/ -v
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "✓ All tests passed!" -ForegroundColor Green
        } else {
            Write-Host ""
            Write-Host "✗ Some tests failed!" -ForegroundColor Red
        }
    }
    
    "4" {
        Write-Host ""
        Write-Host "Starting optimization (this will take 30-60 minutes)..." -ForegroundColor Yellow
        Write-Host "Press Ctrl+C to cancel" -ForegroundColor Gray
        Write-Host ""
        Start-Sleep -Seconds 2
        python main.py optimize --method sa --output submissions/optimized.csv
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "✓ Optimization complete! Saved to: submissions/optimized.csv" -ForegroundColor Green
        }
    }
    
    "5" {
        Write-Host ""
        Write-Host "Available commands:" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Generate baseline:" -ForegroundColor White
        Write-Host "  python main.py baseline --output submissions/baseline.csv" -ForegroundColor Gray
        Write-Host ""
        Write-Host "Optimize submission:" -ForegroundColor White
        Write-Host "  python main.py optimize --method sa --output submissions/optimized.csv" -ForegroundColor Gray
        Write-Host ""
        Write-Host "Analyze submission:" -ForegroundColor White
        Write-Host "  python main.py analyze --submission submissions/baseline.csv" -ForegroundColor Gray
        Write-Host ""
        Write-Host "Run tests:" -ForegroundColor White
        Write-Host "  pytest tests/ -v" -ForegroundColor Gray
        Write-Host ""
        Write-Host "For more details, see:" -ForegroundColor Cyan
        Write-Host "  - README.md" -ForegroundColor White
        Write-Host "  - STRATEGY.md" -ForegroundColor White
        Write-Host "  - PROJECT_SUMMARY.md" -ForegroundColor White
    }
    
    "6" {
        Write-Host ""
        Write-Host "Goodbye! Good luck with the competition! 🎄" -ForegroundColor Green
        exit 0
    }
    
    default {
        Write-Host ""
        Write-Host "Invalid choice. Run the script again." -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
