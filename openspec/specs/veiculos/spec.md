# Veículos

## Purpose

Cadastro de veículo com placa e TAG, preso ao morador do condomínio, com leitura por papel (D-02).

## Requirements

### Requirement: Vehicle tied to a resident

The system SHALL expose vehicle create, list, read, update and soft delete at `/api/v1/veiculos`. A vehicle SHALL belong to a morador. Placa SHALL be required and unique. `tag_rfid` SHALL be unique when present, and an empty tag SHALL be stored as null. The API SHALL identify the vehicle and its owner by `public_id`.

#### Scenario: Gestor registers a vehicle in the condominium

- **GIVEN** an authenticated gestor of condominium A and a morador of condominium A
- **WHEN** `POST /api/v1/veiculos` is sent with `morador_public_id`, placa, modelo and cor
- **THEN** the response SHALL be HTTP 201
- **AND** the body SHALL include `public_id`, `morador_public_id`, placa, modelo, cor and `ativo=true`
- **AND** the body SHALL NOT include `id` or `morador_id`

#### Scenario: Owner in another condominium

- **GIVEN** an authenticated gestor of condominium A
- **WHEN** `POST /api/v1/veiculos` names a morador of condominium B
- **THEN** the response SHALL be HTTP 404 with the same body as an unknown `morador_public_id`

#### Scenario: Duplicate plate or tag

- **GIVEN** a vehicle already stored with a placa or a tag
- **WHEN** another vehicle is created with that same placa or tag
- **THEN** the response SHALL be HTTP 409

#### Scenario: Empty tag

- **GIVEN** an authenticated gestor
- **WHEN** two vehicles are created without a tag
- **THEN** both responses SHALL be HTTP 201

### Requirement: Listing follows the role

`GET /api/v1/veiculos` SHALL return active vehicles visible to the caller. Admin SHALL see every condominium. Gestor, sindico and porteiro SHALL see only vehicles whose owner belongs to their condominium. Morador SHALL see only vehicles they own.

#### Scenario: Gestor does not see another condominium

- **GIVEN** a vehicle owned by a morador of condominium B
- **WHEN** a gestor of condominium A calls `GET /api/v1/veiculos`
- **THEN** that vehicle SHALL NOT be in the response

#### Scenario: Morador sees only their own

- **GIVEN** two vehicles in the same condominium, owned by different moradores
- **WHEN** one of those moradores calls `GET /api/v1/veiculos`
- **THEN** the response SHALL include only that morador's vehicle

#### Scenario: Porteiro without a condominium

- **GIVEN** an authenticated porteiro with no `condominio_id`
- **WHEN** `GET /api/v1/veiculos` is called
- **THEN** the response SHALL be HTTP 403

### Requirement: Read, update and soft delete

`GET`, `PATCH` and `DELETE /api/v1/veiculos/{public_id}` SHALL use the vehicle `public_id`. A resource in another condominium SHALL return HTTP 404 with the same body as an unknown id. A morador SHALL update and deactivate only their own vehicle. A porteiro SHALL NOT create, update or deactivate. `DELETE` SHALL set `ativo=false` and the default list SHALL omit that vehicle.

#### Scenario: Same 404 for another condominium and a missing id

- **GIVEN** an authenticated gestor of condominium A
- **WHEN** the gestor reads a vehicle of condominium B and reads a random UUID
- **THEN** both responses SHALL be HTTP 404 with the same body

#### Scenario: Internal primary key is not a route id

- **GIVEN** an authenticated gestor
- **WHEN** `GET /api/v1/veiculos/{id}` is called with the vehicle's internal primary key
- **THEN** the response SHALL be HTTP 404 with the same body as an unknown id

#### Scenario: Morador cannot edit a neighbor

- **GIVEN** two moradores of the same condominium
- **WHEN** one calls `PATCH /api/v1/veiculos/{public_id}` on the other's vehicle
- **THEN** the response SHALL be HTTP 403

#### Scenario: Porteiro cannot write

- **GIVEN** an authenticated porteiro
- **WHEN** the porteiro calls `POST`, `PATCH` or `DELETE /api/v1/veiculos`
- **THEN** the response SHALL be HTTP 403

#### Scenario: Deactivate hides the vehicle

- **GIVEN** an active vehicle of the gestor condominium
- **WHEN** `DELETE /api/v1/veiculos/{public_id}` succeeds
- **THEN** a later `GET /api/v1/veiculos` SHALL NOT include that vehicle

### Requirement: Admin vehicle actions are audited

Every admin read or write of vehicles SHALL record one `audit_logs` row with actor, action, the owner's condominium and the vehicle `public_id`, and SHALL NOT store placa or tag. Listing every condominium SHALL record a null condominium. A gestor doing the same operation SHALL NOT record a row.

#### Scenario: Admin update is audited

- **GIVEN** an authenticated admin
- **WHEN** the admin updates a vehicle
- **THEN** one audit row SHALL name that admin, the action, the owner's condominium and the vehicle `public_id`
- **AND** those columns SHALL NOT contain the placa or the tag

### Requirement: Management vehicles page

The `/veiculos` page SHALL list vehicles for an authenticated gestor, sindico or admin and SHALL create, edit and deactivate them through `/api/v1/veiculos`. The list SHALL show placa, modelo, cor, tag, owner name and unit when the owner has one. Creating a vehicle SHALL invalidate the list.

#### Scenario: Gestor opens the page

- **GIVEN** an authenticated gestor on `/veiculos`
- **WHEN** the page loads
- **THEN** the UI SHALL fetch `GET /api/v1/veiculos`

#### Scenario: Create refreshes the list

- **GIVEN** the vehicles list is cached
- **WHEN** a vehicle is created successfully
- **THEN** the `["veiculos"]` query SHALL be invalidated and refetched
