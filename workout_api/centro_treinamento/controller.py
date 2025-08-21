from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, status, Body
from pydantic import UUID4
from sqlalchemy import select

from workout_api.atleta.models import AtletaModel
from workout_api.atleta.schemas import AtletaOut
from workout_api.centro_treinamento.models import CentroTreinamentoModel
from workout_api.centro_treinamento.schemas import CentroTreinamentoIn, CentroTreinamentoOut, CentroTreinamentoUpdate

from workout_api.contrib.dependencies import DatabaseDependency
from fastapi_pagination import Page, Params, paginate

router = APIRouter()

@router.post('/', 
             summary='Cria um novo centro de treinamento', 
             status_code=status.HTTP_201_CREATED, 
             response_model=CentroTreinamentoOut)
async def post(db_session: DatabaseDependency, 
               categoria_in: CentroTreinamentoIn = Body(...)) -> CentroTreinamentoOut:
    centro_treinamento_name = categoria_in.nome
    centro_treinamento_name_exist = (await db_session.execute(select(CentroTreinamentoModel).filter_by(nome=centro_treinamento_name))).scalars().first()
    if centro_treinamento_name_exist:
        raise HTTPException(status_code=status.HTTP_303_SEE_OTHER, detail=f'Centro de treinamento {centro_treinamento_name} já cadastrado')

    centro_treinamento_out = CentroTreinamentoOut(id = uuid4(), **categoria_in.model_dump())
    centro_treinamento_model = CentroTreinamentoModel(**centro_treinamento_out.model_dump())

    db_session.add(centro_treinamento_model)
    await db_session.commit()
    return centro_treinamento_out

@router.get('/', 
             summary='Consultar todos os centros de treinamento', 
             status_code=status.HTTP_200_OK, 
             response_model=Page[CentroTreinamentoOut])
async def query(db_session: DatabaseDependency, params: Params = Depends()) -> Page[CentroTreinamentoOut]:
    centros_treinamento: list[CentroTreinamentoOut] = (await db_session.execute(select(CentroTreinamentoModel))).scalars().all()
    return paginate(centros_treinamento, params)

@router.get('/{id}', 
             summary='Consultar um centro de treinamento', 
             status_code=status.HTTP_200_OK, 
             response_model=CentroTreinamentoOut)
async def query(id: UUID4, db_session: DatabaseDependency) -> CentroTreinamentoOut:
    centro_treinamento: CentroTreinamentoOut = (await db_session.execute(select(CentroTreinamentoModel).filter_by(id=id))).scalars().first()

    if not centro_treinamento:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Centro de treinamento não encontrado')
    return centro_treinamento

@router.patch('/{id}', 
             summary='Editar um centro de treinamento', 
             status_code=status.HTTP_200_OK, 
             response_model=CentroTreinamentoOut)
async def query_patch(id: UUID4, db_session: DatabaseDependency, centro_treinamento_up: CentroTreinamentoUpdate = Body(...)) -> CentroTreinamentoOut:
    centro_treinamento_name = centro_treinamento_up.nome
    centro_treinamento_name_exist = (await db_session.execute(select(CentroTreinamentoModel).filter_by(nome=centro_treinamento_name))).scalars().first()
    if centro_treinamento_name_exist:
        raise HTTPException(status_code=status.HTTP_303_SEE_OTHER, detail=f'Centro de treinamento {centro_treinamento_name} já cadastrada')
    

    centro_treinamento: CentroTreinamentoOut = (await db_session.execute(select(CentroTreinamentoModel).filter_by(id=id))).scalars().first()
    if not centro_treinamento:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Centro de treinamento não encontrada')
    
    centro_treinamento_update = centro_treinamento_up.model_dump(exclude_unset=True)
    for key, value in centro_treinamento_update.items():
        setattr(centro_treinamento, key, value)

    await db_session.commit()
    await db_session.refresh(centro_treinamento)

    return centro_treinamento

@router.delete('/{id}', 
             summary='Deletar um centro de treinamento', 
             status_code=status.HTTP_204_NO_CONTENT)
async def query_delete(id: UUID4, db_session: DatabaseDependency) -> None:
    centro_treinamento: CentroTreinamentoOut = (await db_session.execute(select(CentroTreinamentoModel).filter_by(id=id))).scalars().first()

    if not centro_treinamento:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Centro de treinamento não encontrada')
    
    atletas_centro_treinamento: list[AtletaOut] = (await db_session.execute(select(AtletaModel).filter_by(centro_treinamento_id=centro_treinamento.pk_id))).scalars().all()
    if atletas_centro_treinamento:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Centro de treinamento possui atletas')

    await db_session.delete(centro_treinamento)
    await db_session.commit()