
from workout_api.contrib.schemas import BaseSchema
from typing import Annotated, Optional
from pydantic import UUID4, Field


class CategoriaIn(BaseSchema):
    nome: Annotated[str, Field(max_length=10, description='Nome da categoria', example='Scale')]

class CategoriaOut(CategoriaIn):
    id: Annotated[UUID4, Field(description='Identificador da categoria')]

class CategoriaUpdate(CategoriaIn):
    pass