from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, status, Body
from pydantic import UUID4
from sqlalchemy import select

from workout_api.atleta.models import AtletaModel
from workout_api.atleta.schemas import AtletaOut
from workout_api.categorias.models import CategoriaModel
from workout_api.categorias.schemas import CategoriaIn, CategoriaOut, CategoriaUpdate

from workout_api.contrib.dependencies import DatabaseDependency
from fastapi_pagination import Page, Params, paginate

router = APIRouter()

@router.post('/', 
             summary='Cria uma nova categoria', 
             status_code=status.HTTP_201_CREATED, 
             response_model=CategoriaOut)
async def post(db_session: DatabaseDependency, 
               categoria_in: CategoriaIn = Body(...)) -> CategoriaOut:
    categoria_name = categoria_in.nome

    categoria_name_exist = (await db_session.execute(select(CategoriaModel).filter_by(nome=categoria_name))).scalars().first()
    if categoria_name_exist:
        raise HTTPException(status_code=status.HTTP_303_SEE_OTHER, detail=f'Categoria {categoria_name} já cadastrada')

    categoria_out = CategoriaOut(id = uuid4(), **categoria_in.model_dump())
    categoria_model = CategoriaModel(**categoria_out.model_dump())

    db_session.add(categoria_model)
    await db_session.commit()
    return categoria_out

@router.get('/', 
             summary='Consultar todas as categorias', 
             status_code=status.HTTP_200_OK, 
             response_model=Page[CategoriaOut])
async def query(db_session: DatabaseDependency, params: Params = Depends()) -> Page[CategoriaOut]:
    categorias: list[CategoriaOut] = (await db_session.execute(select(CategoriaModel))).scalars().all()
    return paginate(categorias, params)

@router.get('/{id}', 
             summary='Consultar uma categoria', 
             status_code=status.HTTP_200_OK, 
             response_model=CategoriaOut)
async def query_id(id: UUID4, db_session: DatabaseDependency) -> CategoriaOut:
    categoria: CategoriaOut = (await db_session.execute(select(CategoriaModel).filter_by(id=id))).scalars().first()

    if not categoria:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Categoria não encontrada')
    return categoria

@router.patch('/{id}', 
             summary='Editar uma categoria', 
             status_code=status.HTTP_200_OK, 
             response_model=CategoriaOut)
async def query_patch(id: UUID4, db_session: DatabaseDependency, categoria_up: CategoriaUpdate = Body(...)) -> CategoriaOut:
    categoria_name = categoria_up.nome
    categoria_name_exist = (await db_session.execute(select(CategoriaModel).filter_by(nome=categoria_name))).scalars().first()

    if categoria_name_exist:
        raise HTTPException(status_code=status.HTTP_303_SEE_OTHER, detail=f'Categoria {categoria_name} já cadastrada')
    

    categoria: CategoriaOut = (await db_session.execute(select(CategoriaModel).filter_by(id=id))).scalars().first()
    if not categoria:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Categoria não encontrada')
    
    categoria_update = categoria_up.model_dump(exclude_unset=True)
    for key, value in categoria_update.items():
        setattr(categoria, key, value)

    await db_session.commit()
    await db_session.refresh(categoria)

    return categoria

@router.delete('/{id}', 
             summary='Deletar uma categoria', 
             status_code=status.HTTP_204_NO_CONTENT)
async def query_delete(id: UUID4, db_session: DatabaseDependency) -> None:
    categoria: CategoriaOut = (await db_session.execute(select(CategoriaModel).filter_by(id=id))).scalars().first()

    if not categoria:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Categoria não encontrada')
    
    atletas_categoria: list[AtletaOut] = (await db_session.execute(select(AtletaModel).filter_by(categoria_id=categoria.pk_id))).scalars().all()
    if atletas_categoria:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Categoria possui atletas')

    await db_session.delete(categoria)
    await db_session.commit()