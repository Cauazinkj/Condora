# Project Specification

## Purpose

Condora é uma plataforma de gestão condominial em estágio MVP. O sistema permite cadastrar moradores, registrar visitantes, gerar QR Codes de acesso temporário e validá-los na portaria, com rastreio de logs de entrada. A visão de produto é evoluir para SaaS multi-condomínio com módulos de financeiro, reservas e integração com hardware de acesso.

## Requirements

### Requirement: MVP scope boundaries

The MVP SHALL include authentication, RBAC, moradores CRUD, visitantes/QR API, tenant isolation backend, Redis session controls, and frontend landing/login/dashboard/portaria with role shells.

The MVP SHALL NOT include financial module, common area reservations, mobile app, hardware integration, facial recognition, full multi-condominium admin UI, or vehicles/RFID API/UI unless added via an OpenSpec change.

#### Scenario: Agent proposes out-of-scope feature

- **WHEN** an AI agent proposes vehicle management or financial module work
- **THEN** the change SHALL be treated as new scope with delta specs, not as already implemented behavior

### Requirement: Monorepo structure

The system SHALL be organized as a monorepo with separate `backend/` (FastAPI) and `frontend/` (Next.js) applications orchestrated by Docker Compose.

#### Scenario: Local development with Docker

- **WHEN** a developer runs `docker-compose up --build`
- **THEN** PostgreSQL, Redis, backend and frontend SHALL start and be reachable at their documented ports

### Requirement: API documentation

The backend SHALL expose interactive API documentation at `/docs` (Swagger) and `/redoc`.

#### Scenario: Developer inspects endpoints

- **WHEN** a developer opens `http://localhost:8001/docs`
- **THEN** all `/api/v1` endpoints SHALL be listed with request/response schemas

### Requirement: Health check

The backend SHALL expose `GET /health` returning status and application version for container orchestration.

#### Scenario: Docker health probe

- **WHEN** the backend container performs a health check
- **THEN** `GET /health` SHALL return HTTP 200 with `{"status": "ok", "version": "..."}`

### Requirement: Domain model foundation

The system SHALL model condominiums as a hierarchy: Condominio → Bloco → Unidade → Morador, with additional entities for Visitante, AcessoQR, Veiculo and LogAcesso.

#### Scenario: Morador linked to unit

- **WHEN** a morador or sindico is created
- **THEN** the morador SHALL have a `unidade_id` and the system SHALL resolve `condominio_id` from the unit's block