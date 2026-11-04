# Spec Delta

## MODIFIED Requirements

### Requirement: MVP scope boundaries

The MVP SHALL include auth, RBAC (`admin`, `gestor`, `sindico`, `porteiro`, `morador`), moradores CRUD, visitantes/QR with camera validation at portaria, vehicles + TAG (API and UI), backend tenant isolation, Redis session controls and role-based frontend shells.

The MVP SHALL NOT include finance, common area reservations, mobile app, push notifications, hardware integration, facial recognition, formal support mode or self-service SaaS admin, unless added via an OpenSpec change.

#### Scenario: Agent proposes out-of-scope feature

- **WHEN** an AI agent proposes financial module or hardware integration work
- **THEN** the change SHALL be treated as new scope with delta specs, not as already implemented behavior

#### Scenario: Agent works on vehicles

- **WHEN** an AI agent proposes vehicle management work
- **THEN** the change SHALL be treated as MVP scope (D-02) with its own delta specs
