# LangChain Practice Setup Script for Windows PowerShell
# Run this script to set up all projects at once

Write-Host "🚀 LangChain Practice Projects Setup" -ForegroundColor Green
Write-Host "=====================================================" -ForegroundColor Yellow

# Check Python installation
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ $pythonVersion detected" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python first." -ForegroundColor Red
    exit 1
}

# Check pip installation
try {
    $pipVersion = pip --version 2>&1
    Write-Host "✅ pip detected" -ForegroundColor Green
} catch {
    Write-Host "❌ pip not found. Please install pip first." -ForegroundColor Red
    exit 1
}

# Create .env file if it doesn't exist
if (-not (Test-Path ".env")) {
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "✅ .env file created from template" -ForegroundColor Green
        Write-Host "⚠️ Please edit .env file and add your actual API keys" -ForegroundColor Yellow
    } else {
        Write-Host "⚠️ No .env.example template found" -ForegroundColor Yellow
    }
} else {
    Write-Host "✅ .env file already exists" -ForegroundColor Green
}

# Find all project directories
$projects = Get-ChildItem -Directory | Where-Object { $_.Name -match "^0[1-9]-" } | Sort-Object Name

if ($projects.Count -eq 0) {
    Write-Host "❌ No project directories found" -ForegroundColor Red
    exit 1
}

Write-Host "`n📚 Found $($projects.Count) projects:" -ForegroundColor Cyan
foreach ($project in $projects) {
    Write-Host "  - $($project.Name)" -ForegroundColor White
}

# Setup each project
$successfulSetups = 0
$failedSetups = 0

foreach ($project in $projects) {
    $projectPath = $project.FullName
    $requirementsFile = Join-Path $projectPath "requirements.txt"
    
    Write-Host "`n📁 Setting up $($project.Name)..." -ForegroundColor Cyan
    
    if (Test-Path $requirementsFile) {
        try {
            Set-Location $projectPath
            pip install -r requirements.txt | Out-Null
            Write-Host "✅ $($project.Name) setup completed" -ForegroundColor Green
            $successfulSetups++
        } catch {
            Write-Host "❌ Error setting up $($project.Name): $_" -ForegroundColor Red
            $failedSetups++
        } finally {
            Set-Location $PSScriptRoot
        }
    } else {
        Write-Host "⚠️ No requirements.txt found in $($project.Name)" -ForegroundColor Yellow
        $failedSetups++
    }
}

# Summary
Write-Host "`n=====================================================" -ForegroundColor Yellow
Write-Host "📊 Setup Summary:" -ForegroundColor Cyan
Write-Host "✅ Successful setups: $successfulSetups" -ForegroundColor Green
Write-Host "❌ Failed setups: $failedSetups" -ForegroundColor Red

if ($failedSetups -eq 0) {
    Write-Host "`n🎉 All projects set up successfully!" -ForegroundColor Green
    Write-Host "`n📋 Next steps:" -ForegroundColor Cyan
    Write-Host "1. Edit .env file with your actual API keys" -ForegroundColor White
    Write-Host "2. Navigate to any project directory" -ForegroundColor White
    Write-Host "3. Run: python app.py" -ForegroundColor White
    Write-Host "4. Open the provided URL in your browser" -ForegroundColor White
} else {
    Write-Host "`n⚠️ Some projects failed to set up. Check the error messages above." -ForegroundColor Yellow
}

Write-Host "`n🔗 Project URLs:" -ForegroundColor Cyan
$port = 7860
foreach ($project in $projects) {
    Write-Host "  $($project.Name): http://127.0.0.1:$port" -ForegroundColor White
    $port++
}

Write-Host "`n💡 To run a specific project:" -ForegroundColor Cyan
Write-Host "cd project-directory; python app.py" -ForegroundColor White

Write-Host "`nPress any key to continue..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
