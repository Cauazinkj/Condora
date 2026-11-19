import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_roles
from app.core.identidade import por_public_id
from app.core.roles import TIPOS_GESTAO
from app.db.database import get_db
from app.models.models import Bloco, Morador, Unidade, Veiculo
from app.schemas.schemas import VeiculoCreate, VeiculoResponse, VeiculoUpdate
from app.services.audit_service import registrar_acao_admin

router = APIRouter(prefix="/veiculos", tags=["Veículos"])

NAO_ENCONTRADO = "Veículo não encontrado"
DONO_NAO_ENCONTRADO = "Morador não encontrado"
SEM_CONDOMINIO = "Usuário sem condomínio vinculado"

require_escrever_veiculo = require_roles("admin", *TIPOS_GESTAO, "morador")


def _sem_condominio(usuario: Morador) -> None:
    if usuario.tipo not in ("admin", "morador") and usuario.condominio_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=SEM_CONDOMINIO)


def _negar_se_nao_e_o_dono(usuario: Morador, dono: Morador, detalhe_ausente: str) -> None:
    if usuario.tipo == "admin":
        return
    if usuario.tipo == "morador":
        if dono.id == usuario.id:
            return
        if usuario.condominio_id is not None and dono.condominio_id == usuario.condominio_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sem permissão para este recurso")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detalhe_ausente)
    if usuario.condominio_id is None or dono.condominio_id != usuario.condominio_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detalhe_ausente)


async def _resolver_dono(db: AsyncSession, usuario: Morador, morador_public_id: uuid.UUID) -> Morador:
    dono = await por_public_id(db, Morador, morador_public_id)
    if dono is None or not dono.ativo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=DONO_NAO_ENCONTRADO)
    _negar_se_nao_e_o_dono(usuario, dono, DONO_NAO_ENCONTRADO)
    return dono


async def _garantir_unico(
    db: AsyncSession,
    placa: str,
    tag: str | None,
    ignorar: uuid.UUID | None = None,
) -> None:
    placa_q = select(Veiculo).where(Veiculo.placa == placa)
    if ignorar is not None:
        placa_q = placa_q.where(Veiculo.id != ignorar)
    if (await db.execute(placa_q)).scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Placa já cadastrada")
    if not tag:
        return
    tag_q = select(Veiculo).where(Veiculo.tag_rfid == tag)
    if ignorar is not None:
        tag_q = tag_q.where(Veiculo.id != ignorar)
    if (await db.execute(tag_q)).scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="TAG já cadastrada")


async def resposta_veiculo(db: AsyncSession, veiculo: Veiculo) -> VeiculoResponse:
    dono = await db.get(Morador, veiculo.morador_id)
    if dono is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NAO_ENCONTRADO)
    resumo = None
    if dono is not None and dono.unidade_id is not None:
        unidade = await db.get(Unidade, dono.unidade_id)
        bloco = await db.get(Bloco, unidade.bloco_id) if unidade is not None else None
        if unidade is not None and bloco is not None:
            resumo = f"{bloco.nome} · Apt {unidade.numero}"
    return VeiculoResponse(
        public_id=veiculo.public_id,
        morador_public_id=dono.public_id,
        morador_nome=dono.nome,
        unidade_resumo=resumo,
        placa=veiculo.placa,
        modelo=veiculo.modelo,
        cor=veiculo.cor,
        tag_rfid=veiculo.tag_rfid,
        ativo=veiculo.ativo,
        created_at=veiculo.created_at,
    )


async def _buscar_ou_404(db: AsyncSession, public_id: uuid.UUID) -> Veiculo:
    veiculo = await por_public_id(db, Veiculo, public_id)
    if veiculo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NAO_ENCONTRADO)
    return veiculo


