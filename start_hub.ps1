# LangChain Practice Hub - PowerShell Launcher
Write-Host "🚀 LangChain Practice Hub Launcher" -ForegroundColor Cyan
Write-Host "=================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "🐍 Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
    } else {
        throw "Python not found"
    }
} catch {
    Write-Host "❌ Python not found! Please install Python 3.8+ first." -ForegroundColor Red
    Write-Host "📥 Download from: https://python.org/downloads" -ForegroundColor Blue
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if .env file exists
Write-Host ""
Write-Host "🔑 Checking environment setup..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "✅ .env file found" -ForegroundColor Green
} else {
    Write-Host "⚠️  .env file not found!" -ForegroundColor Red
    Write-Host "📝 Create .env file with your Google API key:" -ForegroundColor Blue
    Write-Host "   GOOGLE_API_KEY=your_api_key_here" -ForegroundColor Gray
    Write-Host ""
}

# Show options
Write-Host ""
Write-Host "🎯 Choose an option:" -ForegroundColor Yellow
Write-Host "1. 🌐 Start Web Hub (Recommended)" -ForegroundColor White
Write-Host "2. 📋 Interactive Menu Launcher" -ForegroundColor White  
Write-Host "3. 📦 Run Setup Check" -ForegroundColor White
Write-Host "4. ❌ Exit" -ForegroundColor White
Write-Host ""

$choice = Read-Host "Enter your choice (1-4)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "🌐 Starting Web Hub..." -ForegroundColor Green
        python serve_hub.py
    }
    "2" {
        Write-Host ""
        Write-Host "📋 Starting Interactive Menu..." -ForegroundColor Green
        python run_hub.py
    }
    "3" {
        Write-Host ""
        Write-Host "📦 Running Setup Check..." -ForegroundColor Green
        python setup.py
    }
    "4" {
        Write-Host ""
        Write-Host "👋 Goodbye!" -ForegroundColor Blue
        exit 0
    }
    default {
        Write-Host ""
        Write-Host "❌ Invalid choice. Starting Web Hub by default..." -ForegroundColor Red
        python serve_hub.py
    }
}

Write-Host ""
Read-Host "Press Enter to exit"
