# Testa login + /me (via API direta na porta 8001)
param(
    [string]$Email = "admin@condora.com",
    [string]$Password = "Admin123"
)

$body = @{ email = $Email; password = $Password } | ConvertTo-Json
$r = Invoke-RestMethod -Uri "http://localhost:8001/api/v1/auth/login" -Method POST `
    -ContentType "application/json" -Body $body -SessionVariable ws
Write-Host "Login OK — tipo: $($r.tipo)" -ForegroundColor Green
$me = Invoke-RestMethod -Uri "http://localhost:8001/api/v1/auth/me" -WebSession $ws
Write-Host "Perfil: $($me.nome) <$($me.email)> [$($me.tipo)]"
