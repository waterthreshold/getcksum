[CmdletBinding()]
param(
    [switch]$SkipTests,
    [switch]$Clean
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Resolve project root regardless of where the script is invoked from
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$SrcDir = Join-Path $ProjectRoot "src"
$EntryScript = Join-Path $SrcDir "main.py"
$TestsDir = Join-Path $ProjectRoot "tests"
$IconPath = Join-Path $ProjectRoot "assets\app.ico"
$BuildDir = Join-Path $ProjectRoot "build"
$DistDir = Join-Path $ProjectRoot "dist"

Push-Location $ProjectRoot
try {
    if ($Clean) {
        Write-Host "Cleaning build and dist directories..." -ForegroundColor Cyan
        foreach ($dir in @($BuildDir, $DistDir)) {
            if (Test-Path -LiteralPath $dir) {
                Remove-Item -LiteralPath $dir -Recurse -Force
            }
        }
        Get-ChildItem -Path $ProjectRoot -Filter "*.spec" -File -ErrorAction SilentlyContinue |
            Remove-Item -Force
    }

    $env:PYTHONPATH = $SrcDir

    if (-not $SkipTests) {
        Write-Host "Running unit tests..." -ForegroundColor Cyan
        python -m unittest discover -s $TestsDir -v
        if ($LASTEXITCODE -ne 0) {
            throw "Unit tests failed with exit code $LASTEXITCODE."
        }
    }

    if (-not (Test-Path -LiteralPath $EntryScript)) {
        throw "Entry script not found: $EntryScript"
    }

    $pyinstallerArgs = @(
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--paths", $SrcDir,
        "--workpath", $BuildDir,
        "--distpath", $DistDir,
        "--specpath", $BuildDir,
        "--name", "ChkSum"
    )

    if (Test-Path -LiteralPath $IconPath) {
        $pyinstallerArgs += @("--icon", $IconPath)
    }
    else {
        Write-Warning "Icon not found at '$IconPath'. Building without custom icon."
    }

    $pyinstallerArgs += $EntryScript

    Write-Host "Building standalone ChkSum.exe with PyInstaller..." -ForegroundColor Cyan
    pyinstaller @pyinstallerArgs
    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller failed with exit code $LASTEXITCODE."
    }

    $OutputExe = Join-Path $DistDir "ChkSum.exe"
    Write-Host "Build succeeded: $OutputExe" -ForegroundColor Green
}
finally {
    Pop-Location
}