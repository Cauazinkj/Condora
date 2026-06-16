# Tasks

## 1. Model SQLAlchemy

- [ ] 1.1 Adicionar campo `condominio_id` ao class `LogAcesso` em `backend/app/models/models.py`
- [ ] 1.2 Seguir o mesmo padrão de `Visitante` (UUID FK, nullable, index=True)

## 2. Verificação

- [ ] 2.1 Confirmar que `visitantes.py` continua passando `condominio_id` no `LogAcesso(...)` sem alteração
- [ ] 2.2 Validar specs OpenSpec: `.\scripts\openspec.ps1 validate --all`
- [ ] 2.3 Teste manual: validar QR na portaria e verificar log gravado em `logs_acesso`

## 3. Documentação

- [ ] 3.1 Arquivar change com `/opsx-archive` após implementação
