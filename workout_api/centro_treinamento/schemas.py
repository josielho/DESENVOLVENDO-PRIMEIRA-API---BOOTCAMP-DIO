
from workout_api.contrib.schemas import BaseSchema
from typing import Annotated
from pydantic import UUID4, Field


class CentroTreinamentoIn(BaseSchema):
    nome: Annotated[str, Field(max_length=20, description='Nome do centro de treinamento', example='CT King')]
    endereco: Annotated[str, Field(max_length=60, description='Endereço do centro de treinamento', example='Av Paulista, 123')]
    proprietario: Annotated[str, Field(max_length=30, description='Proprietário do centro de treinamento', example='João')]

class CentroTreinamentoAtleta(BaseSchema):
    nome: Annotated[str, Field(max_length=20, description='Nome do centro de treinamento', example='CT King')]

class CentroTreinamentoOut(CentroTreinamentoIn):
    id: Annotated[UUID4, Field(description='Identificador do centro de treinamento')]

class CentroTreinamentoUpdate(CentroTreinamentoIn):
    pass