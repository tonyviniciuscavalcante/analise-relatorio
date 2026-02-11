from pydantic import ValidationError
from src.schemas import ClienteContrato, RelatorioFinal, ErroDetalhe

def processar_arquivo_texto(conteudo_texto: str) -> RelatorioFinal:
    linhas = conteudo_texto.strip().split("\n")
    
    lista_erros = []
    contador_sucesso = 0
    
    # Começamos do índice 1 para pular o cabeçalho
    # enumerate(..., start=2) serve para o relatório mostrar "Linha 2" e não "Indice 0"
    for numero_linha, linha in enumerate(linhas[1:], start=2):
        if not linha.strip(): continue # Pula linhas em branco
        
        # Quebra a linha onde tem o pipe "|"
        colunas = linha.split("|")
        
        # Validação básica de estrutura (tem 6 colunas?)
        if len(colunas) != 6:
            lista_erros.append(ErroDetalhe(
                linha=numero_linha,
                nome_identificado="Desconhecido",
                erros=[f"Formato incorreto. Esperado 6 colunas, recebido {len(colunas)}"]
            ))
            continue

        # Monta um dicionário temporário limpando espaços extras
        dados_brutos = {
            "nome": colunas[0].strip(),
            "idade": colunas[1].strip(),
            "estado_civil": colunas[2].strip(),
            "profissao": colunas[3].strip(),
            "telefone": colunas[4].strip(),
            "email": colunas[5].strip()
        }

        try:
            # *** A MÁGICA ACONTECE AQUI ***
            # Tentamos forçar os dados brutos a entrarem no Contrato
            ClienteContrato(**dados_brutos)
            
            # Se não deu erro acima, significa que passou
            contador_sucesso += 1
            
        except ValidationError as e:
            # Se o contrato rejeitar, pegamos os motivos
            mensagens_erro = []
            for error in e.errors():
                campo = error['loc'][0] # Qual campo falhou (ex: 'idade')
                msg = error['msg']      # Qual o erro (ex: 'Input should be greater than 18')
                mensagens_erro.append(f"{campo}: {msg}")
            
            lista_erros.append(ErroDetalhe(
                linha=numero_linha,
                nome_identificado=dados_brutos['nome'],
                erros=mensagens_erro
            ))
        except ValueError as e:
            # Pega erros de conversão de tipo (ex: texto no lugar de int)
            lista_erros.append(ErroDetalhe(
                linha=numero_linha,
                nome_identificado=dados_brutos['nome'],
                erros=[str(e)]
            ))

    # Retorna o objeto final pronto
    return RelatorioFinal(
        total_linhas=len(linhas) - 1, # menos o cabeçalho
        total_sucesso=contador_sucesso,
        total_erros=len(lista_erros),
        detalhes_erros=lista_erros
    )