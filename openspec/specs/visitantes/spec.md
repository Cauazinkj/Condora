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
- **THEN** an `AcessoQR` record SHALL be created with a unique `codigo_qr`
- **AND** the response SHALL include QR data (`AcessoQRResponse`)

#### Scenario: User without unit tries to authorize

- **GIVEN** a morador without `unidade_id`
- **WHEN** `POST /api/v1/visitantes/{id}/qrcode` is called
- **THEN** the response SHALL be HTTP 400

### Requirement: Validate QR at portaria

The system SHALL expose `POST /api/v1/visitantes/validar-qr` restricted to porteiro role.

#### Scenario: Valid QR code

- **GIVEN** an authenticated porteiro
- **AND** a QR code that is valid, not expired and not yet used
- **WHEN** `POST /api/v1/visitantes/validar-qr` is sent with `{ "codigo": "<token>" }`
- **THEN** the response SHALL indicate `valido: true`
- **AND** a `LogAcesso` with `status=permitido` SHALL be recorded

#### Scenario: Expired or used QR code

- **GIVEN** an expired or already used QR code
- **WHEN** validation is attempted
- **THEN** the response SHALL indicate `valido: false` with a reason
- **AND** a `LogAcesso` with `status=negado` SHALL be recorded

### Requirement: QR code generation service

The `QRCodeService` SHALL generate QR images as base64-encoded PNG strings from access tokens.

#### Scenario: QR image generation

- **GIVEN** a valid access token string
- **WHEN** `QRCodeService.gerar_imagem_qr(token)` is called
- **THEN** a non-empty base64 string SHALL be returned

### Requirement: Frontend portaria page

The frontend `/portaria` page SHALL allow porteiros to paste or scan QR codes and display validation results.

#### Scenario: Porteiro validates from UI

- **GIVEN** an authenticated porteiro on `/portaria`
- **WHEN** the user submits a QR code
- **THEN** the UI SHALL call `POST /api/v1/visitantes/validar-qr`
- **AND** display success or failure with the returned reason

### Requirement: Frontend visitors page (pending)

The frontend `/visitors` page SHALL provide UI to list visitantes and generate QR codes. This behavior is NOT YET implemented in the current codebase.

#### Scenario: Future visitors management UI

- **GIVEN** an authenticated sindico on `/visitors`
- **WHEN** the page is fully implemented
- **THEN** the user SHALL be able to register visitantes and generate QR codes via `visitorsService`
