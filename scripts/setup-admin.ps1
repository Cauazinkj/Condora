param(
    [string]$Nome = "Admin",
    [string]$Email = "admin@condora.com",
    [string]$Password = "Admin123",
    [string]$SetupKey = "condora_setup_local",
    [string]$ApiUrl = "http://localhost:8001"
)

$body = @{
    nome      = $Nome
    email     = $Email
    password  = $Password
    setup_key = $SetupKey
} | ConvertTo-Json

Write-Host "POST $ApiUrl/api/v1/admin/setup ..." -ForegroundColor Cyan

try {
    $response = Invoke-RestMethod `
        -Uri "$ApiUrl/api/v1/admin/setup" `
        -Method POST `
        -ContentType "application/json; charset=utf-8" `
        -Body $body

    Write-Host "Admin criado com sucesso!" -ForegroundColor Green
    Write-Host "  ID:    $($response.id)"
    Write-Host "  Email: $($response.email)"
    Write-Host ""
    Write-Host "Faca login em http://localhost:3000/login" -ForegroundColor Yellow
    Write-Host "  Email: $Email"
    Write-Host "  Senha: $Password"
}
catch {
    $status = $_.Exception.Response.StatusCode.value__
    Write-Host "Erro HTTP $status" -ForegroundColor Red
    if ($status -eq 403) {
        Write-Host "Setup key invalida. Confira SETUP_KEY no .env e reinicie o backend:" -ForegroundColor Yellow
        Write-Host "  docker compose restart backend"
    }
    if ($status -eq 409) {
        Write-Host "Ja existe um admin. Use login ou outro email." -ForegroundColor Yellow
    }
    throw
}