@router.get("", response_model=list[VeiculoResponse])
async def listar_veiculos(
    db: AsyncSession = Depends(get_db),
    usuario: Morador = Depends(get_current_user),
):
    _sem_condominio(usuario)
    consulta = select(Veiculo).join(Morador, Veiculo.morador_id == Morador.id).where(Veiculo.ativo.is_(True))
    if usuario.tipo == "morador":
        consulta = consulta.where(Veiculo.morador_id == usuario.id)
    elif usuario.tipo != "admin":
        consulta = consulta.where(Morador.condominio_id == usuario.condominio_id)
    veiculos = (await db.execute(consulta.order_by(Veiculo.created_at.desc()))).scalars().all()
    await registrar_acao_admin(
        db,
        usuario,
        "veiculo.listar",
        condominio_id=None if usuario.tipo == "admin" else usuario.condominio_id,
    )
    return [await resposta_veiculo(db, veiculo) for veiculo in veiculos]


@router.get("/{public_id}", response_model=VeiculoResponse)
async def buscar_veiculo(
    public_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    usuario: Morador = Depends(get_current_user),
):
    _sem_condominio(usuario)
    veiculo = await _buscar_ou_404(db, public_id)
    dono = await db.get(Morador, veiculo.morador_id)
    if dono is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NAO_ENCONTRADO)
    _negar_se_nao_e_o_dono(usuario, dono, NAO_ENCONTRADO)
    await registrar_acao_admin(
        db, usuario, "veiculo.ler", condominio_id=dono.condominio_id, recurso_public_id=veiculo.public_id
    )
    return await resposta_veiculo(db, veiculo)


@router.post("", response_model=VeiculoResponse, status_code=status.HTTP_201_CREATED)
async def criar_veiculo(
    dados: VeiculoCreate,
    db: AsyncSession = Depends(get_db),
    usuario: Morador = Depends(require_escrever_veiculo),
):
    dono = await _resolver_dono(db, usuario, dados.morador_public_id)
    await _garantir_unico(db, dados.placa, dados.tag_rfid)
    veiculo = Veiculo(
        morador_id=dono.id,
        placa=dados.placa,
        modelo=dados.modelo,
        cor=dados.cor,
        tag_rfid=dados.tag_rfid,
    )
    db.add(veiculo)
    await db.flush()
    await db.refresh(veiculo)
    await registrar_acao_admin(
        db, usuario, "veiculo.criar", condominio_id=dono.condominio_id, recurso_public_id=veiculo.public_id
    )
    return await resposta_veiculo(db, veiculo)


@router.patch("/{public_id}", response_model=VeiculoResponse)
async def atualizar_veiculo(
    public_id: uuid.UUID,
    dados: VeiculoUpdate,
    db: AsyncSession = Depends(get_db),
    usuario: Morador = Depends(require_escrever_veiculo),
):
    veiculo = await _buscar_ou_404(db, public_id)
    dono = await db.get(Morador, veiculo.morador_id)
    if dono is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NAO_ENCONTRADO)
    _negar_se_nao_e_o_dono(usuario, dono, NAO_ENCONTRADO)
    campos = dados.model_dump(exclude_unset=True)
    placa = campos.get("placa", veiculo.placa)
    tag = campos.get("tag_rfid", veiculo.tag_rfid)
    await _garantir_unico(db, placa, tag, ignorar=veiculo.id)
    for nome, valor in campos.items():
        setattr(veiculo, nome, valor)
    await db.flush()
    await db.refresh(veiculo)
    await registrar_acao_admin(
        db, usuario, "veiculo.atualizar", condominio_id=dono.condominio_id, recurso_public_id=veiculo.public_id
    )
    return await resposta_veiculo(db, veiculo)


@router.delete("/{public_id}", status_code=status.HTTP_204_NO_CONTENT)
async def desativar_veiculo(
    public_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    usuario: Morador = Depends(require_escrever_veiculo),
):
    veiculo = await _buscar_ou_404(db, public_id)
    dono = await db.get(Morador, veiculo.morador_id)
    if dono is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NAO_ENCONTRADO)
    _negar_se_nao_e_o_dono(usuario, dono, NAO_ENCONTRADO)
    veiculo.ativo = False
    await db.flush()
    await registrar_acao_admin(
        db, usuario, "veiculo.desativar", condominio_id=dono.condominio_id, recurso_public_id=veiculo.public_id
    )
