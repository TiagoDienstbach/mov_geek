import pandas as pd
import time
import re
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import urllib.parse
import chromedriver_autoinstaller

# Instalação automática do ChromeDriver
chromedriver_autoinstaller.install()


class WhatsAppSender:
    def __init__(self):
        self.driver = None
        self.wait = None
    
    def setup_whatsapp(self):
        """Configura o WhatsApp Web"""
        try:
            print("🔄 Iniciando WhatsApp Web...")
            
            # Criar diretório para dados do usuário se não existir
            user_data_dir = os.path.abspath("./User_Data")
            os.makedirs(user_data_dir, exist_ok=True)
            
            # Configurações do Chrome (mais robustas)
            options = webdriver.ChromeOptions()
            options.add_argument(f'--user-data-dir={user_data_dir}')  # Salva sessão
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-software-rasterizer')
            options.add_argument('--disable-extensions')
            options.add_argument('--start-maximized')
            
            # Tentar iniciar o Chrome
            print("🌐 Abrindo navegador Chrome...")
            self.driver = webdriver.Chrome(options=options)
            self.wait = WebDriverWait(self.driver, 30)
            
            # Abrir WhatsApp Web
            print("📱 Acessando WhatsApp Web...")
            self.driver.get("https://web.whatsapp.com")
            print("📱 Escaneie o QR Code no WhatsApp Web...")
            print("⏳ Aguardando autenticação (timeout: 60 segundos)...")
            
            # Aguardar autenticação com timeout maior
            try:
                # Tentar diferentes seletores para verificar se está logado
                self.wait.until(
                    EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]'))
                )
                print("✅ WhatsApp Web conectado!")
                return True
            except TimeoutException:
                # Tentar seletor alternativo
                try:
                    self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, 'div[contenteditable="true"][data-tab="3"]'))
                    )
                    print("✅ WhatsApp Web conectado!")
                    return True
                except TimeoutException:
                    print("❌ Timeout: QR Code não foi escaneado a tempo")
                    print("   Tente novamente e escaneie o QR Code mais rápido")
                    return False
            
        except Exception as e:
            print(f"❌ Erro ao conectar WhatsApp Web: {e}")
            print("\n💡 Possíveis soluções:")
            print("   1. Verifique se o Google Chrome está instalado")
            print("   2. Feche todas as janelas do Chrome abertas")
            print("   3. Delete a pasta 'User_Data' e tente novamente")
            print("   4. Execute o script como administrador")
            return False
    
    def ler_numeros_excel(self, arquivo_excel, coluna_telefone="telefone"):
        """Lê números do arquivo Excel"""
        try:
            print(f"📖 Lendo arquivo Excel: {arquivo_excel}")
            
            df = pd.read_excel(arquivo_excel)
            
            if coluna_telefone not in df.columns:
                print(f"❌ Coluna '{coluna_telefone}' não encontrada!")
                print(f"   Colunas disponíveis: {list(df.columns)}")
                return []
            
            numeros = df[coluna_telefone].dropna().astype(str).tolist()
            
            # Limpar e validar números
            numeros_validos = []
            for numero in numeros:
                numero_limpo = re.sub(r'\D', '', numero)  # Remove não-numéricos
                if len(numero_limpo) >= 10 and len(numero_limpo) <= 13:
                    numeros_validos.append(numero_limpo)
                else:
                    print(f"⚠️  Número inválido ignorado: {numero}")
            
            print(f"✅ {len(numeros_validos)} números válidos encontrados")
            return numeros_validos
            
        except Exception as e:
            print(f"❌ Erro ao ler Excel: {e}")
            return []
    
    def enviar_mensagem(self, numero, mensagem):
        """Envia mensagem para um número específico"""
        try:
            # Codificar mensagem para URL
            mensagem_codificada = urllib.parse.quote(mensagem)
            
            # URL do WhatsApp com número e mensagem
            url = f"https://web.whatsapp.com/send?phone={numero}&text={mensagem_codificada}"
            
            self.driver.get(url)
            time.sleep(5)  # Aguardar carregamento
            
            # Verificar se o número é válido
            try:
                # Se aparecer "número inválido", falhou
                if "inválido" in self.driver.page_source.lower():
                    print(f"❌ Número inválido: {numero}")
                    return False
            except:
                pass
            
            # Aguardar caixa de mensagem carregar (tentar múltiplos seletores)
            try:
                caixa_mensagem = self.wait.until(
                    EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="10"]'))
                )
            except TimeoutException:
                # Tentar seletor alternativo
                try:
                    caixa_mensagem = self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, 'div[contenteditable="true"][data-tab="10"]'))
                    )
                except TimeoutException:
                    print(f"❌ Não foi possível encontrar caixa de mensagem para {numero}")
                    return False
            
            time.sleep(2)
            
            # Clicar no botão enviar
            try:
                botao_enviar = self.driver.find_element(By.XPATH, '//button//span[@data-icon="send"]')
                botao_enviar.click()
            except:
                # Tentar seletor alternativo
                try:
                    botao_enviar = self.driver.find_element(By.CSS_SELECTOR, 'button span[data-icon="send"]')
                    botao_enviar.click()
                except Exception as e:
                    print(f"❌ Não foi possível clicar no botão enviar para {numero}: {e}")
                    return False
            
            print(f"✅ Mensagem enviada para {numero}")
            return True
            
        except TimeoutException:
            print(f"❌ Timeout ao enviar para {numero}")
            return False
        except Exception as e:
            print(f"❌ Erro ao enviar para {numero}: {e}")
            return False
    
    def enviar_mensagens_lote(self, numeros, mensagem, delay_segundos=10):
        """Envia mensagens para lista de números com delay"""
        total = len(numeros)
        sucessos = 0
        falhas = 0
        
        print(f"\n🚀 Iniciando envio de {total} mensagens...")
        print(f"⏰ Delay entre mensagens: {delay_segundos} segundos")
        print("-" * 50)
        
        for i, numero in enumerate(numeros, 1):
            print(f"\n📤 Enviando {i}/{total} para: {numero}")
            
            if self.enviar_mensagem(numero, mensagem):
                sucessos += 1
            else:
                falhas += 1
            
            # Aguardar delay (exceto após a última mensagem)
            if i < total:
                print(f"⏳ Aguardando {delay_segundos} segundos...")
                for sec in range(delay_segundos, 0, -1):
                    print(f"   {sec}...", end='\r')
                    time.sleep(1)
                print(" " * 20, end='\r')  # Limpar contador
        
        print("\n" + "=" * 50)
        print(f"📊 RESUMO FINAL:")
        print(f"✅ Mensagens enviadas: {sucessos}")
        print(f"❌ Falhas: {falhas}")
        print(f"📨 Total processado: {total}")
    
    def fechar(self):
        """Fecha o navegador"""
        if self.driver:
            try:
                self.driver.quit()
                print("🔒 Navegador fechado")
            except:
                print("⚠️  Erro ao fechar navegador (pode já estar fechado)")

