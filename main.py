# main.py
from fastapi import FastAPI, UploadFile, File, HTTPException
from src.services import processar_arquivo_texto 
from src.schemas import RelatorioFinal         

app = FastAPI()

@app.post("/validar-arquivo", response_model=RelatorioFinal)
async def endpoint_validacao(arquivo: UploadFile = File(...)):
    
    # 1. Verifica se é arquivo de texto
    if arquivo.content_type != "text/plain":
        raise HTTPException(status_code=400, detail="Envie apenas arquivos .txt")
    
    # 2. Lê o arquivo da memória
    conteudo_bytes = await arquivo.read()
    
    try:
        conteudo_texto = conteudo_bytes.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Erro de codificação. O arquivo deve ser UTF-8")

    # 3. Chama o serviço (a lógica que criamos no passo 2)
    resultado = processar_arquivo_texto(conteudo_texto)
    
    # 4. Devolve a resposta
    return resultado