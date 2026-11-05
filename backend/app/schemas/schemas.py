
import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, field_validator
import re

from app.core.roles import TIPOS_VALIDOS


def _validar_tipo(v: str) -> str:
    if v not in TIPOS_VALIDOS:
        raise ValueError("Tipo inválido")
    return v


# ─────────────────────────── AUTH ────────────────────────────

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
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
        return _validar_tipo(v)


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
        cpf = re.sub(r"[^0-9]", "", v)
        if len(cpf) != 11:
            raise ValueError("CPF deve ter 11 dígitos")
        return cpf


class MoradorCreate(MoradorBase):
    unidade_public_id: Optional[uuid.UUID] = None
    condominio_public_id: Optional[uuid.UUID] = None
    password: str

    @field_validator("tipo")
    @classmethod
    def validar_tipo(cls, v: str) -> str:
        return _validar_tipo(v)

    @field_validator("unidade_public_id", "condominio_public_id", mode="before")
    @classmethod
    def vazio_para_none(cls, v: object) -> object:
        if v == "":
            return None
        return v


class MoradorUpdate(BaseModel):
    nome: Optional[str] = None
    telefone: Optional[str] = None
    foto_url: Optional[str] = None


class MoradorResponse(MoradorBase):
    public_id: uuid.UUID
    unidade_public_id: Optional[uuid.UUID] = None
    condominio_public_id: Optional[uuid.UUID] = None
    foto_url: Optional[str] = None
    ativo: bool
    created_at: datetime


# ─────────────────────────── VISITANTE ────────────────────────

class VisitanteBase(BaseModel):
    nome: str
    cpf: str
    telefone: Optional[str] = None

    @field_validator("cpf")
    @classmethod
    def validar_cpf(cls, v: str) -> str:
        cpf = re.sub(r"[^0-9]", "", v)
        if len(cpf) != 11:
            raise ValueError("CPF deve ter 11 dígitos")
        return cpf


class VisitanteCreate(VisitanteBase):
    pass


class VisitanteResponse(VisitanteBase):
    public_id: uuid.UUID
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
    visitante_public_id: uuid.UUID
    unidade_destino_public_id: Optional[uuid.UUID] = None
    valido_de: datetime
    valido_ate: datetime
    observacao: Optional[str] = None


class AcessoQRResponse(BaseModel):
    public_id: uuid.UUID
    token_acesso: uuid.UUID
    imagem_qr_base64: str
    valido_de: datetime
    valido_ate: datetime
    usado: bool
    visitante: VisitanteResponse


class ValidarQRVisitanteBrief(BaseModel):
    public_id: uuid.UUID
    nome: str
    cpf: Optional[str] = None


class ValidarQRUnidadeBrief(BaseModel):
    numero: str
    bloco: str


class ValidarQRResponse(BaseModel):
    valido: bool
    motivo: Optional[str] = None
    visitante: Optional[ValidarQRVisitanteBrief] = None
    unidade: Optional[ValidarQRUnidadeBrief] = None
    visitante_public_id: Optional[uuid.UUID] = None
    unidade_destino_public_id: Optional[uuid.UUID] = None


# ─────────────────────────── LOG ACESSO ───────────────────────

class LogAcessoResponse(BaseModel):
    id: uuid.UUID
    tipo_acesso: str
    direcao: str
    status: str
    observacao: Optional[str] = None
    data_hora: datetime
    visitante_id: Optional[uuid.UUID] = None
    morador: Optional[MoradorResponse] = None
    visitante: Optional[VisitanteResponse] = None

    model_config = {"from_attributes": True}


class PortariaResumoResponse(BaseModel):
    permitidos_hoje: int
    negados_hoje: int


class PortariaAcessoRecente(BaseModel):
    id: uuid.UUID
    data_hora: datetime
    status: str
    observacao: Optional[str] = None
    visitante_nome: Optional[str] = None
    tipo_acesso: str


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


class BlocoCreate(BaseModel):
    nome: str
    total_andares: int = 1


class BlocoResponse(BaseModel):
    id: uuid.UUID
    condominio_id: uuid.UUID
    nome: str
    total_andares: int

    model_config = {"from_attributes": True}


class UnidadeCreate(BaseModel):
    numero: str
    tipo: str = "apartamento"
    andar: int = 0


class UnidadeResponse(BaseModel):
    id: uuid.UUID
    bloco_id: uuid.UUID
    numero: str
    tipo: str
    andar: int

    model_config = {"from_attributes": True}


class UnidadeBrief(BaseModel):
    id: uuid.UUID
    numero: str
    andar: int
    tipo: str

    model_config = {"from_attributes": True}


class BlocoWithUnidadesResponse(BlocoResponse):
    unidades: list[UnidadeBrief] = []


class UnidadeListItem(BaseModel):
    id: uuid.UUID
    numero: str
    andar: int
    tipo: str
    bloco_id: uuid.UUID
    bloco_nome: str
    condominio_id: uuid.UUID
    condominio_nome: str


class CondominioOnboardRequest(BaseModel):
    condominio: CondominioCreate
    bloco_nome: str = "Bloco A"
    bloco_andares: int = 1
    unidade_numero: str
    unidade_andar: int = 1
    unidade_tipo: str = "apartamento"


class CondominioOnboardResponse(BaseModel):
    condominio: CondominioResponse
    bloco: BlocoResponse
    unidade: UnidadeResponse


# ─────────────────────────── PAGINAÇÃO ────────────────────────

class PaginatedResponse(BaseModel):
    total: int
    page: int
    per_page: int
    items: list
