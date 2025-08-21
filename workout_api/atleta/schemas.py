from pydantic import BaseModel, Field, PositiveFloat
from typing import Annotated, Optional
from workout_api.contrib.schemas import BaseSchema, OutMixin
from workout_api.categorias.schemas import CategoriaIn
from workout_api.centro_treinamento.schemas import CentroTreinamentoAtleta



class Atleta(BaseSchema):
    nome: Annotated[str, Field(max_length=50, description='Nome do atleta', example='Jose')]
    cpf: Annotated[str, Field(max_length=11, description='CPF do atleta', example='12345678901')]
    idade: Annotated[int, Field(description='Idade do atleta', example=20)]
    peso: Annotated[PositiveFloat, Field(description='Peso do atleta', example=60.5)]
    altura: Annotated[PositiveFloat, Field(description='Altura do atleta', example=1.70)]
    sexo: Annotated[str, Field(description='Sexo do atleta', example='M', enum=['M', 'F'], max_length=1)]
    categoria: Annotated[ CategoriaIn, Field(description='Categoria do atleta')]
    centro_treinamento: Annotated[CentroTreinamentoAtleta, Field(description='Centro de treinamento do atleta')]

class AtletaIn(Atleta):
    pass

class AtletaOut(AtletaIn, OutMixin):
    pass

class AtletaOutCustom(BaseSchema):
    nome: Annotated[str, Field(max_length=50, description='Nome do atleta', example='Jose')]
    centro_treinamento: Annotated[CentroTreinamentoAtleta, Field(description='Centro de treinamento do atleta')]
    categoria: Annotated[ CategoriaIn, Field(description='Categoria do atleta')]

class AtletaUpdate(BaseSchema):
    nome: Annotated[Optional[str], Field(None,max_length=50, description='Nome do atleta', example='Jose')]
    idade: Annotated[Optional[int], Field(None,description='Idade do atleta', example=20)]