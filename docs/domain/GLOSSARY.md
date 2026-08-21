# Glossário de domínio — Condora

| Termo | Significado | Não confundir com |
|-------|-------------|-------------------|
| **Condomínio** | Tenant / empreendimento gerido. Unidade de isolamento de dados. | Bloco |
| **Bloco** | Edificação ou torre dentro do condomínio (ex.: “Bloco A”). | Unidade |
| **Unidade** | Apartamento, sala ou casa identificada por número dentro de um bloco. | Morador |
| **Morador** | Pessoa com login; `tipo` define o papel. | |
| **Gestor** | Operador do condomínio no sistema (`tipo=gestor`). | Síndico jurídico |
| **Síndico** | Papel jurídico (`tipo=sindico`); no MVP mesmas permissões que gestor. | Gestor |
| **Papel / tipo** | `admin` \| `gestor` \| `sindico` \| `porteiro` \| `morador`. | |
| **Visitante** | Pessoa externa cadastrada para visita; sem login no MVP. | Morador |
| **Acesso QR** | Autorização temporária de entrada no **condomínio** (entrada geral). Unidade destino opcional. | Log de acesso |
| **Token de acesso** | Segredo embutido no QR (`token_acesso`); não é o ID do visitante. | UUID do registro `acessos_qr.id` |
| **Log de acesso** | Evento de entrada/saída permitida ou negada. | Autorização QR |
| **Tenant** | Condomínio; isolamento por `condominio_id`. | |
| **Soft delete** | Desativação (`ativo=false`) sem apagar a linha. | Hard delete |
| **ID interno** | Chave primária no banco (hoje UUID). | ID público / token |
| **ID público** | Identificador seguro para API/URLs (proposta ADR 0001). | PK interna |
| **PII** | Dados pessoais identificáveis (nome, CPF, telefone, etc.). | |
| **IDOR** | Insecure Direct Object Reference — acessar recurso de outro usuário/tenant só mudando o ID. | |
