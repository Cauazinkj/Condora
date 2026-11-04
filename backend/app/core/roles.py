"""Papéis de usuário (D-03) e agrupamentos usados nas regras de acesso."""

TIPOS_VALIDOS = frozenset({"admin", "gestor", "sindico", "porteiro", "morador"})

# No MVP, gestor e síndico têm as mesmas permissões.
TIPOS_GESTAO = ("gestor", "sindico")

TIPOS_COM_UNIDADE = ("morador", "sindico")
TIPOS_SO_COM_CONDOMINIO = ("porteiro", "gestor")
