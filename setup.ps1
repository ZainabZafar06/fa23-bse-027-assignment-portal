# Builds and starts the Jenkins Controller, then connects the Agent to it.
# Usage: .\setup.ps1 -RepoUrl https://github.com/<user>/<repo>.git
param([Parameter(Mandatory = $true)][string]$RepoUrl)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

# Keep the password of an earlier run: it lives only in .env (git-ignored).
$password = $null
if (Test-Path .env) {
    $line = Get-Content .env | Where-Object { $_ -like 'JENKINS_ADMIN_PASSWORD=*' }
    if ($line) { $password = $line.Split('=', 2)[1] }
}
if (-not $password) { $password = [guid]::NewGuid().ToString('N').Substring(0, 16) }
$settings = @("JENKINS_ADMIN_PASSWORD=$password", "GITHUB_REPO_URL=$RepoUrl")
$settings | Set-Content .env -Encoding ascii

docker compose up -d --build controller
if ($LASTEXITCODE -ne 0) { throw 'The Controller did not start.' }

# The Controller creates the Agent's secret; read it once Jenkins is ready.
$auth = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("fa23-bse-027:$password"))
$url = 'http://localhost:8027/computer/fa23-bse-027-linux/jenkins-agent.jnlp'
$secret = $null
foreach ($try in 1..60) {
    try {
        $response = Invoke-WebRequest $url -Headers @{ Authorization = "Basic $auth" } -UseBasicParsing
        $body = $response.Content
        if ($body -is [byte[]]) { $body = [Text.Encoding]::UTF8.GetString($body) }
        $secret = [regex]::Match($body, '<argument>([0-9a-f]{64})</argument>').Groups[1].Value
        if ($secret) { break }
    } catch { }
    Start-Sleep -Seconds 5
}
if (-not $secret) { throw 'Jenkins did not become ready.' }
($settings + "JENKINS_AGENT_SECRET=$secret") | Set-Content .env -Encoding ascii

docker compose up -d --build agent
if ($LASTEXITCODE -ne 0) { throw 'The Agent did not start.' }
Write-Host 'Jenkins: http://localhost:8027  user: fa23-bse-027  password: see .env'
