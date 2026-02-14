import os
import time
import logging
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
# from src.ai_core import get_ai_response # Desativado
from src.rules_eng import RuleEngine
from src import subscription_manager

# Configuração de Logs
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class WhatsAppBot:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.rule_engine = RuleEngine() # Inicializa motor de regras
        # Seletores (Podem mudar com atualizações do WhatsApp Web)
        self.SELECTORS = {
            # Ajuste: Procura 'unread' (EN) ou 'não lida' (PT-BR)
            "unread_badge": "//span[contains(@aria-label, 'unread') or contains(@aria-label, 'não lida')]", 
            "message_box": "//div[@contenteditable='true'][@data-tab='10']",
            "msg_container": "//div[contains(@class, 'message-in') or contains(@class, 'message-out')]",
            "contact_name": "//header//span[@dir='auto']"
        }
        # Palavras-chave que indicam interesse em vendas/IPTV
        self.SALES_KEYWORDS = [
            "iptv", "tv", "filme", "serie", "série", "canal", "canais",
            "teste", "testar", "assinar", "compra", "preço", "valor", 
            "custo", "pagamento", "pix", "cartão", "funciona", "ajuda", 
            "suporte", "travando", "novela", "jogo", "futebol", "campeonato"
        ]

    def start(self):
        """Inicia o navegador com perfil de usuário para salvar sessão."""
        options = webdriver.ChromeOptions()
        
        # Caminho para salvar o perfil do Chrome (evita escanear QR Code toda vez)
        # V4 após kill dos processos zumbis
        profile_path = os.path.join(os.getcwd(), "chrome_profile_v4")
        options.add_argument(f"user-data-dir={profile_path}")
        
        # Opções para estabilidade
        options.add_argument("--start-maximized")
        options.add_argument("--disable-infobars")
        
        logging.info("Iniciando Chrome Driver...")
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        self.wait = WebDriverWait(self.driver, 300) # Aumentado para 5 min para dar tempo de escanear
        
        logging.info("Abrindo WhatsApp Web...")
        self.driver.get("https://web.whatsapp.com")
        
        logging.info("Aguardando login (escaneie o QR Code se necessário)...")
        try:
            # Aguarda até que a lista de chats apareça (indicando login com sucesso)
            # O seletor 'pane-side' é div onde fica a lista de contatos, geralmente estável.
            # Ou podemos usar o aria-label 'Chat list' se estiver disponível.
            self.wait.until(EC.presence_of_element_located((By.XPATH, "//div[@id='pane-side']")))
            logging.info("✅ Login detectado! Iniciando monitoramento...")
        except Exception as e:
            logging.error(f"Erro ao aguardar login: {e}")
            raise e

    def listen_and_reply(self):
        """Loop principal que monitora mensagens e responde."""
        logging.info("🤖 Bot ouvindo novas mensagens...")
        
        while True:
            try:
                # 1. Procura conversas com mensagens não lidas
                unread = self.find_unread_chats()
                
                if unread:
                    logging.info(f"Encontrado {len(unread)} chat(s) com novas mensagens.")
                    chat = unread[0] # Pega o primeiro
                    
                    # Clica no chat
                    chat.click()
                    time.sleep(2) # Espera carregar mensagens
                    
                    # 2. Lê a última mensagem
                    last_msg_text, last_msg_role = self.get_last_message()
                    
                    # Só processa se a última mensagem for do USUÁRIO
                    if last_msg_text and last_msg_role == "user":
                        logging.info(f"Mensagem recebida (User): {last_msg_text}")
                        
                        # MONITORAMENTO DE COMANDOS DO ADMIN (Começam com /)
                        # Exemplo: /venda 30 (Registra 30 dias para o cliente atual)
                        if last_msg_text.startswith("/venda"):
                            try:
                                days = int(last_msg_text.split()[1])
                                # Tenta pegar o nome do contato
                                try:
                                    contact_name = self.driver.find_element(By.XPATH, self.SELECTORS["contact_name"]).text
                                except:
                                    contact_name = "Cliente WhatsApp"
                                    
                                expiration = subscription_manager.add_subscription(contact_name, days, contact_name)
                                self.send_message(f"✅ Venda registrada! Vence em: {expiration}")
                            except Exception as e:
                                self.send_message(f"❌ Erro ao registrar: {e}")
                            
                            # Não responde com IA se for comando
                            time.sleep(2)
                            continue

                        # 3. Lê histórico recente para dar contexto (Memória)
                        # history = self.get_chat_history()
                        
                        # 3. Processa mensagem com Motor de Regras
                        
                        # Precisa do telefone/ID do contato para manter o estado
                        # Por enquanto usamos o nome do contato como chave (simplificado)
                        try:
                            contact_name = self.driver.find_element(By.XPATH, self.SELECTORS["contact_name"]).text
                        except:
                            contact_name = "unknown"

                        response_data = self.rule_engine.process_message(contact_name, last_msg_text)
                        
                        if response_data:
                            # Normaliza para lista sempre
                            if not isinstance(response_data, list):
                                response_data = [response_data]

                            for item in response_data:
                                # Se for string (legado/texto simples)
                                if isinstance(item, str):
                                    logging.info(f"Resposta Texto: {item[:50]}...")
                                    self.send_message(item)
                                    time.sleep(random.uniform(1.0, 3.0))
                                
                                # Se for dicionário (Objeto com tipo)
                                elif isinstance(item, dict):
                                    msg_type = item.get("type", "text")
                                    
                                    if msg_type == "text":
                                        text = item.get("content", "")
                                        logging.info(f"Resposta Texto (Obj): {text[:50]}...")
                                        self.send_message(text)
                                        
                                    elif msg_type == "poll":
                                        question = item.get("question", "")
                                        options = item.get("options", [])
                                        logging.info(f"Resposta Enquete: {question}")
                                        self.send_poll(question, options)
                                    
                                    time.sleep(random.uniform(2.0, 4.0)) # Delay maior entre ações complexas

                        else:
                             logging.info("Mensagem ignorada pelo motor de regras (Silent Mode).")
                    
                    elif last_msg_role == "model":
                        logging.info("Última mensagem é do bot. Aguardando usuário...")
                        
            except Exception as e:
                logging.error(f"Erro no loop principal: {e}")
                time.sleep(5)

    def find_unread_chats(self):
        """Retorna lista de elementos de chat com badge de não lido."""
        try:
            return self.driver.find_elements(By.XPATH, self.SELECTORS["unread_badge"])
        except:
            return []

    def get_last_message(self):
        """Lê o texto da última mensagem recebida no chat aberto."""
        try:
            # Pega todas as mensagens visíveis
            messages = self.driver.find_elements(By.XPATH, self.SELECTORS["msg_container"])
            if messages:
                last_msg_element = messages[-1]
                
                # Determina quem mandou
                classes = last_msg_element.get_attribute("class")
                role = "user" if "message-in" in classes else "model"
                
                # logging.info(f"[DEBUG] Msg encontrada. Role: {role}")

                # Extrai texto - Tenta múltiplos seletores
                text = ""
                try:
                    # Tenta ler texto padrão
                    text_el = last_msg_element.find_element(By.CSS_SELECTOR, "span.selectable-text")
                    text = text_el.text.strip()
                except:
                    # Fallback para texto bruto se falhar
                    pass
                
                if not text:
                     # Tenta pegar aria-label ou texto cru se for enquete/outro
                     text = last_msg_element.text.strip()
                     # Limpeza básica de hora
                     lines = text.split('\n')
                     text = "\n".join([l for l in lines if not l[0:2].isdigit() and ":" not in l[0:5]])

                return text, role
            
            return "", "unknown"
        except Exception as e:
            logging.error(f"Erro ao ler mensagem: {e}")
            return "", "error"

    def send_message(self, text):
        """Digita e envia a mensagem usando JS para suportar emojis."""
        try:
            input_box = self.wait.until(EC.presence_of_element_located((By.XPATH, self.SELECTORS["message_box"])))
            input_box.click()
            time.sleep(0.5)
            
            try:
                self.driver.execute_script(
                    "arguments[0].focus(); document.execCommand('insertText', false, arguments[1]);", 
                    input_box, 
                    text
                )
            except Exception as js_error:
                input_box.send_keys(text)
            
            time.sleep(0.5)
            input_box.send_keys(Keys.ENTER)
            logging.info("Mensagem enviada com sucesso.")
            
        except Exception as e:
            logging.error(f"Erro ao enviar mensagem: {e}")

    def _inject_wppconnect(self):
        """Injeta a biblioteca WPPConnect no navegador."""
        try:
            # Verifica se já foi injetado
            is_injected = self.driver.execute_script("return typeof window.WPP !== 'undefined';")
            if is_injected:
                return True

            logging.info("Injetando WPPConnect...")
            
            # Caminho do arquivo baixado
            script_path = os.path.join(os.path.dirname(__file__), "wppconnect-wa.js")
            
            if not os.path.exists(script_path):
                logging.error(f"Arquivo não encontrado: {script_path}")
                return False
                
            with open(script_path, "r", encoding="utf-8") as f:
                script_content = f.read()
                
            self.driver.execute_script(script_content)
            
            # Inicializa WPP
            self.driver.execute_script("""
                WPP.webpack.inject([
                    {
                        id: 'WPPMap',
                        name: 'WPPMap',
                        source: `window.WPP.webpack.injectId = 'WPPMap';`
                    }
                ]);
                WPP.initialize();
            """)
            
            # Aguarda ficar pronto
            for _ in range(10):
                is_ready = self.driver.execute_script("return window.WPP && window.WPP.isReady;")
                if is_ready:
                    logging.info("WPPConnect injetado e pronto!")
                    return True
                time.sleep(1)
                
            logging.warning("WPPConnect injetado mas não ficou pronto a tempo.")
            return False
            
        except Exception as e:
            logging.error(f"Erro ao injetar WPPConnect: {e}")
            return False

    def send_poll(self, question, options):
        """Cria e envia uma enquete usando WPPConnect (Injeção JS)."""
        try:
            # Garante que o WPP está injetado
            if not self._inject_wppconnect():
                logging.error("Não foi possível enviar enquete: WPPConnect não disponível.")
                return

            logging.info(f"Enviando enquete via JS: '{question}'")
            
            # Pega o ID do chat ativo (o que está aberto na tela)
            # Como clicamos no contato antes, ele deve estar ativo.
            # Alternativa: Pegar o numero do contato e formatar (ex: 55119999@c.us)
            # Mas vamos tentar pegar o chat ativo primeiro.
            
            js_code = """
            (async () => {
                const chat = await WPP.chat.getActiveChat();
                if (!chat) return 'NO_CHAT';
                
                const result = await WPP.chat.sendCreatePollMessage(
                    chat.id,
                    arguments[0], // Pergunta
                    arguments[1]  // Opções
                );
                return result;
            })();
            """
            
            result = self.driver.execute_script(js_code, question, options)
            
            if result == 'NO_CHAT':
                logging.error("Nenhum chat ativo para enviar a enquete.")
            else:
                logging.info("Enquete enviada com sucesso via WPPConnect!")
                time.sleep(1) # Delay de segurança
            
        except Exception as e:
            logging.error(f"Erro ao enviar enquete via JS: {e}")

if __name__ == "__main__":
    bot = WhatsAppBot()
    try:
        bot.start()
        bot.listen_and_reply()
    except KeyboardInterrupt:
        logging.info("Bot encerrado pelo usuário.")
    except Exception as e:
        logging.error(f"Erro fatal: {e}")
