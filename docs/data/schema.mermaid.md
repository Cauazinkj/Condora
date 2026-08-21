# Diagrama ER — Condora (Mermaid)

> **Status:** DRAFT · Fase 0  
> Espelha `backend/app/models/models.py`. Para edição visual rica, use também [`schema.dbml`](./schema.dbml) no [dbdiagram.io](https://dbdiagram.io).

## Visão geral

```mermaid
erDiagram
    CONDOMINIOS ||--o{ BLOCOS : contem
    BLOCOS ||--o{ UNIDADES : contem
    UNIDADES ||--o{ MORADORES : habita
    CONDOMINIOS ||--o{ MORADORES : tenant
    CONDOMINIOS ||--o{ VISITANTES : tenant
    CONDOMINIOS ||--o{ LOGS_ACESSO : tenant
    MORADORES ||--o{ VEICULOS : possui
    MORADORES ||--o{ ACESSOS_QR : autoriza
    VISITANTES ||--o{ ACESSOS_QR : recebe
    UNIDADES ||--o{ ACESSOS_QR : destino
    MORADORES ||--o{ LOGS_ACESSO : registra
    VISITANTES ||--o{ LOGS_ACESSO : registra
    VEICULOS ||--o{ LOGS_ACESSO : registra

    CONDOMINIOS {
        uuid id PK
        string nome
        string cnpj UK
        boolean ativo
    }

    BLOCOS {
        uuid id PK
        uuid condominio_id FK
        string nome
        int total_andares
    }

    UNIDADES {
        uuid id PK
        uuid bloco_id FK
        string numero
        string tipo
        int andar
    }

    MORADORES {
        uuid id PK
        uuid condominio_id FK
        uuid unidade_id FK
        string nome
        string cpf UK
        string email UK
        string tipo
        boolean ativo
    }

    VEICULOS {
        uuid id PK
        uuid morador_id FK
        string placa UK
        string tag_rfid UK
        boolean ativo
    }

    VISITANTES {
        uuid id PK
        uuid condominio_id FK
        string nome
        string cpf
    }

    ACESSOS_QR {
        uuid id PK
        uuid visitante_id FK
        uuid unidade_destino_id FK
        uuid morador_autorizador_id FK
        uuid token_acesso UK
        boolean usado
        timestamptz valido_de
        timestamptz valido_ate
    }

    LOGS_ACESSO {
        uuid id PK
        uuid condominio_id FK
        uuid morador_id FK
        uuid visitante_id FK
        uuid veiculo_id FK
        string tipo_acesso
        string direcao
        string status
        timestamptz data_hora
    }
```

> **D-21:** `unidade_destino_id` é **opcional**. O QR libera a **entrada geral** do condomínio.

## Fluxo de dados do QR (segurança)

```mermaid
sequenceDiagram
    participant M as Morador/Gestor
    participant API as API
    participant DB as PostgreSQL
    participant P as Porteiro

    M->>API: POST gerar QR (visitante)
    API->>DB: AcessoQR + token_acesso (entrada geral)
    API-->>M: imagem QR (somente token)
    Note over M: Sem CPF/nome/IDs. Unidade destino opcional.

    P->>API: POST validar-qr { codigo: token }
    API->>DB: lookup token + uso único + janela
    API->>DB: LogAcesso (permitido|negado)
    API-->>P: valido + nome + autorizador + destino opcional
```

## Isolamento multi-tenant

```mermaid
flowchart LR
    subgraph TenantA["Condomínio A"]
        MA[Moradores A]
        VA[Visitantes A]
        LA[Logs A]
    end
    subgraph TenantB["Condomínio B"]
        MB[Moradores B]
        VB[Visitantes B]
        LB[Logs B]
    end
    SindicoA["Síndico A"] -->|filtro condominio_id| TenantA
    SindicoA -.->|negado| TenantB
    Admin["Admin"] --> TenantA
    Admin --> TenantB
```
