import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Integer, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class Condominio(Base):
    __tablename__ = "condominios"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    public_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), unique=True, index=True, default=uuid.uuid4, nullable=False
    )
    nome: Mapped[str] = mapped_column(String(200), nullable=False)
    cnpj: Mapped[str] = mapped_column(String(18), unique=True, nullable=False)
    endereco: Mapped[str] = mapped_column(String(300), nullable=False)
    cidade: Mapped[str] = mapped_column(String(100), nullable=False)
    estado: Mapped[str] = mapped_column(String(2), nullable=False)
    cep: Mapped[str] = mapped_column(String(9), nullable=False)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    blocos: Mapped[list["Bloco"]] = relationship("Bloco", back_populates="condominio", lazy="selectin")


class Bloco(Base):
    __tablename__ = "blocos"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    public_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), unique=True, index=True, default=uuid.uuid4, nullable=False
    )
    condominio_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("condominios.id"), nullable=False)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    total_andares: Mapped[int] = mapped_column(Integer, default=1)

    condominio: Mapped["Condominio"] = relationship("Condominio", back_populates="blocos")
    unidades: Mapped[list["Unidade"]] = relationship("Unidade", back_populates="bloco", lazy="selectin")


class Unidade(Base):
    __tablename__ = "unidades"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    public_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), unique=True, index=True, default=uuid.uuid4, nullable=False
    )
    bloco_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("blocos.id"), nullable=False)
    numero: Mapped[str] = mapped_column(String(20), nullable=False)
    tipo: Mapped[str] = mapped_column(String(50), default="apartamento")
    andar: Mapped[int] = mapped_column(Integer, default=0)

    bloco: Mapped["Bloco"] = relationship("Bloco", back_populates="unidades")
    moradores: Mapped[list["Morador"]] = relationship("Morador", back_populates="unidade", lazy="selectin")


class Morador(Base):
    __tablename__ = "moradores"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    public_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), unique=True, index=True, default=uuid.uuid4, nullable=False
    )
    condominio_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("condominios.id"), nullable=True, index=True
    )
    unidade_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("unidades.id"), nullable=True
    )
    nome: Mapped[str] = mapped_column(String(200), nullable=False)
    cpf: Mapped[str] = mapped_column(String(14), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    telefone: Mapped[str | None] = mapped_column(String(20))
    senha_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), default="morador")
    foto_url: Mapped[str | None] = mapped_column(String(500))
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    unidade: Mapped["Unidade | None"] = relationship("Unidade", back_populates="moradores")
    veiculos: Mapped[list["Veiculo"]] = relationship("Veiculo", back_populates="morador", lazy="selectin")
    acessos_qr_autorizados: Mapped[list["AcessoQR"]] = relationship(
        "AcessoQR", foreign_keys="AcessoQR.morador_autorizador_id", back_populates="morador_autorizador"
    )


class Veiculo(Base):
    __tablename__ = "veiculos"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    public_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), unique=True, index=True, default=uuid.uuid4, nullable=False
    )
    morador_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("moradores.id"), nullable=False)
    placa: Mapped[str] = mapped_column(String(10), unique=True, nullable=False)
    modelo: Mapped[str] = mapped_column(String(100), nullable=False)
    cor: Mapped[str] = mapped_column(String(50), nullable=False)
    tag_rfid: Mapped[str | None] = mapped_column(String(100), unique=True)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    morador: Mapped["Morador"] = relationship("Morador", back_populates="veiculos")


class Visitante(Base):
    __tablename__ = "visitantes"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    public_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), unique=True, index=True, default=uuid.uuid4, nullable=False
    )
    condominio_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("condominios.id"), nullable=True, index=True
    )
    nome: Mapped[str] = mapped_column(String(200), nullable=False)
    cpf: Mapped[str] = mapped_column(String(14), nullable=False)
    telefone: Mapped[str | None] = mapped_column(String(20))
    foto_url: Mapped[str | None] = mapped_column(String(500))
    registrado_por_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("moradores.id", ondelete="SET NULL"), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    acessos_qr: Mapped[list["AcessoQR"]] = relationship("AcessoQR", back_populates="visitante")


class AcessoQR(Base):
    __tablename__ = "acessos_qr"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    public_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), unique=True, index=True, default=uuid.uuid4, nullable=False
    )
    visitante_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("visitantes.id"), nullable=False)
    unidade_destino_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("unidades.id"), nullable=True
    )
    morador_autorizador_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("moradores.id"), nullable=False)
    token_acesso: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), unique=True, index=True, nullable=True
    )
    codigo_qr: Mapped[str | None] = mapped_column(String(500), unique=True, nullable=True)
    valido_de: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    valido_ate: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    usado: Mapped[bool] = mapped_column(Boolean, default=False)
    observacao: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    visitante: Mapped["Visitante"] = relationship("Visitante", back_populates="acessos_qr")
    unidade_destino: Mapped["Unidade"] = relationship("Unidade")
    morador_autorizador: Mapped["Morador"] = relationship("Morador", foreign_keys=[morador_autorizador_id])


class LogAcesso(Base):
    __tablename__ = "logs_acesso"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    public_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), unique=True, index=True, default=uuid.uuid4, nullable=False
    )
    condominio_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("condominios.id"), nullable=True, index=True
    )
    morador_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("moradores.id"), nullable=True)
    visitante_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("visitantes.id"), nullable=True)
    veiculo_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("veiculos.id"), nullable=True)
    tipo_acesso: Mapped[str] = mapped_column(String(20), nullable=False)   # qr_code, tag_rfid, facial, manual
    direcao: Mapped[str] = mapped_column(String(10), nullable=False)        # entrada, saida
    status: Mapped[str] = mapped_column(String(20), nullable=False)         # permitido, negado
    observacao: Mapped[str | None] = mapped_column(Text)
    data_hora: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)

    morador: Mapped["Morador | None"] = relationship("Morador")
    visitante: Mapped["Visitante | None"] = relationship("Visitante")
    veiculo: Mapped["Veiculo | None"] = relationship("Veiculo")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ator_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("moradores.id"), nullable=False)
    acao: Mapped[str] = mapped_column(String(80), nullable=False)
    condominio_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("condominios.id"), nullable=True
    )
    recurso_public_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
