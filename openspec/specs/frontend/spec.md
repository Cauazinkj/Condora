# Frontend Specification

## Purpose

Next.js web application providing role-based interfaces for Condora. Public landing and login; authenticated areas segmented by user role via middleware and layout groups.

## Requirements

### Requirement: Landing page

The system SHALL expose a public marketing landing page at `/` with product information and contact form.

#### Scenario: Anonymous visitor

- **GIVEN** an unauthenticated user
- **WHEN** the user navigates to `/`
- **THEN** the landing page SHALL render without requiring login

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

### Requirement: API client layer

Frontend API calls SHALL go through `frontend/src/lib/api.ts` (Axios) and domain services in `frontend/src/services/`.

#### Scenario: Service calls backend

- **GIVEN** `residentsService.list()` is called
- **WHEN** the user is authenticated with valid cookies
- **THEN** the request SHALL be sent to `/api/v1/moradores` with credentials included

### Requirement: Auth hook

The `useAuth` hook SHALL manage login, logout, session loading via `authService.me()` and expose `user`, `isAuthenticated`, `isLoading`, `isChecking`.

#### Scenario: Session restore on page load

- **GIVEN** valid auth cookies exist
- **WHEN** a protected page mounts and calls `useAuth`
- **THEN** `user` SHALL be populated from `GET /api/v1/auth/me`

### Requirement: Data fetching with TanStack Query

List and mutation operations on implemented pages SHALL use TanStack Query for caching and invalidation.

#### Scenario: Create morador invalidates list

- **GIVEN** the moradores list is cached
- **WHEN** a new morador is created successfully
- **THEN** the `["moradores"]` query SHALL be invalidated and refetched

### Requirement: Portaria layout consistency

The portaria route group SHALL use the same light visual language as the sindico dashboard (gray background, white cards, brand colors) rather than a standalone dark theme.

#### Scenario: Visual consistency

- **GIVEN** an authenticated porteiro on any `/portaria/*` page
- **WHEN** the page renders
- **THEN** the layout SHALL use shared Condora styling (sidebar, cards, btn-primary)
- **AND** remain readable on desktop monitors typical of a concierge desk

### Requirement: Morador portal layout

The morador route group under `/minha-unidade/*` SHALL use the same sidebar + central content layout pattern as the sindico dashboard and portaria portal.

#### Scenario: Morador sees sidebar navigation

- **GIVEN** an authenticated morador
- **WHEN** any `/minha-unidade/*` page loads
- **THEN** a sidebar SHALL display links to Início and Visitantes
- **AND** the morador name and logout action SHALL appear in the sidebar footer

### Requirement: Legacy route redirects

Legacy English routes SHALL permanently redirect to their pt-BR equivalents so existing bookmarks keep working (D-20): `/overview` → `/painel`, `/residents` → `/moradores`, `/visitors` → `/visitantes`, `/vehicles` → `/veiculos`, `/access-control` → `/acessos`.

#### Scenario: Old bookmark

- **GIVEN** an authenticated gestor
- **WHEN** the user navigates to `/residents`
- **THEN** the browser SHALL be redirected to `/moradores`
