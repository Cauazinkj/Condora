# Proposal

## Why

O admin atravessa condomínios e a spec `tenancy` (D-16) exige um audit log dessa passagem: quem fez, qual ação, qual condomínio e quando. Hoje essa passagem não deixa rastro. O registro não pode levar CPF, senha nem token.

## What Changes

- Tabela `audit_logs`, só com ator, ação, condomínio alvo, `public_id` do recurso e horário.
- Cada leitura ou alteração de dado de condomínio feita por admin gera uma linha. Gestor, síndico, porteiro e morador não geram.
- Não há endpoint para ler o log nesta change. O teste lê a tabela.

## Capabilities

### New Capabilities

_Nenhuma._

### Modified Capabilities

_Nenhuma no texto. O requisito já está em `tenancy` (`skip_specs: true`)._

## Impact

- **Papéis afetados:** `admin`. Os outros papéis não mudam de resposta.
- **Tenant isolation:** o log aponta o `condominio_id` do recurso. Lista geral fica com condomínio nulo, porque não há um alvo só.
- **Redis:** sem mudança.
- **Migrations:** `007`. Sem seeder.
- **Código:** model, serviço, endpoints de moradores, visitantes, unidades e troca de papel.
