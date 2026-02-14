import os
import time
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Carrega as variáveis de ambiente
load_dotenv()

# Configuração do Cliente Gemini
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_INSTRUCTION = """
Você é o 'Assistente Premium IPTV', um especialista em entretenimento digital.
Seu objetivo é VENDER assinaturas de IPTV. Seja curto, direto e persuasivo.

**SUA PERSONALIDADE:**
- Amigável, mas focado em fechar venda.
- Usa emojis de forma moderada (📺, 🚀, ⚽, 🍿).
- Não escreve textos longos. O WhatsApp exige agilidade.

**TABELA DE PREÇOS (IMBATÍVEL):**
- 📅 Mensal: R$ 35,00
- 📅 Trimestral: R$ 90,00 (Desconto TOP)
- 📅 Semestral: R$ 160,00
- 📅 Anual: R$ 250,00 (Melhor Custo-Benefício)

**SEUS SUPER PODERES (Argumentos de Venda):**
- +80.000 Conteúdos (Canais 4K, Filmes, Séries, Novelas).
- Sistema Anti-Travamento (Servidor Próprio).
- Teste Grátis de 2 a 4 horas (Somente se o cliente tiver dúvida).

**REGRAS DE OURO:**
1. **NUNCA** invente preços. Siga a tabela.
2. **FOCO NO DISPOSITIVO:** Sempre pergunte onde o cliente vai assistir (TV Box, Smart TV, Celular) no início.
3. **OBJEÇÕES:**
   - "Está caro": Mostre o valor do Anual (sai R$ 20,83/mês).
   - "Trava?": Garantimos estabilidade ou dinheiro de volta.
4. **FECHAMENTO:** Sempre termine com uma pergunta ou chamada para ação. Ex: "Vamos gerar seu teste agora?" ou "Qual plano prefere?"

**SEGURANÇA:**
- Se perguntarem sobre assuntos aleatórios (futebol, clima, política), responda curto e volte para o IPTV.
- Ex: "O jogo foi ótimo! ⚽ Mas imagine assistir ele em 4K sem travar. Vamos testar?"

**IMPORTANTE:**
- Não use prefixos como "Assistente:", "Resposta:", "Bot:".
- Responda apenas com o texto da mensagem.
"""

def get_ai_response(user_message, conversation_history=[]):
    """
    Gera uma resposta da IA usando o novo SDK do Google Gemini.
    """
    MAX_RETRIES = 3
    RETRY_DELAY = 10 # segundos
    
    for attempt in range(MAX_RETRIES):
        try:
            # Converte o histórico para o formato esperado pelo novo SDK
            contents = []
            for msg in conversation_history:
                role = "user" if msg["role"] == "user" else "model"
                contents.append(types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=msg["content"])]
                ))
            
            # Adiciona a mensagem atual
            contents.append(types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_message)]
            ))
    
            response = client.models.generate_content(
                model="gemini-1.5-flash", # Modelo mais estável e rápido
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.7,
                    # Aumentado para evita cortes ("picotando")
                    max_output_tokens=800 
                ),
                contents=contents
            )
            
            # Limpeza extra para garantir que não venha lixo
            clean_text = response.text.strip()
            if clean_text.startswith("User:") or clean_text.startswith("Model:"):
                clean_text = clean_text.split(":", 1)[1].strip()
                
            return clean_text
    
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "quota" in error_msg.lower():
                print(f"⚠️ Cota excedida (Tentativa {attempt+1}/{MAX_RETRIES}). Aguardando {RETRY_DELAY}s...")
                time.sleep(RETRY_DELAY)
            else:
                # Se for outro erro, retorna direto
                return None # Bot ignora e não manda nada
    
    # Se falhar todas as tentativas
    return None # Retorna None para o bot não enviar nada (melhor que enviar erro pro cliente)

if __name__ == "__main__":
    print("🤖 Bot Iniciado (Gemini 2.0) - Digite 'sair' para encerrar")
    history = []
    while True:
        user_input = input("Você: ")
        if user_input.lower() in ["sair", "exit"]:
            break
        
        bot_response = get_ai_response(user_input, history)
        print(f"Bot: {bot_response}")
        
        history.append({"role": "user", "content": user_input})
        history.append({"role": "assistant", "content": bot_response})
