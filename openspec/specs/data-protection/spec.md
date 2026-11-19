# Data Protection Specification

## Purpose

Regras de exposição de dados do Condora: quais identificadores e dados pessoais podem aparecer em respostas da API, QR codes e logs, e por quanto tempo o histórico de acessos é retido (LGPD).

## Requirements

### Requirement: No internal primary keys in the API

The API SHALL NOT expose internal database primary keys in routes or response bodies. Resources SHALL be identified externally by an opaque `public_id`, or by a purpose-specific token such as `token_acesso` (D-10).

#### Scenario: Resource referenced by public_id

- **GIVEN** an authenticated gestor
- **WHEN** `GET /api/v1/moradores` is called
- **THEN** each item SHALL carry a `public_id`
- **AND** no field SHALL contain the internal primary key of `moradores`

#### Scenario: Internal id rejected in routes

- **GIVEN** an authenticated gestor
- **WHEN** a route like `GET /api/v1/moradores/{id}` is called with an internal primary key instead of a `public_id`
- **THEN** the response SHALL be HTTP 404

### Requirement: QR codes carry only the access token

A QR code SHALL encode only the `token_acesso` string. It SHALL NOT encode CPF, names, unit, block, condominium or user identifiers.

#### Scenario: QR payload inspection

- **GIVEN** a QR code generated via `POST /api/v1/visitantes/{id}/qrcode`
- **WHEN** the QR image is decoded
- **THEN** the decoded content SHALL equal the `token_acesso` and contain no other data

### Requirement: CPF masked in listings

Listing responses and list UIs SHALL return CPF masked as `***.***.***-XX`, exposing only the last two digits (D-15).

#### Scenario: Gestor lists moradores

- **GIVEN** an authenticated gestor
- **WHEN** `GET /api/v1/moradores` is called
- **THEN** every `cpf` field SHALL be masked as `***.***.***-XX`

#### Scenario: Porteiro sees visitor after validation

- **GIVEN** an authenticated porteiro
- **WHEN** `POST /api/v1/visitantes/validar-qr` returns a visitor
- **THEN** the visitor `cpf` SHALL be masked

### Requirement: No sensitive data in application logs

Application logs SHALL NOT contain CPF, passwords, full access tokens or refresh JWTs.

#### Scenario: Failed login logged

- **GIVEN** a login attempt with an invalid password
- **WHEN** the backend logs the failure
- **THEN** the log line SHALL NOT contain the submitted password or the user's CPF

### Requirement: Access log retention

Access log entries (`logs_acesso`) SHALL be retained for 6 months and SHALL be purged after that period (D-23).

#### Scenario: Old log purged

- **GIVEN** a `logs_acesso` entry older than 6 months
- **WHEN** the retention routine runs
- **THEN** the entry SHALL be removed
- **AND** entries newer than 6 months SHALL remain untouched
