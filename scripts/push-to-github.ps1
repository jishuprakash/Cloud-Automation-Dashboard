# Push Cloud Automation Platform to GitHub
# Requires: Git for Windows (https://git-scm.com/download/win)

$ErrorActionPreference = "Stop"
$RepoUrl = "https://github.com/Nanklu/Cloud-Automation-Platform.git"
$ProjectRoot = Split-Path $PSScriptRoot -Parent

Set-Location $ProjectRoot

function Get-Git {
    $git = Get-Command git -ErrorAction SilentlyContinue
    if ($git) { return $git.Source }
    $candidates = @(
        "C:\Program Files\Git\cmd\git.exe",
        "C:\Program Files\Git\bin\git.exe"
    )
    foreach ($c in $candidates) {
        if (Test-Path $c) { return $c }
    }
    Write-Host "Git not found. Install from https://git-scm.com/download/win and restart PowerShell." -ForegroundColor Red
    exit 1
}

$git = Get-Git
Write-Host "Using Git: $git" -ForegroundColor Cyan

if (-not (Test-Path ".git")) {
    & $git init
    & $git branch -M main
}

& $git remote remove origin 2>$null
& $git remote add origin $RepoUrl

& $git add -A
$status = & $git status --porcelain
if ($status) {
    & $git commit -m "Initial commit: Cloud Automation Platform

Flask REST API, React dashboard, Docker, Nginx, GitHub Actions CI/CD,
and AWS EC2 deployment automation with health checks and observability."
} else {
    Write-Host "Nothing new to commit." -ForegroundColor Yellow
}

Write-Host "Pushing to $RepoUrl ..." -ForegroundColor Cyan
& $git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host "Done! Repository: $RepoUrl" -ForegroundColor Green
} else {
    Write-Host "Push failed. If the repo is not empty, try: git pull origin main --rebase" -ForegroundColor Red
    exit $LASTEXITCODE
}
