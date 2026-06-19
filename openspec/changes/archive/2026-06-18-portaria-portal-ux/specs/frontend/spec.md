# Frontend Specification (Delta)

## MODIFIED Requirements

### Requirement: Role-based home redirect

After login, users SHALL be redirected to a home route based on their role.

| Role | Home route |
|------|------------|
| admin | `/admin/condominios` |
| sindico | `/overview` |
| porteiro | `/portaria` |
| morador | `/minha-unidade` |

#### Scenario: Porteiro login redirect

- **GIVEN** a porteiro logs in successfully
- **WHEN** authentication completes
- **THEN** the browser SHALL navigate to `/portaria` (portaria dashboard, not bare validation form)

### Requirement: Implemented vs placeholder pages

The frontend SHALL distinguish between fully implemented pages and placeholders.

| Route | Status |
|-------|--------|
| `/` | Implemented |
| `/login` | Implemented |
| `/overview` | Implemented |
| `/residents` | Implemented |
| `/portaria` | Implemented (dashboard) |
| `/portaria/validar` | Implemented |
| `/portaria/acessos` | Implemented |
| `/visitors` | Placeholder |
| `/vehicles` | Placeholder |
| `/access-control` | Placeholder |
| `/admin/condominios` | Implemented |
| `/minha-unidade` | Shell only |

#### Scenario: Portaria sub-routes for porteiro

- **GIVEN** an authenticated porteiro
- **WHEN** navigating portaria features
- **THEN** validation SHALL occur at `/portaria/validar`
- **AND** the home dashboard SHALL be at `/portaria`

## ADDED Requirements

### Requirement: Portaria layout consistency

The portaria route group SHALL use the same light visual language as the sindico dashboard (gray background, white cards, brand colors) rather than a standalone dark theme.

#### Scenario: Visual consistency

- **GIVEN** an authenticated porteiro on any `/portaria/*` page
- **WHEN** the page renders
- **THEN** the layout SHALL use shared Condora styling (sidebar, cards, btn-primary)
- **AND** remain readable on desktop monitors typical of a concierge desk
