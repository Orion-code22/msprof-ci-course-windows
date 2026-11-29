$ErrorActionPreference = 'Stop'
$OutputEncoding = [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
$root = Split-Path $PSScriptRoot -Parent
$book = 'D:\CI\msprof-ci-course-windows'
$lab = 'D:\CI\myprof-ci-02'
$python = Join-Path $book '.venv\Scripts\python.exe'
$course = Get-Content (Join-Path $root 'tools\course-source.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$pages = Get-Content (Join-Path $root 'tools\windows-pages.json') -Raw -Encoding UTF8 | ConvertFrom-Json

function Invoke-Block([string]$command) {
    $tokens = $null; $parseErrors = $null
    [System.Management.Automation.Language.Parser]::ParseInput($command, [ref]$tokens, [ref]$parseErrors) | Out-Null
    if ($parseErrors.Count) { throw ($parseErrors | Out-String) }
    & ([scriptblock]::Create($command))
}

# Parse every displayed PowerShell block on the actual target shell.
$count = 0
foreach ($lesson in $course.lessons) {
    foreach ($step in $lesson.steps) {
        if ($step.command) {
            $tokens = $null; $parseErrors = $null
            [System.Management.Automation.Language.Parser]::ParseInput($step.command, [ref]$tokens, [ref]$parseErrors) | Out-Null
            if ($parseErrors.Count) { throw "Chapter $($lesson.id): $parseErrors" }
            $count++
        }
    }
}
foreach ($page in @($pages.setup, $pages.resume)) {
    foreach ($step in $page.steps) {
        if ($step.command) {
            $tokens = $null; $parseErrors = $null
            [System.Management.Automation.Language.Parser]::ParseInput($step.command, [ref]$tokens, [ref]$parseErrors) | Out-Null
            if ($parseErrors.Count) { throw "Windows preparation page: $parseErrors" }
            $count++
        }
    }
}
Write-Host "PASS native PowerShell parsing: $count command blocks"

# Installation instructions are parsed on both shells, never installed on CI.
$runbook = Get-Content (Join-Path $root 'WINDOWS_EXECUTION_STEPS.md') -Raw -Encoding UTF8
$blocks = [regex]::Matches($runbook, '```powershell\r?\n(.*?)\r?\n```', [System.Text.RegularExpressions.RegexOptions]::Singleline)
if ($blocks.Count -lt 8) { throw 'The numbered Windows runbook is incomplete' }
foreach ($block in $blocks) {
    $tokens = $null; $parseErrors = $null
    [System.Management.Automation.Language.Parser]::ParseInput($block.Groups[1].Value, [ref]$tokens, [ref]$parseErrors) | Out-Null
    if ($parseErrors.Count) { throw "Installation runbook syntax: $parseErrors" }
    $count++
}
Write-Host "PASS installation runbook syntax: $($blocks.Count) blocks; installer execution remains an onsite task"

# Prepare MSVC using the same displayed setup block; it changes only this process.
Invoke-Block $pages.setup.steps[3].command

# Execute the first Git round trip against a disposable local bare server.
$fixture = Join-Path 'D:\CI' ('git-fixture-' + [Guid]::NewGuid().ToString('N'))
$workspace = Join-Path $fixture 'workspace'
$remote = Join-Path $fixture 'myprof-ci-02.git'
$seed = Join-Path $fixture 'seed'
$learner = Join-Path $workspace 'myprof-ci-02'
New-Item -ItemType Directory -Force -Path $workspace | Out-Null
git init --bare --initial-branch=main $remote
if ($LASTEXITCODE) { throw 'bare init failed' }
git clone $remote $seed
if ($LASTEXITCODE) { throw 'seed clone failed' }
git -C $seed config user.name 'Local fixture'
git -C $seed config user.email 'fixture@example.invalid'
Set-Content -LiteralPath (Join-Path $seed 'README.md') -Value '# fixture' -Encoding UTF8
git -C $seed add README.md
git -C $seed commit -m 'fixture: initial README'
git -C $seed push origin main
if ($LASTEXITCODE) { throw 'seed push failed' }
foreach ($number in @(3, 4, 5, 6)) {
    foreach ($step in $course.lessons[$number - 1].steps) {
        if ($step.command) {
            $command = $step.command.Replace($lab, $learner).Replace("Set-Location 'D:\CI'", "Set-Location '$workspace'").Replace('https://github.com/Orion-code22/myprof-ci-02.git', "'$remote'")
            Invoke-Block $command
        }
    }
}
git -C $seed fetch origin lesson/first-change
git -C $seed merge --no-ff FETCH_HEAD -m 'fixture: merge PR on local server'
git -C $seed push origin main
if ($LASTEXITCODE) { throw 'fixture merge failed' }
$command = $course.lessons[8].steps[0].command.Replace($lab, $learner)
Invoke-Block $command
$branch = git -C $learner branch --show-current
if ($branch -ne 'main') { throw 'Git round trip did not return to main' }
Write-Host 'PASS displayed PowerShell Git clone/branch/commit/push/local-merge/pull'

# The fixture starts at chapter23: validate resume without completing chapter24.
Invoke-Block $pages.resume.steps[2].command
if (Test-Path (Join-Path $lab 'package_artifact.py')) { throw 'Chapter24 was advanced prematurely' }
Invoke-Block $course.lessons[19].steps[2].command

# Execute the actual displayed copy/run blocks at the packaging, smoke and entry milestones.
foreach ($number in @(24, 26, 32)) {
    $lesson = $course.lessons[$number - 1]
    $copy = $lesson.steps | Where-Object { $_.command -and $_.command.Contains('Copy-Item') } | Select-Object -First 1
    Invoke-Block $copy.command
    foreach ($step in $lesson.steps) {
        if ($step.command -and ($step.command.Contains('cl.exe /nologo') -or $step.command.Contains('ci_entry.py test'))) {
            Invoke-Block $step.command
        }
    }
    Write-Host "PASS displayed Windows commands: chapter $number"
}
& $python (Join-Path $root 'tools\validate_programs.py') --lab $lab
if ($LASTEXITCODE) { throw 'Package/resume regression checks failed' }
Set-Location $root
$result = @{ status = 'passed'; shell = $PSVersionTable.PSVersion.ToString(); edition = $PSVersionTable.PSEdition; parsed_blocks = $count; milestones = @(23,24,26,32); scope = 'Native Windows commands and isolated local Git fixture; not learner GitHub PRs or company installation' }
New-Item -ItemType Directory -Force -Path '.qa' | Out-Null
$result | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath '.qa\windows-result.json' -Encoding UTF8
Write-Host 'ALL NATIVE WINDOWS CHECKS PASSED'
