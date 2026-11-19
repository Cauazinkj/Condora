# Spec Delta

## MODIFIED Requirements

### Requirement: Admin tenant bypass

Users with `tipo=admin` SHALL bypass tenant filters and MAY access data across all condominiums. Every admin action that reads or modifies tenant data SHALL be recorded in an audit log with actor, action, target condominium and timestamp, without PII (D-16).

#### Scenario: Admin lists all moradores

- **GIVEN** an authenticated admin
- **WHEN** `GET /api/v1/moradores` is called
- **THEN** the response SHALL include moradores from all condominiums

#### Scenario: Admin action audited

- **GIVEN** an authenticated admin
- **WHEN** the admin modifies a morador of condominium A
- **THEN** an audit entry SHALL be recorded with the admin as actor, the action, condominium A and the timestamp
- **AND** the entry SHALL NOT contain CPF, password or tokens

### Requirement: Morador condominio resolution

When creating a morador, the system SHALL resolve `condominio_id` based on role rules.

#### Scenario: Morador created with unit

- **GIVEN** a morador or sindico with `unidade_id`
- **WHEN** `POST /api/v1/moradores` is called
- **THEN** `condominio_id` SHALL be resolved from unidade → bloco → condominio

#### Scenario: Porteiro created with condominium

- **GIVEN** a porteiro or gestor without `unidade_id`
- **WHEN** `POST /api/v1/moradores` is called
- **THEN** `condominio_id` MUST be provided in the request body

#### Scenario: Gestor or sindico creates user in own tenant

- **GIVEN** an authenticated gestor or sindico of condominium A
- **WHEN** `POST /api/v1/moradores` is called
- **THEN** the created user SHALL belong to condominium A regardless of any `condominio_id` sent in the body

#### Scenario: Admin without unit

- **GIVEN** an admin morador
- **WHEN** created via admin endpoint
- **THEN** both `unidade_id` and `condominio_id` SHALL be null

### Requirement: Cross-tenant access denial

Non-admin users SHALL NOT read or modify resources belonging to another condominium. A resource from another condominium SHALL be answered with HTTP 404, as if it did not exist. A user whose role lacks permission for a resource in their own condominium SHALL receive HTTP 403 (D-11).

#### Scenario: Sindico accesses morador from another condominium

- **GIVEN** a gestor or sindico from condominium A
- **WHEN** `GET /api/v1/moradores/{public_id}` is called for a morador from condominium B
- **THEN** the response SHALL be HTTP 404
- **AND** the response body SHALL NOT reveal that the resource exists

#### Scenario: Porteiro accesses management endpoint in own condominium

- **GIVEN** a porteiro from condominium A
- **WHEN** `GET /api/v1/moradores` is called
- **THEN** the response SHALL be HTTP 403

#### Scenario: Every id route covered

- **GIVEN** any endpoint with a resource identifier in the path
- **WHEN** it is called by a non-admin user for a resource of another condominium
- **THEN** the response SHALL be HTTP 404
