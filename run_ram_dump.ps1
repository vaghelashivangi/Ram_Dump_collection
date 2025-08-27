# Kryptonite RAM Dump Tool - PowerShell Launcher
# This script provides an easy way to run the RAM dump tool on Windows systems

param(
    [switch]$Help,
    [switch]$Analyze,
    [string]$DumpFile
)

function Show-Help {
    Write-Host @"
Kryptonite RAM Dump Tool - PowerShell Launcher
==============================================

Usage:
    .\run_ram_dump.ps1                    # Run RAM dump collection
    .\run_ram_dump.ps1 -Analyze           # Run analysis on existing dump
    .\run_ram_dump.ps1 -Analyze -DumpFile "path\to\dump.mem"
    .\run_ram_dump.ps1 -Help              # Show this help message

Options:
    -Help      Show this help message
    -Analyze   Run analysis instead of collection
    -DumpFile  Specify RAM dump file for analysis

Examples:
    .\run_ram_dump.ps1
    .\run_ram_dump.ps1 -Analyze -DumpFile "20231201_123456_abcd1234\abcd1234.mem"
"@
}

function Test-Administrator {
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Start-RamDump {
    Write-Host "Starting Kryptonite RAM Dump Tool..." -ForegroundColor Green
    
    # Check if Python is available
    try {
        $pythonVersion = python --version 2>&1
        Write-Host "Python found: $pythonVersion" -ForegroundColor Green
    }
    catch {
        Write-Host "Error: Python not found. Please install Python 3.x" -ForegroundColor Red
        return
    }
    
    # Check if winpmem.exe exists
    if (-not (Test-Path "winpmem.exe")) {
        Write-Host "Warning: winpmem.exe not found in current directory" -ForegroundColor Yellow
        Write-Host "Please download winpmem.exe and place it in this directory" -ForegroundColor Yellow
    }
    
    # Run the Python script
    try {
        python kryptonite_ram_dump.py
    }
    catch {
        Write-Host "Error running RAM dump tool: $_" -ForegroundColor Red
    }
}

function Start-Analysis {
    param([string]$DumpFile)
    
    Write-Host "Starting RAM Dump Analysis..." -ForegroundColor Green
    
    if (-not $DumpFile) {
        # Find the most recent dump directory
        $dumpDirs = Get-ChildItem -Directory | Where-Object { $_.Name -match "^\d{8}_\d{6}_[a-f0-9]{8}$" } | Sort-Object LastWriteTime -Descending
        
        if ($dumpDirs.Count -eq 0) {
            Write-Host "No RAM dump directories found. Please run collection first." -ForegroundColor Red
            return
        }
        
        $latestDir = $dumpDirs[0]
        $memFiles = Get-ChildItem -Path $latestDir.FullName -Filter "*.mem"
        
        if ($memFiles.Count -eq 0) {
            Write-Host "No .mem files found in latest dump directory." -ForegroundColor Red
            return
        }
        
        $DumpFile = $memFiles[0].FullName
        Write-Host "Using latest dump file: $DumpFile" -ForegroundColor Yellow
    }
    
    if (-not (Test-Path $DumpFile)) {
        Write-Host "Error: Dump file not found: $DumpFile" -ForegroundColor Red
        return
    }
    
    # Run the analysis script
    try {
        $analyzerPath = "Ram Dump\ram_dump_analyzer.py"
        if (Test-Path $analyzerPath) {
            python $analyzerPath
        }
        else {
            Write-Host "Analysis script not found: $analyzerPath" -ForegroundColor Red
        }
    }
    catch {
        Write-Host "Error running analysis: $_" -ForegroundColor Red
    }
}

# Main execution
if ($Help) {
    Show-Help
    exit
}

# Check if running as administrator (recommended for memory acquisition)
if (-not (Test-Administrator)) {
    Write-Host "Warning: Not running as administrator. Some features may not work properly." -ForegroundColor Yellow
    Write-Host "Consider running PowerShell as administrator for full functionality." -ForegroundColor Yellow
    Write-Host ""
}

if ($Analyze) {
    Start-Analysis -DumpFile $DumpFile
}
else {
    Start-RamDump
}

