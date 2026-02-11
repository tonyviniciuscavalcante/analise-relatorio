from pydantic import BaseModel, Field, field_validator, EmailStr
from typing import Literal, List, Optional
import re

# 1. Definimos como deve ser o objeto de SAÍDA de um erro
class ErroDetalhe(BaseModel):
    linha: int
    nome_identificado: str
    erros: List[str]

# 2. Definimos as REGRAS de validação (o contrato)
class ClienteContrato(BaseModel):
    # Regra: Nome Máximo de 50 caracteres
    nome: str = Field(..., max_length=50)
    
    # Regra: Maior de 18 anos e menor de 90 anos
    idade: int = Field(..., gt=18, lt=90)
    
    # Regra: Estado Civil restrito a lista
    estado_civil: Literal['Solteiro', 'Casado', 'Divorciado', 'Viúvo']
    
    # Regra: Apenas letras e max 50 chars
    profissao: str = Field(..., max_length=50)
    
    # Regra: Começar com 0, apenas números, max 12 chars
    telefone: str = Field(..., max_length=12)
    
    # Regra: Deve ter "@"
    email: str

    # --- Validadores Personalizados (onde o Pydantic padrão não alcança) ---
    
    @field_validator('profissao')
    def validar_apenas_letras(cls, v):
        # Regex para permitir letras (com acentos) e espaços
        if not re.match(r"^[a-zA-ZÀ-ÿ\s]+$", v):
            raise ValueError('Profissão deve conter apenas letras.')
        return v

    @field_validator('telefone')
    def validar_formato_telefone(cls, v):
        if not v.isdigit():
            raise ValueError('Telefone deve conter apenas números.')
        if not v.startswith('0'):
            raise ValueError('Telefone deve começar com 0.')
        return v

    @field_validator('email')
    def validar_arroba(cls, v):
        if "@" not in v:
            raise ValueError('Email inválido (falta @).')
        return v

# 3. Definimos o formato do RELATÓRIO FINAL que a API vai devolver
class RelatorioFinal(BaseModel):
    total_linhas: int
    total_sucesso: int
    total_erros: int
    detalhes_erros: List[ErroDetalhe]