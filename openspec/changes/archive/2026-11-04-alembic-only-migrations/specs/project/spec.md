# Spec Delta

## ADDED Requirements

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
