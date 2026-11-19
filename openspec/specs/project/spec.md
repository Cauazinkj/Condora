# Project Specification

## Purpose

Condora é uma plataforma de gestão condominial em estágio MVP. O sistema permite cadastrar moradores, registrar visitantes, gerar QR Codes de acesso temporário e validá-los na portaria, com rastreio de logs de entrada. A visão de produto é evoluir para SaaS multi-condomínio com módulos de financeiro, reservas e integração com hardware de acesso.

## Requirements

### Requirement: MVP scope boundaries

The MVP SHALL include auth, RBAC (`admin`, `gestor`, `sindico`, `porteiro`, `morador`), moradores CRUD, visitantes/QR with camera validation at portaria, vehicles + TAG (API and UI), backend tenant isolation, Redis session controls and role-based frontend shells.

The MVP SHALL NOT include finance, common area reservations, mobile app, push notifications, hardware integration, facial recognition, formal support mode or self-service SaaS admin, unless added via an OpenSpec change.

#### Scenario: Agent proposes out-of-scope feature

- **WHEN** an AI agent proposes financial module or hardware integration work
- **THEN** the change SHALL be treated as new scope with delta specs, not as already implemented behavior

#### Scenario: Agent works on vehicles

- **WHEN** an AI agent proposes vehicle management work
- **THEN** the change SHALL be treated as MVP scope (D-02) with its own delta specs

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

### Requirement: Schema managed only by migrations

The database schema SHALL be created and evolved only by Alembic migrations, in every environment including local (D-30). The application SHALL NOT create or alter tables at startup.

#### Scenario: Empty database reaches head

- **GIVEN** an empty PostgreSQL database
- **WHEN** `alembic upgrade head` is run
- **THEN** all migrations SHALL apply without errors
- **AND** the resulting schema SHALL match the SQLAlchemy models with no pending autogenerate differences

#### Scenario: Backend startup does not touch schema

- **GIVEN** a database without the application tables
- **WHEN** the backend application starts without running migrations
- **THEN** no table SHALL be created by the application

#### Scenario: Linear migration history

- **WHEN** the migration scripts are inspected
- **THEN** there SHALL be exactly one base revision and exactly one head revision

#### Scenario: Local Docker environment migrated on start

- **GIVEN** a developer runs `docker compose up` with an empty database volume
- **WHEN** the backend container starts
- **THEN** `alembic upgrade head` SHALL run before the API server accepts requests
