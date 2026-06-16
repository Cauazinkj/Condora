# Tenancy Specification

## Purpose

Multi-tenant isolation for Condora. Each condominium is a tenant. Data for moradores, visitantes and access logs SHALL be scoped by `condominio_id` to support horizontal scaling without cross-tenant data leakage.

## Requirements

### Requirement: Tenant column on core tables

The database SHALL store `condominio_id` (UUID, indexed, FK to `condominios`) on `moradores`, `visitantes` and `logs_acesso` tables (migration 002).

#### Scenario: Indexed tenant filter

- **GIVEN** a sindico belonging to condominium A
- **WHEN** the system lists moradores
- **THEN** the query SHALL filter `WHERE condominio_id = <user.condominio_id>` without requiring multi-table JOINs

### Requirement: Admin tenant bypass

Users with `tipo=admin` SHALL bypass tenant filters and MAY access data across all condominiums.

#### Scenario: Admin lists all moradores

- **GIVEN** an authenticated admin
- **WHEN** `GET /api/v1/moradores` is called
- **THEN** the response SHALL include moradores from all condominiums

### Requirement: Morador condominio resolution

When creating a morador, the system SHALL resolve `condominio_id` based on role rules.

#### Scenario: Morador created with unit

- **GIVEN** a morador or sindico with `unidade_id`
- **WHEN** `POST /api/v1/moradores` is called
- **THEN** `condominio_id` SHALL be resolved from unidade → bloco → condominio

#### Scenario: Porteiro created with condominium

- **GIVEN** a porteiro without `unidade_id`
- **WHEN** `POST /api/v1/moradores` is called
- **THEN** `condominio_id` MUST be provided in the request body

#### Scenario: Admin without unit

- **GIVEN** an admin morador
- **WHEN** created via admin endpoint
- **THEN** both `unidade_id` and `condominio_id` SHALL be null

### Requirement: Cross-tenant access denial

Non-admin users SHALL NOT read or modify resources belonging to another condominium.

#### Scenario: Sindico accesses morador from another condominium

- **GIVEN** a sindico from condominium A
- **WHEN** `GET /api/v1/moradores/{id}` is called for a morador from condominium B
- **THEN** the response SHALL be HTTP 403

### Requirement: Visitante tenant inheritance

New visitantes SHALL inherit `condominio_id` from the authenticated user who creates them.

#### Scenario: Sindico registers visitante

- **GIVEN** a sindico with `condominio_id` set
- **WHEN** `POST /api/v1/visitantes` is called
- **THEN** the created visitante SHALL have the same `condominio_id`

### Requirement: Access log tenant attribution

Log entries created during QR validation SHALL record the porteiro's `condominio_id`.

#### Scenario: Porteiro validates QR

- **GIVEN** a porteiro from condominium A
- **WHEN** `POST /api/v1/visitantes/validar-qr` is called
- **THEN** a `LogAcesso` record SHALL be created with `condominio_id` of condominium A

### Requirement: JWT tenant context

Access and refresh tokens SHALL embed `condominio_id` when the user has one, enabling stateless tenant context in distributed deployments.

#### Scenario: Token carries tenant

- **GIVEN** a morador with `condominio_id`
- **WHEN** tokens are issued at login
- **THEN** both access and refresh JWT payloads SHALL include `condominio_id`
