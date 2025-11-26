<#
push_to_github.ps1

Helper script to initialize a local git repo, create an initial commit,
add the given remote, and push to GitHub. Run this from the project folder.

Usage:
  .\push_to_github.ps1 -RemoteUrl 'https://github.com/USER/REPO.git'

Notes:
- Requires `git` to be installed and on PATH.
- If pushing over HTTPS you'll need to provide credentials (use PAT as password).
- The script is conservative: it won't overwrite an existing remote named 'origin' without asking.
#>

param(
    [string] $RemoteUrl = 'https://github.com/arjunaofficial/-Unified-NMS-for-Heterogeneous-IoT-Devices.git',
    [string] $CommitMessage = 'Initial commit: add project files'
)

function Fail([string] $msg) {
    Write-Host $msg -ForegroundColor Red
    exit 1
}

Write-Host "Running push_to_github.ps1 in: $PWD"

# Check git
try {
    $gitVersion = git --version 2>$null
} catch {
    Fail "git not found. Please install Git (https://git-scm.com/download/win) and re-run this script."
}

# Initialize repo if needed
if (-not (Test-Path .git)) {
    Write-Host "Initializing new git repository..."
    git init
} else {
    Write-Host "Git repository already initialized." -ForegroundColor Yellow
}

# Configure user if missing
$name = git config user.name 2>$null
$email = git config user.email 2>$null
if (-not $name -or -not $email) {
    Write-Host "Git user.name/user.email not set. You can set them now (recommended)."
    $set = Read-Host "Set now? (y/N)"
    if ($set -match '^[Yy]') {
        $u = Read-Host "Enter your name"
        $e = Read-Host "Enter your email"
        git config user.name "$u"
        git config user.email "$e"
    } else {
        Write-Host "Skipping user config (you can set it later with git config)." -ForegroundColor Yellow
    }
}

Write-Host "Staging files..."
git add .

try {
    git commit -m "$CommitMessage"
} catch {
    Write-Host "Nothing to commit or commit failed; continuing..." -ForegroundColor Yellow
}

# Add remote if not exists
$existing = git remote 2>$null
if ($existing -match '\borigin\b') {
    Write-Host "Remote 'origin' already exists." -ForegroundColor Yellow
    $currentUrl = git remote get-url origin
    Write-Host "Current origin URL: $currentUrl"
    $choice = Read-Host "Replace remote 'origin' with $RemoteUrl ? (y/N)"
    if ($choice -match '^[Yy]') {
        git remote remove origin
        git remote add origin $RemoteUrl
    } else {
        Write-Host "Keeping existing remote." -ForegroundColor Yellow
    }
} else {
    Write-Host "Adding remote origin -> $RemoteUrl"
    git remote add origin $RemoteUrl
}

Write-Host "Creating main branch and pushing to origin..."
git branch -M main

try {
    git push -u origin main
    Write-Host "Push succeeded." -ForegroundColor Green
} catch {
    Write-Host "Push failed. Common causes: authentication required or remote repo missing." -ForegroundColor Red
    Write-Host "If you get an authentication prompt, use a GitHub Personal Access Token (PAT) as the password." -ForegroundColor Yellow
    Write-Host "To create a PAT: https://github.com/settings/tokens" -ForegroundColor Yellow
    Write-Host "You can re-run this script after configuring credentials." -ForegroundColor Yellow
}
