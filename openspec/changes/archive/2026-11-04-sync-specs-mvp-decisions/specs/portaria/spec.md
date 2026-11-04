# Spec Delta

## ADDED Requirements

### Requirement: Camera QR validation

The `/portaria/validar` page SHALL validate QR codes using the device camera, and SHALL keep manual token entry (paste or USB keyboard-wedge scanner) as fallback (D-04).

#### Scenario: Porteiro scans QR with camera

- **GIVEN** an authenticated porteiro on `/portaria/validar` who granted camera permission
- **WHEN** a visitor presents a QR code to the camera
- **THEN** the UI SHALL decode the `token_acesso` and submit it to `POST /api/v1/visitantes/validar-qr` without manual typing

#### Scenario: Camera unavailable

- **GIVEN** an authenticated porteiro on `/portaria/validar`
- **WHEN** camera permission is denied or no camera is available
- **THEN** the UI SHALL show the manual token input and keep validation working

### Requirement: Portaria visitor registration page

The system SHALL expose `/portaria/visitantes` where a porteiro registers visitors of their condominium (D-22).

#### Scenario: Porteiro registers walk-in visitor

- **GIVEN** an authenticated porteiro on `/portaria/visitantes`
- **WHEN** the user submits name and CPF of a visitor
- **THEN** the UI SHALL call `POST /api/v1/visitantes`
- **AND** the new visitor SHALL appear in the list with CPF masked

## MODIFIED Requirements

### Requirement: Portaria navigation shell

The frontend SHALL provide a navigable portaria portal under `/portaria/*` exclusive to users with `tipo=porteiro`.

#### Scenario: Porteiro sees sidebar navigation

- **GIVEN** an authenticated porteiro
- **WHEN** any `/portaria/*` page loads
- **THEN** a sidebar SHALL display links to Início, Validar QR, Acessos and Visitantes
- **AND** the porteiro name and logout action SHALL appear in the sidebar footer

#### Scenario: Non-porteiro blocked from portaria routes

- **GIVEN** an authenticated gestor
- **WHEN** the user navigates to `/portaria/validar`
- **THEN** middleware SHALL redirect to the role home route

### Requirement: Dedicated QR validation page

The system SHALL expose `/portaria/validar` for QR code validation with operational UX.

#### Scenario: Validate QR with enriched feedback

- **GIVEN** an authenticated porteiro on `/portaria/validar`
- **WHEN** the user submits a valid access token by camera or manual input
- **THEN** the UI SHALL call `POST /api/v1/visitantes/validar-qr`
- **AND** display a clear success state with visitor name, and destination unit only when one was informed
- **AND** reset for the next validation after a short delay

#### Scenario: Invalid QR shows reason

- **GIVEN** an expired or used token
- **WHEN** validation is submitted
- **THEN** the UI SHALL display a denial state with the `motivo` returned by the API

### Requirement: Portaria recent accesses API

The system SHALL expose `GET /api/v1/portaria/acessos-recentes` restricted to porteiro, gestor and sindico roles, scoped to the user's condominium.

#### Scenario: Recent logs for porteiro condominium

- **GIVEN** an authenticated porteiro
- **WHEN** `GET /api/v1/portaria/acessos-recentes` is called
- **THEN** the response SHALL return the most recent access logs for the porteiro's condominium ordered by timestamp descending

#### Scenario: Gestor reviews accesses

- **GIVEN** an authenticated gestor of condominium A
- **WHEN** `GET /api/v1/portaria/acessos-recentes` is called
- **THEN** the response SHALL return only access logs of condominium A

#### Scenario: Morador cannot read access logs

- **GIVEN** an authenticated morador
- **WHEN** `GET /api/v1/portaria/acessos-recentes` is called
- **THEN** the response SHALL be HTTP 403
