# Spec Delta

## ADDED Requirements

### Requirement: Supported roles

The system SHALL support exactly the roles `admin` (platform), `gestor` (operates the condominium), `sindico` (legal representative), `porteiro` and `morador`. In the MVP, `sindico` SHALL have the same permissions as `gestor` (D-03).

#### Scenario: Login as gestor

- **GIVEN** an active user with `tipo=gestor`
- **WHEN** the client sends `POST /api/v1/auth/login` with valid credentials
- **THEN** the response SHALL be HTTP 200 with `{ "tipo": "gestor" }`

#### Scenario: Gestor and sindico share permissions

- **GIVEN** a gestor and a sindico of the same condominium
- **WHEN** both call the same management endpoint, such as `GET /api/v1/moradores`
- **THEN** both SHALL receive the same authorization outcome

#### Scenario: Unknown role rejected

- **GIVEN** a request to create or update a user
- **WHEN** `tipo` is not one of the supported roles
- **THEN** the response SHALL be HTTP 422

## MODIFIED Requirements

### Requirement: Frontend route protection

The Next.js middleware SHALL redirect unauthenticated users to `/login` and enforce role-based route access using `user_tipo` cookie.

#### Scenario: Unauthenticated access to dashboard

- **GIVEN** no `access_token` cookie
- **WHEN** the user navigates to `/painel`
- **THEN** the user SHALL be redirected to `/login`

#### Scenario: Porteiro accesses sindico route

- **GIVEN** a porteiro is authenticated
- **WHEN** the user navigates to `/moradores`
- **THEN** the user SHALL be redirected to `/portaria`

#### Scenario: Gestor accesses management route

- **GIVEN** a gestor is authenticated
- **WHEN** the user navigates to `/moradores`
- **THEN** the page SHALL load without redirect
