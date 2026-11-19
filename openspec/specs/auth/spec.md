# Auth Specification

## Purpose

Authentication and session management for Condora. Users authenticate with email and password; the system issues JWT tokens stored in HttpOnly cookies. Sessions support distributed logout via Redis token blacklist and login rate limiting per IP.

## Requirements

### Requirement: User login

The system SHALL authenticate users via `POST /api/v1/auth/login` with email and password. On success, it SHALL set HttpOnly cookies (`access_token`, `refresh_token`, `user_tipo`) and return the user role in the response body.

#### Scenario: Successful login

- **GIVEN** a morador with valid credentials and `ativo=true`
- **WHEN** the client sends `POST /api/v1/auth/login`
- **THEN** the response SHALL be HTTP 200 with `{ "tipo": "<role>" }`
- **AND** cookies SHALL be set for access and refresh tokens

#### Scenario: Invalid credentials

- **GIVEN** an incorrect email or password
- **WHEN** the client sends `POST /api/v1/auth/login`
- **THEN** the response SHALL be HTTP 401 with detail "Credenciais inválidas"
- **AND** a failed login attempt SHALL be recorded for rate limiting

#### Scenario: Rate limited login

- **GIVEN** more than 10 failed login attempts from the same IP within 90 seconds
- **WHEN** the client sends `POST /api/v1/auth/login`
- **THEN** the response SHALL be HTTP 429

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

### Requirement: JWT token structure

Access and refresh tokens SHALL be JWTs signed with HS256. Access tokens SHALL include claims: `sub` (user id), `tipo`, `type` (`access` or `refresh`), `jti`, `exp`, and `condominio_id` when the user belongs to a condominium.

#### Scenario: Token issued for porteiro

- **GIVEN** a porteiro with `condominio_id` set
- **WHEN** the user logs in successfully
- **THEN** the access token payload SHALL include `condominio_id`

### Requirement: Session profile

The system SHALL expose `GET /api/v1/auth/me` returning the authenticated user's profile (`MoradorResponse`).

#### Scenario: Authenticated profile request

- **GIVEN** a valid access token in cookie or `Authorization: Bearer` header
- **WHEN** the client sends `GET /api/v1/auth/me`
- **THEN** the response SHALL return the morador profile including `id`, `nome`, `email`, `tipo`, `condominio_id`

### Requirement: Token refresh

The system SHALL renew access tokens via `POST /api/v1/auth/refresh` using the refresh token cookie.

#### Scenario: Valid refresh

- **GIVEN** a valid, non-blacklisted refresh token cookie
- **WHEN** the client sends `POST /api/v1/auth/refresh`
- **THEN** new access and refresh cookies SHALL be set
- **AND** the response SHALL be HTTP 204

#### Scenario: Blacklisted refresh token

- **GIVEN** a refresh token whose `jti` is in the Redis blacklist
- **WHEN** the client sends `POST /api/v1/auth/refresh`
- **THEN** the response SHALL be HTTP 401 with detail "Sessão encerrada"

### Requirement: Distributed logout

The system SHALL invalidate sessions via `POST /api/v1/auth/logout` by adding token `jti` values to a Redis blacklist for the remaining token TTL.

#### Scenario: User logs out

- **GIVEN** an authenticated user with valid cookies
- **WHEN** the client sends `POST /api/v1/auth/logout`
- **THEN** auth cookies SHALL be cleared
- **AND** subsequent requests with the old tokens SHALL be rejected

### Requirement: Admin bootstrap

The system SHALL allow creation of the first admin via `POST /api/v1/admin/setup` when no admin exists, protected by `SETUP_KEY` from server environment.

#### Scenario: First admin setup

- **GIVEN** no morador with `tipo=admin` exists
- **AND** `SETUP_KEY` is configured on the server
- **WHEN** a valid setup request is sent with matching `setup_key`
- **THEN** an admin morador SHALL be created with HTTP 201

#### Scenario: Setup when admin already exists

- **GIVEN** at least one admin already exists
- **WHEN** `POST /api/v1/admin/setup` is called
- **THEN** the response SHALL be HTTP 409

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
