# Delta for Tenancy

## ADDED Requirements

### Requirement: LogAcesso ORM alignment

The SQLAlchemy model `LogAcesso` SHALL declare `condominio_id` as a nullable UUID foreign key to `condominios.id`, consistent with migration `002` and the `logs_acesso` table schema.

#### Scenario: ORM accepts condominio_id on insert

- **GIVEN** the `LogAcesso` model is updated
- **WHEN** application code instantiates `LogAcesso(condominio_id=<uuid>, ...)`
- **THEN** SQLAlchemy SHALL accept the field without `TypeError`
- **AND** the value SHALL be persisted to `logs_acesso.condominio_id`

#### Scenario: Model matches migration 002

- **GIVEN** migration `002_add_condominio_id_tenant_isolation` is applied
- **WHEN** the ORM metadata is compared to the database schema
- **THEN** `LogAcesso.condominio_id` SHALL exist with FK to `condominios.id` and an index

## MODIFIED Requirements

### Requirement: Access log tenant attribution

Log entries created during QR validation SHALL record the porteiro's `condominio_id` via the `LogAcesso` ORM model without runtime errors.

#### Scenario: Porteiro validates QR

- **GIVEN** a porteiro from condominium A
- **WHEN** `POST /api/v1/visitantes/validar-qr` is called
- **THEN** a `LogAcesso` record SHALL be created with `condominio_id` of condominium A
- **AND** the HTTP response SHALL return the validation result successfully
