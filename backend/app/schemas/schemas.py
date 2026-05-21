
import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, field_validator
import re


# ─────────────────────────── AUTH ────────────────────────────

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    """Retornado no login — tokens ficam em cookies HttpOnly."""
    tipo: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class AdminSetupRequest(BaseModel):
    nome: str
    email: EmailStr
    password: str
    setup_key: str


class TipoUpdateRequest(BaseModel):
    tipo: str

    @field_validator("tipo")
    @classmethod
    def validar_tipo(cls, v: str) -> str:
        if v not in ("admin", "sindico", "porteiro", "morador"):
            raise ValueError("Tipo inválido")
        return v


# ─────────────────────────── MORADOR ──────────────────────────

class MoradorBase(BaseModel):
    nome: str
    cpf: str
    email: EmailStr
    telefone: Optional[str] = None
    tipo: str = "morador"

    @field_validator("cpf")
    @classmethod
    def validar_cpf(cls, v: str) -> str:
        # Remove formatação e valida tamanho
        cpf = re.sub(r"[^0-9]", "", v)
        if len(cpf) != 11:
            raise ValueError("CPF deve ter 11 dígitos")
        return cpf


class MoradorCreate(MoradorBase):
    unidade_id: Optional[uuid.UUID] = None
    password: str  # Senha em texto puro - será hasheada no service


class MoradorUpdate(BaseModel):
    nome: Optional[str] = None
    telefone: Optional[str] = None
    foto_url: Optional[str] = None


class MoradorResponse(MoradorBase):
    id: uuid.UUID
    unidade_id: Optional[uuid.UUID] = None
    foto_url: Optional[str] = None
    ativo: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────── VISITANTE ────────────────────────

class VisitanteBase(BaseModel):
    nome: str
    cpf: Optional[str] = None
    telefone: Optional[str] = None


class VisitanteCreate(VisitanteBase):
    pass


class VisitanteResponse(VisitanteBase):
    id: uuid.UUID
    foto_url: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────── VEÍCULO ──────────────────────────

class VeiculoBase(BaseModel):
    placa: str
    modelo: str
    cor: str
    tag_rfid: Optional[str] = None

    @field_validator("placa")
    @classmethod
    def formatar_placa(cls, v: str) -> str:
        return v.upper().strip()


class VeiculoCreate(VeiculoBase):
    morador_id: uuid.UUID


class VeiculoResponse(VeiculoBase):
    id: uuid.UUID
    morador_id: uuid.UUID
    ativo: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────── QR CODE ──────────────────────────

class AcessoQRCreate(BaseModel):
    visitante_id: uuid.UUID
    unidade_destino_id: uuid.UUID
    valido_de: datetime
    valido_ate: datetime
    observacao: Optional[str] = None


class AcessoQRResponse(BaseModel):
    id: uuid.UUID
    codigo_qr: str       
    valido_de: datetime
    valido_ate: datetime
    usado: bool
    visitante: VisitanteResponse

    model_config = {"from_attributes": True}


# ─────────────────────────── LOG ACESSO ───────────────────────

class LogAcessoResponse(BaseModel):
    id: uuid.UUID
    tipo_acesso: str
    direcao: str
    status: str
    observacao: Optional[str] = None
    data_hora: datetime
    morador: Optional[MoradorResponse] = None
    visitante: Optional[VisitanteResponse] = None

    model_config = {"from_attributes": True}


# ─────────────────────────── CONDOMÍNIO ───────────────────────

class CondominioBase(BaseModel):
    nome: str
    cnpj: str
    endereco: str
    cidade: str
    estado: str
    cep: str


class CondominioCreate(CondominioBase):
    pass


class CondominioResponse(CondominioBase):
    id: uuid.UUID
    ativo: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────── PAGINAÇÃO ────────────────────────

class PaginatedResponse(BaseModel):
    """Schema genérico de paginação para listagens."""
    total: int
    page: int
    per_page: int
    items: list
