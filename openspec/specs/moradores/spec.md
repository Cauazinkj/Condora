# Moradores Specification

## Purpose

Management of system users (moradores, síndicos, porteiros and admins). All users share the `moradores` table with a `tipo` field determining role and access rules.

## Requirements

### Requirement: List moradores

The system SHALL expose `GET /api/v1/moradores` with pagination and optional search, restricted to gestor, sindico and admin roles. Gestor and sindico SHALL only see users of their own condominium.

#### Scenario: Paginated list with search

- **GIVEN** an authenticated gestor
- **WHEN** `GET /api/v1/moradores?page=1&per_page=20&busca=João` is called
- **THEN** the response SHALL return up to 20 active moradores matching the search within the gestor's condominium

#### Scenario: Porteiro cannot list moradores

- **GIVEN** an authenticated porteiro
- **WHEN** `GET /api/v1/moradores` is called
- **THEN** the response SHALL be HTTP 403

### Requirement: Create morador

The system SHALL expose `POST /api/v1/moradores` restricted to admin, gestor and sindico roles. Gestor and sindico SHALL create users (`morador`, `porteiro`, `gestor`, `sindico`) only in their own condominium; only admin SHALL create users of type `admin`.

#### Scenario: Create morador with unit

- **GIVEN** an authenticated gestor
- **WHEN** a valid `MoradorCreate` payload is sent with `tipo=morador` and a `unidade_id` of the gestor's condominium
- **THEN** a new morador SHALL be created with HTTP 201
- **AND** password SHALL be stored as bcrypt hash

#### Scenario: Gestor cannot create admin

- **GIVEN** an authenticated gestor
- **WHEN** `POST /api/v1/moradores` is sent with `tipo=admin`
- **THEN** the response SHALL be HTTP 403

#### Scenario: Duplicate CPF or email

- **GIVEN** a morador with the same CPF or email already exists
- **WHEN** `POST /api/v1/moradores` is called
- **THEN** the response SHALL be HTTP 409

### Requirement: Read morador

The system SHALL expose `GET /api/v1/moradores/{id}` and `GET /api/v1/moradores/me`.

#### Scenario: Morador reads own profile

- **GIVEN** an authenticated morador
- **WHEN** `GET /api/v1/moradores/me` is called
- **THEN** the response SHALL return the morador's own profile

### Requirement: Update morador

The system SHALL expose `PATCH /api/v1/moradores/{id}` allowing self-update or admin update of allowed fields (`nome`, `telefone`, `foto_url`).

#### Scenario: Morador updates phone

- **GIVEN** an authenticated morador
- **WHEN** `PATCH /api/v1/moradores/{own_id}` is sent with `{ "telefone": "11999999999" }`
- **THEN** the morador's telefone SHALL be updated

### Requirement: Soft delete morador

The system SHALL expose `DELETE /api/v1/moradores/{id}` restricted to admin, gestor and sindico, setting `ativo=false` instead of physical deletion. Gestor and sindico SHALL only deactivate users of their own condominium.

#### Scenario: Admin deactivates morador

- **GIVEN** an authenticated admin
- **WHEN** `DELETE /api/v1/moradores/{id}` is called
- **THEN** the morador's `ativo` field SHALL be set to false
- **AND** the response SHALL be HTTP 204

#### Scenario: Gestor deactivates morador

- **GIVEN** an authenticated gestor
- **WHEN** `DELETE /api/v1/moradores/{id}` is called for a morador of the same condominium
- **THEN** the morador's `ativo` field SHALL be set to false
- **AND** the response SHALL be HTTP 204

#### Scenario: Gestor deactivates morador from another condominium

- **GIVEN** an authenticated gestor from condominium A
- **WHEN** `DELETE /api/v1/moradores/{id}` is called for a morador of condominium B
- **THEN** the response SHALL be HTTP 404

### Requirement: Role assignment rules

Morador creation SHALL enforce role-specific constraints on `unidade_id` and `condominio_id` as defined in tenancy spec.

#### Scenario: Porteiro without condominio_id

- **GIVEN** an admin creating a porteiro
- **WHEN** `condominio_id` is omitted
- **THEN** the response SHALL be HTTP 400

### Requirement: Frontend residents page

The frontend `/moradores` page SHALL provide CRUD UI for moradores consuming the moradores API, available to gestor, sindico and admin roles.

#### Scenario: Sindico creates morador from UI

- **GIVEN** an authenticated gestor or sindico on `/moradores`
- **WHEN** the user submits the create form with valid data
- **THEN** a new morador SHALL be created via the API
- **AND** the list SHALL refresh
