# Navegação — Condora

> **Status:** no ar · rotas em **pt-BR** (D-20)  
> A migração acabou. As cinco URLs antigas redirecionam de forma permanente (308); a lista mora em `frontend/legacy-redirects.json`.

## Mapa alvo (pt-BR)

```
Público
├── /                      Landing
└── /login                 Login

admin (plataforma)
└── /admin/condominios

sindico / gestor (+ admin em rotas de gestão)
├── /painel
├── /moradores
├── /visitantes
├── /veiculos
└── /acessos

porteiro
├── /portaria
├── /portaria/validar
├── /portaria/acessos
└── /portaria/visitantes

morador
├── /minha-unidade
└── /minha-unidade/visitantes
```

## Redirect pós-login

| tipo | destino |
|------|---------|
| admin | `/admin/condominios` |
| gestor | `/painel` |
| sindico | `/painel` |
| porteiro | `/portaria` |
| morador | `/minha-unidade` |

## Tabela de migração (legado → alvo)

| Legado | Alvo |
|--------|------|
| `/overview` | `/painel` |
| `/residents` | `/moradores` |
| `/visitors` | `/visitantes` |
| `/vehicles` | `/veiculos` |
| `/access-control` | `/acessos` |
| `/portaria/*` | mantém |
| `/minha-unidade/*` | mantém |
| `/admin/condominios` | mantém |
| `/login` | mantém |

Redirect permanente (308) das cinco URLs antigas, para não quebrar bookmark. `next.config.js` lê `frontend/legacy-redirects.json`.

## Princípios

1. Uma home por papel  
2. Portaria: validar → feedback → próximo (câmera + cola manual)  
3. URLs em pt-BR, curtas, sem IDs de recurso na path pública desnecessária  
4. Middleware Next = UX; API = segurança  

## IDs nas URLs

Preferir: `/moradores` + detalhe por `public_id` só quando necessário.  
Evitar: `/moradores/<uuid-interno>`.
