from datetime import datetime
import datetime as dt
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, Query, status, Body
from pydantic import UUID4

from workout_api.atleta.models import AtletaModel
from workout_api.atleta.schemas import AtletaIn, AtletaOut, AtletaUpdate, AtletaOutCustom
from sqlalchemy.future import select
from workout_api.categorias.models import CategoriaModel

from workout_api.centro_treinamento.models import CentroTreinamentoModel
from workout_api.contrib.dependencies import DatabaseDependency
from fastapi_pagination import Page, Params, paginate

router = APIRouter()

@router.post('/', 
             summary='Cria um atleta', 
             status_code=status.HTTP_201_CREATED,
             response_model=AtletaOut)
async def post(db_session: DatabaseDependency, atleta_in: AtletaIn = Body(...)) -> AtletaOut:

    categoria_name = atleta_in.categoria.nome
    centro_treinamento_name = atleta_in.centro_treinamento.nome
    cpf_atleta = atleta_in.cpf

    categoria = (await db_session.execute(select(CategoriaModel).filter_by(nome=categoria_name))).scalars().first()
    if not categoria:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f'Categoria {categoria_name} não encontrada')
    
    centro_treinamento = (await db_session.execute(select(CentroTreinamentoModel).filter_by(nome=centro_treinamento_name))).scalars().first()
    if not centro_treinamento:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f'Centro de treinamento {centro_treinamento_name} não encontrada')
    
    cpf_exist = (await db_session.execute(select(AtletaModel).filter_by(cpf=cpf_atleta))).scalars().first()
    if cpf_exist:
        raise HTTPException(status_code=status.HTTP_303_SEE_OTHER, detail=f'CPF {cpf_atleta} já cadastrado')

    atleta_out = AtletaOut(id = uuid4(), created_at=datetime.utcnow(),**atleta_in.model_dump())
    atleta_model = AtletaModel(**atleta_out.model_dump(exclude={'categoria', 'centro_treinamento'}))

    atleta_model.categoria_id = categoria.pk_id
    atleta_model.centro_treinamento_id = centro_treinamento.pk_id

    db_session.add(atleta_model)
    await db_session.commit()

    return atleta_out

@router.get('/', 
             summary='Consultar todos os atletas', 
             status_code=status.HTTP_200_OK, 
             response_model=Page[AtletaOutCustom])
async def query(db_session: DatabaseDependency, 
                params: Params = Depends(),
                nome: str | None = Query(None, description="Filtrar por nome"),
                cpf: str | None = Query(None, description="Filtrar por CPF")) -> Page[AtletaOutCustom]:#list[AtletaOutCustom]:
    stmt = select(AtletaModel)
    if nome:
        stmt = stmt.filter(AtletaModel.nome == nome)
    if cpf:
        stmt = stmt.filter(AtletaModel.cpf == cpf)
    
    atletas: list[AtletaOutCustom] = (await db_session.execute(stmt)).scalars().all()
    #atletas: list[AtletaOutCustom] = (await db_session.execute(select(AtletaModel))).scalars().all()
    
    lista = [AtletaOutCustom.model_validate(atleta) for atleta in atletas]
    return paginate(lista, params)

@router.get('/{id}', 
             summary='Consultar um atleta', 
             status_code=status.HTTP_200_OK, 
             response_model=AtletaOut)
async def query_id(id: UUID4, db_session: DatabaseDependency) -> AtletaOut:
    atleta: AtletaOut = (await db_session.execute(select(AtletaModel).filter_by(id=id))).scalars().first()

    if not atleta:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Atleta não encontrado')
    return atleta

@router.patch('/{id}', 
             summary='Editar um atleta', 
             status_code=status.HTTP_200_OK, 
             response_model=AtletaOut)
async def query_patch(id: UUID4, db_session: DatabaseDependency, atleta_up: AtletaUpdate = Body(...)) -> AtletaOut:
    atleta: AtletaOut = (await db_session.execute(select(AtletaModel).filter_by(id=id))).scalars().first()

    if not atleta:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Atleta não encontrado')
    
    atleta_update = atleta_up.model_dump(exclude_unset=True)
    for key, value in atleta_update.items():
        setattr(atleta, key, value)

    await db_session.commit()
    await db_session.refresh(atleta)

    return atleta

@router.delete('/{id}', 
             summary='Deletar um atleta', 
             status_code=status.HTTP_204_NO_CONTENT)
async def query_delete(id: UUID4, db_session: DatabaseDependency) -> None:
    atleta: AtletaOut = (await db_session.execute(select(AtletaModel).filter_by(id=id))).scalars().first()

    if not atleta:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Atleta não encontrado')

    await db_session.delete(atleta)
    await db_session.commit()