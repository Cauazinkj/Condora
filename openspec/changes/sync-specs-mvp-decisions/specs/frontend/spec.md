# Spec Delta

## ADDED Requirements

### Requirement: Legacy route redirects

Legacy English routes SHALL permanently redirect to their pt-BR equivalents so existing bookmarks keep working (D-20): `/overview` → `/painel`, `/residents` → `/moradores`, `/visitors` → `/visitantes`, `/vehicles` → `/veiculos`, `/access-control` → `/acessos`.

#### Scenario: Old bookmark

- **GIVEN** an authenticated gestor
- **WHEN** the user navigates to `/residents`
- **THEN** the browser SHALL be redirected to `/moradores`

## MODIFIED Requirements

### Requirement: Role-based home redirect

After login, users SHALL be redirected to a home route based on their role.

| Role | Home route |
|------|------------|
| admin | `/admin/condominios` |
| gestor | `/painel` |
| sindico | `/painel` |
| porteiro | `/portaria` |
| morador | `/minha-unidade` |

#### Scenario: Sindico login redirect

- **GIVEN** a gestor or sindico logs in successfully
- **WHEN** authentication completes
- **THEN** the browser SHALL navigate to `/painel`

#### Scenario: Porteiro login redirect

- **GIVEN** a porteiro logs in successfully
- **WHEN** authentication completes
- **THEN** the browser SHALL navigate to `/portaria` (portaria dashboard, not bare validation form)

### Requirement: Dashboard for sindico and admin

Authenticated gestores, sindicos and admins SHALL access management routes: `/painel`, `/moradores`, `/visitantes`, `/veiculos`, `/acessos`.

#### Scenario: Overview metrics

- **GIVEN** an authenticated gestor on `/painel`
- **WHEN** the page loads
- **THEN** metrics for moradores and visitantes SHALL be fetched from the API

### Requirement: Implemented vs placeholder pages

The frontend SHALL distinguish between fully implemented pages and placeholders.

| Route | Status |
|-------|--------|
| `/` | Implemented |
| `/login` | Implemented |
| `/painel` | Implemented |
| `/moradores` | Implemented |
| `/visitantes` | Implemented |
| `/veiculos` | Placeholder |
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

- **GIVEN** `/veiculos` is currently a placeholder
- **WHEN** a change proposes vehicles UI work
- **THEN** the change SHALL use delta specs with ADDED requirements, not assume the UI already exists
