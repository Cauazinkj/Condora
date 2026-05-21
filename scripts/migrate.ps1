Write-Host "Rodando alembic upgrade head no container backend..." -ForegroundColor Cyan
docker compose exec backend alembic upgrade head
if ($LASTEXITCODE -eq 0) {
    Write-Host "Migrations aplicadas." -ForegroundColor Green
}
