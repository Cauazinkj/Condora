# Design

## Context

Ver proposal.md — Why. O que o código faz hoje:

- `GET` e `PATCH /moradores/{id}` devolvem 403 quando o condomínio não bate (`_mesmo_condominio` em `moradores.py`). `DELETE` já devolve 404.
- `_mesmo_condominio` trata `None == None` como o mesmo condomínio. Um usuário sem `condominio_id` enxergaria registros com `condominio_id` nulo.
- `POST /visitantes/{id}/qrcode` não olha o `condominio_id` do visitante. A unidade de destino só é conferida no ramo `unidade_id is None`, e a recusa é 403 "Unidade fora do seu condomínio".
- `QRCodeService.validar_qr` não recebe condomínio: qualquer token válido é aceito, marcado como usado, e a resposta traz nome e CPF.
- `GET /portaria/resumo` filtra `condominio_id == porteiro.condominio_id`. Com os dois nulos, o SQL vira `IS NULL`. `acessos-recentes` já recusa esse caso com 403.
- Rotas de condomínio, bloco e troca de papel usam `require_admin`: outro papel recebe 403 antes de qualquer consulta.

## Goals / Non-Goals

**Goals:**

- Um id de outro condomínio e um id inexistente produzem a mesma resposta.
- Token de QR de outro condomínio produz a mesma resposta de token desconhecido, e o QR continua utilizável por quem o emitiu.

**Non-Goals:**

- Coluna de autoria em `visitantes` (sem ela, "morador lista só os seus" não tem como ser implementado).
- Ler o tenant do claim `condominio_id` do JWT. A autorização usa o `Morador` carregado do banco; o claim pode estar defasado.
- `public_id`, regras de TTL/CPF do QR, audit log.

## Decisions

1. **Helper em `app/core/deps.py`, sem acesso a banco.** `pertence_ao_tenant(usuario, condominio_id)` é verdadeiro para admin, e para os demais só quando `usuario.condominio_id` não é nulo e é igual ao do recurso. `get_in_tenant_or_404(usuario, recurso, condominio_id, detail)` levanta 404 com `detail` se o recurso é `None` ou não pertence. Alternativa descartada: módulo novo — a regra é a mesma família de `require_gestao`, e o plano já previa o helper em `deps.py`.
2. **Ordem: carregar, tenant, papel.** 404 antes do 403, senão o 403 denuncia que o id existe. Vale para handlers que aceitam mais de um papel no mesmo recurso (`GET`/`PATCH /moradores/{id}`, geração de QR). Rota protegida por `require_admin`, `require_porteiro` ou `require_gestao` continua 403 na dependência, antes da consulta: o papel não tem a operação em condomínio nenhum, então o status não distingue id existente de inexistente.
3. **O próprio usuário é exceção.** `GET` e `PATCH /moradores/{seu_id}` funcionam mesmo sem `condominio_id`. Qualquer outro id, para quem não tem condomínio, é 404.
4. **Listagem e resumo recusam antes da query.** Não-admin sem `condominio_id` recebe 403 "Usuário sem condomínio vinculado", a mesma mensagem da C3. Lista vazia esconderia o dado quebrado e ainda assim o `IS NULL` vazaria. `GET /unidades` já faz essa recusa.
5. **Unidade entra pelo bloco, carregado com `db.get(Bloco, unidade.bloco_id)`.** `Unidade.bloco` é lazy e quebra a sessão async (`MissingGreenlet`). A checagem roda para todo não-admin, tenha unidade ou não. Morador continua com a unidade forçada para a própria; o corpo não é confiável. O 404 usa "Unidade não encontrada", igual ao da unidade inexistente.
6. **Visitante do QR é conferido antes de criar o acesso.** 404 "Visitante não encontrado", sem o objeto do visitante no corpo.
7. **`validar_qr(db, codigo, condominio_id)`.** Se o visitante não é do condomínio informado, devolve o mesmo dict de token desconhecido (`valido: false`, motivo "QR Code não encontrado", sem ids) e não marca `usado`. O endpoint existente grava o log a partir desse dict, então o log fica igual ao de token desconhecido: `negado`, sem `visitante_id`. Porteiro sem `condominio_id` recebe 403 e o service nem é chamado. Alternativa descartada: 404 nesta rota — a spec `visitantes` pede `valido: false`.

## Risks / Trade-offs

- [Cliente que tratava 403 como "existe, mas proibido"] → o front não busca morador de outro condomínio por id; a mudança é o contrato da API. Coberto por teste que compara o corpo do 404 cross-tenant com o do id inexistente.
- [Porteiro descobre que um UUID é do condomínio dele] → 403 no próprio condomínio e 404 fora é o que D-11 pede. O id é UUID, não enumerável.
- [Assinatura nova de `validar_qr`] → os unitários atuais só chamam `gerar_imagem_qr`. A integração nova passa o condomínio.

## Migration Plan

Nenhuma migration e nenhuma mudança de JWT ou Redis. Deploy é só o backend. Rollback é reverter o commit: não há dado novo para desfazer.

## Open Questions

_Nenhuma._
