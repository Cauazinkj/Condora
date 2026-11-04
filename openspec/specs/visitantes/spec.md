# Visitantes & Access QR Specification

## Purpose

Visitor registration and temporary QR Code access control. Moradores/síndicos authorize visits; porteiros validate QR codes at the entrance. All validations SHALL produce access logs.

## Requirements

### Requirement: Register visitante

The system SHALL expose `POST /api/v1/visitantes` for authenticated admin, gestor, sindico, porteiro and morador users to register visitors. The visitor CPF SHALL be mandatory and validated (D-14, D-22).

#### Scenario: Register visitor

- **GIVEN** an authenticated gestor
- **WHEN** a valid `VisitanteCreate` payload with `nome` and `cpf` is sent
- **THEN** a visitante SHALL be created with HTTP 201
- **AND** `condominio_id` SHALL match the creator's condominium

#### Scenario: Porteiro registers visitor

- **GIVEN** an authenticated porteiro
- **WHEN** a valid `VisitanteCreate` payload is sent
- **THEN** a visitante SHALL be created with HTTP 201 in the porteiro's condominium

#### Scenario: Missing or invalid CPF

- **GIVEN** an authenticated user allowed to register visitors
- **WHEN** `POST /api/v1/visitantes` is sent without `cpf` or with a CPF that does not have 11 digits
- **THEN** the response SHALL be HTTP 422

### Requirement: List visitantes

The system SHALL expose `GET /api/v1/visitantes` returning visitors scoped to the user's condominium (admin sees all). A morador SHALL only see visitors they registered or authorized.

#### Scenario: Sindico lists visitors

- **GIVEN** an authenticated gestor or sindico from condominium A
- **WHEN** `GET /api/v1/visitantes` is called
- **THEN** only visitantes with `condominio_id` of A SHALL be returned

#### Scenario: Morador lists own visitors

- **GIVEN** an authenticated morador
- **WHEN** `GET /api/v1/visitantes` is called
- **THEN** only visitantes registered or authorized by that morador SHALL be returned

### Requirement: Generate QR access

The system SHALL expose `POST /api/v1/visitantes/{id}/qrcode` restricted to morador, gestor, sindico and admin roles. The QR SHALL grant access to the condominium's general entrance; a destination unit is optional (D-21). The QR SHALL be single use (D-12) and its validity window SHALL NOT exceed 24 hours (D-13).

#### Scenario: Morador authorizes visit

- **GIVEN** an authenticated morador
- **WHEN** `POST /api/v1/visitantes/{id}/qrcode` is sent with a validity window of up to 24 hours
- **THEN** an `AcessoQR` record SHALL be created with a unique, unguessable `token_acesso`
- **AND** the authenticated user SHALL be recorded as the authorizer
- **AND** the QR image SHALL encode only the `token_acesso` string
- **AND** the response SHALL include `token_acesso`, QR image data and validity window

#### Scenario: QR without destination unit

- **GIVEN** an authenticated morador
- **WHEN** `POST /api/v1/visitantes/{id}/qrcode` is sent without `unidade_destino`
- **THEN** the QR SHALL be created with HTTP 201

#### Scenario: User without unit tries to authorize

- **GIVEN** an authenticated gestor without `unidade_id`
- **WHEN** `POST /api/v1/visitantes/{id}/qrcode` is called
- **THEN** the QR SHALL be created with HTTP 201, since access is to the condominium and not to a unit

#### Scenario: Validity window above 24 hours

- **GIVEN** an authenticated morador
- **WHEN** `POST /api/v1/visitantes/{id}/qrcode` is sent with `valido_ate` more than 24 hours after `valido_de`
- **THEN** the response SHALL be HTTP 422

#### Scenario: Porteiro cannot generate QR

- **GIVEN** an authenticated porteiro
- **WHEN** `POST /api/v1/visitantes/{id}/qrcode` is called
- **THEN** the response SHALL be HTTP 403

### Requirement: Validate QR at portaria

The system SHALL expose `POST /api/v1/visitantes/validar-qr` restricted to porteiro role.

#### Scenario: Valid QR code

- **GIVEN** an authenticated porteiro
- **AND** a QR token of the porteiro's condominium that is valid, not expired and not yet used
- **WHEN** `POST /api/v1/visitantes/validar-qr` is sent with `{ "codigo": "<token_acesso>" }`
- **THEN** the response SHALL indicate `valido: true`
- **AND** include the visitor name, and the destination unit only when one was informed
- **AND** the QR SHALL be marked as used
- **AND** a `LogAcesso` with `status=permitido` SHALL be recorded with the porteiro's `condominio_id`

#### Scenario: Expired or used QR code

- **GIVEN** an expired or already used QR token
- **WHEN** validation is attempted
- **THEN** the response SHALL indicate `valido: false` with a reason
- **AND** a `LogAcesso` with `status=negado` SHALL be recorded

#### Scenario: QR from another condominium

- **GIVEN** a porteiro from condominium A
- **WHEN** validation is attempted with a token issued in condominium B
- **THEN** the response SHALL indicate `valido: false` without revealing data from condominium B

### Requirement: QR code generation service

The `QRCodeService` SHALL generate QR images encoding the access token and validate lookups by `token_acesso`.

#### Scenario: QR image encodes token

- **GIVEN** a newly created access with `token_acesso`
- **WHEN** `QRCodeService.gerar_imagem_qr(token_acesso)` is called
- **THEN** a non-empty base64 PNG string SHALL be returned encoding that token

#### Scenario: Validation looks up by token

- **GIVEN** a submitted code matching an existing `token_acesso`
- **WHEN** `QRCodeService.validar_qr` is called
- **THEN** the access record SHALL be found and validated by business rules

### Requirement: Frontend visitors management

The frontend SHALL provide UI to list visitantes, register new visitors, and generate QR codes.

#### Scenario: Sindico manages visitors

- **GIVEN** an authenticated gestor or sindico on `/visitantes`
- **WHEN** the page loads
- **THEN** the user SHALL be able to register visitantes and generate QR codes via `visitorsService`

#### Scenario: Morador manages visitors

- **GIVEN** an authenticated morador on `/minha-unidade/visitantes`
- **WHEN** the page loads
- **THEN** the user SHALL be able to register visitantes and generate QR codes via `visitorsService`, with destination unit optional
