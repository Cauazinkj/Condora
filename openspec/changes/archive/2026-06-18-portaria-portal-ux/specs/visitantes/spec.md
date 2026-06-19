# Visitantes Specification (Delta)

## MODIFIED Requirements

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

## REMOVED Requirements

### Requirement: Frontend portaria page

**Reason:** Replaced by portaria portal with dedicated routes (`/portaria`, `/portaria/validar`, `/portaria/acessos`) defined in the `portaria` capability.

**Migration:** Redirect legacy single-page flow to `/portaria/validar`; update frontend spec table accordingly.