def main():
    """Função principal"""
    
    # ================= CONFIGURAÇÕES =================
    ARQUIVO_EXCEL = "teste_wpp.xlsx"           # Caminho do seu arquivo Excel
    COLUNA_TELEFONE = "telefone"              # Nome da coluna com telefones
    MENSAGEM = """Olá! Esta é uma mensagem de teste enviada via automatização.

Atenciosamente,
Equipe"""                                    # Sua mensagem aqui
    DELAY_SEGUNDOS = 10                       # Delay entre mensagens
    
    # ================= AVISOS IMPORTANTES =================
    print("⚠️  AVISO LEGAL E DE USO RESPONSÁVEL")
    print("=" * 60)
    print("1. Use apenas para contatos que AUTORIZARAM o recebimento")
    print("2. Respeite a LGPD e leis de proteção de dados")
    print("3. O WhatsApp pode BLOQUEAR contas que fazem spam")
    print("4. Mantenha volumes baixos e delays adequados")
    print("5. Este script é para fins educacionais")
    print("=" * 60)
    
    confirmacao = input("Você concorda e deseja continuar? (s/n): ").lower()
    if confirmacao != 's':
        print("❌ Execução cancelada pelo usuário")
        return
    
    # Inicializar sender
    sender = WhatsAppSender()
    
    try:
        # 1. Ler números do Excel
        numeros = sender.ler_numeros_excel(ARQUIVO_EXCEL, COLUNA_TELEFONE)
        
        if not numeros:
            print("❌ Nenhum número válido encontrado. Verifique:")
            print("   - O arquivo Excel existe?")
            print("   - A coluna de telefones está correta?")
            print("   - Os números estão no formato correto?")
            return
        
        # Mostrar números encontrados
        print(f"\n📋 Números que receberão mensagem:")
        for i, num in enumerate(numeros[:5], 1):  # Mostrar apenas os 5 primeiros
            print(f"   {i}. {num}")
        if len(numeros) > 5:
            print(f"   ... e mais {len(numeros) - 5} números")
        
        confirmacao_envio = input(f"\n📨 Deseja enviar para {len(numeros)} números? (s/n): ").lower()
        if confirmacao_envio != 's':
            print("❌ Envio cancelado")
            return
        
        # 2. Configurar WhatsApp Web
        if not sender.setup_whatsapp():
            return
        
        # 3. Enviar mensagens
        sender.enviar_mensagens_lote(numeros, MENSAGEM, DELAY_SEGUNDOS)
        
    except KeyboardInterrupt:
        print("\n⏹️  Execução interrompida pelo usuário")
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        import traceback
        traceback.print_exc()
    finally:
        sender.fechar()

if __name__ == "__main__":
    main()

