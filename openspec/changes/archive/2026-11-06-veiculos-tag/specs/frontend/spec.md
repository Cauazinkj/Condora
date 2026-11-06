# Spec Delta

## MODIFIED Requirements

### Requirement: Implemented vs placeholder pages

The frontend SHALL distinguish between fully implemented pages and placeholders.

| Route | Status |
|-------|--------|
| `/` | Implemented |
| `/login` | Implemented |
| `/painel` | Implemented |
| `/moradores` | Implemented |
| `/visitantes` | Implemented |
| `/veiculos` | Implemented |
| `/acessos` | Placeholder |
| `/portaria` | Implemented (dashboard) |
| `/portaria/validar` | Implemented |
| `/portaria/acessos` | Implemented |
| `/portaria/visitantes` | Placeholder |
| `/admin/condominios` | Implemented |
| `/minha-unidade` | Implemented (morador dashboard) |
| `/minha-unidade/visitantes` | Implemented |

#### Scenario: Portaria sub-routes for porteiro

- **GIVEN** an authenticated porteiro
- **WHEN** navigating portaria features
- **THEN** validation SHALL occur at `/portaria/validar`
- **AND** the home dashboard SHALL be at `/portaria`

#### Scenario: Agent implements visitors page

- **GIVEN** `/visitantes` is listed as Implemented
- **WHEN** a change proposes visitors UI work
- **THEN** the change SHALL use MODIFIED requirements on the existing behavior instead of re-adding it

#### Scenario: Agent implements a placeholder page

- **GIVEN** `/acessos` is currently a placeholder
- **WHEN** a change proposes access-control UI work
- **THEN** the change SHALL use delta specs with ADDED requirements, not assume the UI already exists
