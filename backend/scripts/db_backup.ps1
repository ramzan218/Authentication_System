param(
    [string]$DbUrl = $env:DATABASE_URL,
    [string]$OutDir = ".\backups"
)

New-Item -ItemType Directory -Path $OutDir -Force | Out-Null

if (-not $DbUrl) {
    Write-Error "DATABASE_URL not provided. Set env var or pass -DbUrl."
    exit 1
}

if ($DbUrl -like "sqlite*") {
    $path = $DbUrl -replace "sqlite:///", ""
    if (-not (Test-Path $path)) { Write-Error "SQLite DB path not found: $path"; exit 1 }
    $dest = Join-Path $OutDir ("backup_{0}.db" -f (Get-Date -Format "yyyyMMddHHmmss"))
    Copy-Item -Path $path -Destination $dest -Force
    Write-Output "SQLite backup created: $dest"
    exit 0
}

$pgDumpCmd = Get-Command pg_dump -ErrorAction SilentlyContinue
if (-not $pgDumpCmd) {
    Write-Error "pg_dump not found. Install PostgreSQL client and add pg_dump.exe to PATH."
    exit 1
}

try {
    $ts = (Get-Date).ToString("yyyyMMddHHmmss")
    $out = Join-Path $OutDir "pg_dump_$ts.sql"
    & $pgDumpCmd.Source --dbname=$DbUrl --file=$out
    if ($LASTEXITCODE -ne 0) { Write-Error "pg_dump failed with exit code $LASTEXITCODE"; exit $LASTEXITCODE }
    Write-Output "Postgres dump created: $out"
} catch {
    Write-Error "Backup failed: $_"
    exit 1
}