import pandas as pd
import re
from google.oauth2 import service_account
from googleapiclient.discovery import build
import gspread

def ler_planilha_google_drive(credenciais_path, spreadsheet_id, worksheet_name=None):
    """
    Lê uma planilha do Google Drive usando a API do Google Sheets
    
    Args:
        credenciais_path (str): Caminho para o arquivo JSON de credenciais
        spreadsheet_id (str): ID da planilha do Google Sheets
        worksheet_name (str): Nome da aba específica (opcional)
    
    Returns:
        pandas.DataFrame: DataFrame com os dados da planilha
    """
    try:
        # Autenticação
        gc = gspread.service_account(filename=credenciais_path)
        
        # Abrir a planilha
        spreadsheet = gc.open_by_key(spreadsheet_id)
        
        # Selecionar a worksheet
        if worksheet_name:
            worksheet = spreadsheet.worksheet(worksheet_name)
        else:
            worksheet = spreadsheet.sheet1
        
        # Converter para DataFrame
        dados = worksheet.get_all_records()
        df = pd.DataFrame(dados)
        
        print(f"Planilha lida com sucesso! {len(df)} linhas encontradas.")
        return df
        
    except Exception as e:
        print(f"Erro ao ler planilha: {e}")
        return None

def encontrar_numeros_telefone(df):
    """
    Encontra números de telefone em um DataFrame
    
    Args:
        df (pandas.DataFrame): DataFrame com os dados
    
    Returns:
        list: Lista de números de telefone encontrados
    """
    numeros_encontrados = []
    
    # Padrão regex para números de telefone brasileiros
    padrao_telefone = r'(\+55\s?)?(\(?\d{2}\)?[\s-]?)?(\d{4,5}[\s-]?\d{4})'
    
    try:
        # Iterar por todas as colunas e linhas
        for coluna in df.columns:
            for index, valor in df[coluna].items():
                if pd.notna(valor) and isinstance(valor, str):
                    # Buscar números no valor
                    matches = re.findall(padrao_telefone, str(valor))
                    for match in matches:
                        numero = ''.join(match).strip()
                        if numero and numero not in numeros_encontrados:
                            numeros_encontrados.append(numero)
        
        print(f"{len(numeros_encontrados)} números de telefone encontrados.")
        return numeros_encontrados
        
    except Exception as e:
        print(f"Erro ao buscar números: {e}")
        return []

def salvar_numeros_arquivo(numeros, nome_arquivo='numeros_telefone.txt'):
    """
    Salva a lista de números em um arquivo
    
    Args:
        numeros (list): Lista de números de telefone
        nome_arquivo (str): Nome do arquivo de saída
    """
    try:
        with open(nome_arquivo, 'w', encoding='utf-8') as arquivo:
            for numero in numeros:
                arquivo.write(numero + '\n')
        
        print(f"Números salvos no arquivo: {nome_arquivo}")
        
    except Exception as e:
        print(f"Erro ao salvar arquivo: {e}")

def main():
    """
    Função principal que executa todo o processo
    """
    # CONFIGURAÇÕES - PREENCHA COM SEUS DADOS
    CREDENCIAIS_JSON = 'caminho/para/suas/credenciais.json'  # Arquivo JSON de credenciais
    SPREADSHEET_ID = '1ABC123def456GHI789jkl'  # ID da planilha do Google Sheets
    WORKSHEET_NAME = 'Planilha1'  # Nome da aba (opcional)
    ARQUIVO_SAIDA = 'numeros_telefone_encontrados.txt'
    
    print("Iniciando processo de extração de números de telefone...")
    
    # 1. Ler planilha do Google Drive
    print("\n1. Lendo planilha do Google Drive...")
    df = ler_planilha_google_drive(CREDENCIAIS_JSON, SPREADSHEET_ID, WORKSHEET_NAME)
    
    if df is None or df.empty:
        print("Erro: Não foi possível ler a planilha ou planilha vazia.")
        return
    
    print("Primeiras linhas da planilha:")
    print(df.head())
    
    # 2. Encontrar números de telefone
    print("\n2. Buscando números de telefone...")
    numeros_telefone = encontrar_numeros_telefone(df)
    
    if not numeros_telefone:
        print("Nenhum número de telefone encontrado.")
        return
    
    print("Números encontrados:")
    for i, numero in enumerate(numeros_telefone, 1):
        print(f"{i}. {numero}")
    
    # 3. Criar arquivo com os números
    print("\n3. Criando arquivo com os números...")
    salvar_numeros_arquivo(numeros_telefone, ARQUIVO_SAIDA)
    
    print("\nProcesso concluído com sucesso!")

# Versão alternativa para arquivo Excel local
def processar_excel_local(caminho_arquivo, nome_aba=None):
    """
    Alternativa para processar um arquivo Excel local
    """
    try:
        # Ler arquivo Excel
        if nome_aba:
            df = pd.read_excel(caminho_arquivo, sheet_name=nome_aba)
        else:
            df = pd.read_excel(caminho_arquivo)
        
        print(f"Arquivo Excel lido com sucesso! {len(df)} linhas encontradas.")
        
        # Encontrar números
        numeros = encontrar_numeros_telefone(df)
        
        # Salvar números
        if numeros:
            salvar_numeros_arquivo(numeros, 'numeros_excel.txt')
            return numeros
        else:
            print("Nenhum número encontrado no arquivo Excel.")
            return []
            
    except Exception as e:
        print(f"Erro ao processar Excel local: {e}")
        return []

if __name__ == "__main__":
    # Executar a função principal
    main()
    
    # Para usar a versão com Excel local, descomente a linha abaixo:
    # processar_excel_local('planilha.xlsx', 'Planilha1')