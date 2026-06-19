# Condomínios, Blocos e Unidades Specification

## Purpose

Bootstrap and management of the tenant hierarchy: `Condominio` → `Bloco` → `Unidade`. Enables admin onboarding of new condominiums and provides units for morador registration.

## Requirements

### Requirement: Admin creates condominium with first unit

The system SHALL allow an admin to register a condominium together with an initial block and apartment unit in a single operation.

#### Scenario: Onboard new tenant

- **GIVEN** an authenticated admin and no duplicate CNPJ
- **WHEN** `POST /api/v1/condominios/onboard` is called with condominium, block and unit data
- **THEN** the response SHALL return HTTP 201 with created condominium, block and unit identifiers

### Requirement: Admin lists condominiums

The system SHALL allow an admin to list all condominiums.

#### Scenario: List condominiums

- **GIVEN** an authenticated admin
- **WHEN** `GET /api/v1/condominios` is called
- **THEN** the response SHALL include all active condominiums

### Requirement: Admin adds apartment unit to block

The system SHALL allow an admin to add an apartment unit to an existing block.

#### Scenario: Create unit in block

- **GIVEN** an authenticated admin and an existing block
- **WHEN** `POST /api/v1/blocos/{bloco_id}/unidades` is called with unit number and floor
- **THEN** a unit with `tipo=apartamento` SHALL be created unless the same number exists in that block

### Requirement: Units available for resident registration

The system SHALL expose a list of units for use when registering moradores.

#### Scenario: List units for dropdown

- **GIVEN** an authenticated admin or sindico
- **WHEN** `GET /api/v1/unidades` is called
- **THEN** the response SHALL include unit id, number, block name and condominium name
