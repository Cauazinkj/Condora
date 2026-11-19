# Expurga logs_acesso com mais de 6 meses (D-23). Não apaga audit_logs.
# Rode na raiz do repositório, com o Docker ligado.
#
# Agendar uma vez por dia (o comando abaixo não é executado por este script):
# schtasks /Create /TN "Condora expurgo de logs" /SC DAILY /ST 03:00 /TR "powershell -NoProfile -File `"<caminho>\scripts\expurgar-logs.ps1`""

$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

docker compose run --rm backend python -m app.retention
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
