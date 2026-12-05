# Builds the factory image and runs the task generator inside Docker.
# Usage (from the project folder):  powershell -ExecutionPolicy Bypass -File factory\run_in_docker.ps1 5
# API keys come from your Windows user environment variables. They are passed to Docker
# through this process only; they are never printed or written to disk.
param([int]$Count = 5)
$ErrorActionPreference = 'Stop'
$Root = (Split-Path -Parent $PSScriptRoot) -replace "\\", "/"
Set-Location $Root

$names = 'GROQ_API_KEY','GROQ_API_KEY_2','GROQ_API_KEY_3','GROQ_API_KEY_4','GROQ_API_KEY_5','GROQ_API_KEY_6',
         'MISTRAL_API_KEY','NVIDIA_API_KEY','OPENROUTER_API_KEY','GEMINI_API_KEY'
$envArgs = @()
foreach ($n in $names) {
    $v = [Environment]::GetEnvironmentVariable($n, 'User')
    if ($v) {
        [Environment]::SetEnvironmentVariable($n, $v, 'Process')
        $envArgs += @('-e', $n)
    }
}

docker build -t click-task-factory -f factory/Dockerfile factory
if ($LASTEXITCODE -ne 0) { exit 1 }

docker run --rm @envArgs `
    -v "${Root}/tasks:/factory/tasks" `
    -v "${Root}/work:/factory/work" `
    click-task-factory python -u factory/generate.py $Count
exit $LASTEXITCODE
