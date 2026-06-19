# Visitantes & Access QR Specification

## Purpose

Visitor registration and temporary QR Code access control. Moradores/síndicos authorize visits; porteiros validate QR codes at the entrance. All validations SHALL produce access logs.

## Requirements

### Requirement: Register visitante

The system SHALL expose `POST /api/v1/visitantes` for authenticated users to register visitors.

#### Scenario: Register visitor

- **GIVEN** an authenticated sindico
- **WHEN** a valid `VisitanteCreate` payload is sent
- **THEN** a visitante SHALL be created with HTTP 201
- **AND** `condominio_id` SHALL match the creator's condominium

### Requirement: List visitantes

The system SHALL expose `GET /api/v1/visitantes` returning visitors scoped to the user's condominium (admin sees all).

#### Scenario: Sindico lists visitors

- **GIVEN** an authenticated sindico from condominium A
- **WHEN** `GET /api/v1/visitantes` is called
- **THEN** only visitantes with `condominio_id` of A SHALL be returned

### Requirement: Generate QR access

The system SHALL expose `POST /api/v1/visitantes/{id}/qrcode` restricted to morador and sindico roles.

#### Scenario: Morador authorizes visit

- **GIVEN** an authenticated morador with a linked `unidade_id`
- **WHEN** `POST /api/v1/visitantes/{id}/qrcode` is sent with valid `AcessoQRCreate` data
- **THEN** an `AcessoQR` record SHALL be created with a unique `token_acesso` (UUID)
- **AND** the QR image SHALL encode the `token_acesso` string
- **AND** the response SHALL include `token_acesso`, QR image data and validity window

#### Scenario: User without unit tries to authorize

- **GIVEN** a morador without `unidade_id`
- **WHEN** `POST /api/v1/visitantes/{id}/qrcode` is called
- **THEN** the response SHALL be HTTP 400

### Requirement: Validate QR at portaria

The system SHALL expose `POST /api/v1/visitantes/validar-qr` restricted to porteiro role.

#### Scenario: Valid QR code

- **GIVEN** an authenticated porteiro
- **AND** a QR token that is valid, not expired and not yet used
- **WHEN** `POST /api/v1/visitantes/validar-qr` is sent with `{ "codigo": "<token_acesso>" }`
- **THEN** the response SHALL indicate `valido: true`
- **AND** include visitor name and destination unit information
- **AND** a `LogAcesso` with `status=permitido` SHALL be recorded with the porteiro's `condominio_id`

#### Scenario: Expired or used QR code

- **GIVEN** an expired or already used QR token
- **WHEN** validation is attempted
- **THEN** the response SHALL indicate `valido: false` with a reason
- **AND** a `LogAcesso` with `status=negado` SHALL be recorded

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

- **GIVEN** an authenticated sindico on `/visitors`
- **WHEN** the page loads
- **THEN** the user SHALL be able to register visitantes and generate QR codes via `visitorsService`

#### Scenario: Morador manages visitors

- **GIVEN** an authenticated morador on `/minha-unidade/visitantes`
- **WHEN** the page loads
- **THEN** the user SHALL be able to register visitantes and generate QR codes for their unit via `visitorsService`

### Requirement: QR camera scanning at portaria (pending)

The frontend `/portaria/validar` page SHALL support camera-based QR scanning in addition to manual token paste. **This behavior is NOT YET implemented** — validation currently works by pasting the `token_acesso` UUID or via USB keyboard-wedge scanners.

#### Scenario: Future camera scan

- **GIVEN** an authenticated porteiro on `/portaria/validar`
- **WHEN** the user activates the camera scanner
- **THEN** the UI SHALL decode the QR image and submit the embedded `token_acesso` for validation
