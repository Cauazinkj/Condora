# Spec Delta

## MODIFIED Requirements

### Requirement: MVP scope boundaries

The MVP SHALL include authentication, RBAC with roles `admin`, `gestor`, `sindico`, `porteiro` and `morador`, moradores CRUD, visitantes/QR API, camera QR validation at portaria, vehicles + TAG (API and UI), tenant isolation backend, Redis session controls, and frontend landing/login/painel/portaria/morador with role shells.

The MVP SHALL NOT include financial module, common area reservations, mobile app, push notifications, hardware integration, facial recognition, formal support/impersonation mode, or full multi-condominium self-service admin UI unless added via an OpenSpec change.

#### Scenario: Agent proposes out-of-scope feature

- **WHEN** an AI agent proposes financial module or hardware integration work
- **THEN** the change SHALL be treated as new scope with delta specs, not as already implemented behavior

#### Scenario: Agent works on vehicles

- **WHEN** an AI agent proposes vehicle management work
- **THEN** the change SHALL be treated as MVP scope (D-02) with its own delta specs
