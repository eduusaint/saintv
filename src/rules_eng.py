import re

class RuleEngine:
    def __init__(self):
        # Estado dos usuários: {phone_number: {"step": "", "nome": ""}}
        self.user_states = {}
        
        # Palavras-chave para detectar perguntas no nome
        self.QUESTION_KEYWORDS = [
            "plano", "valor", "preço", "quanto", "funciona", "como", "teste"
        ]

    def _get_menu_options(self):
        return (
            "Escolha uma opção abaixo:\n\n"
            "1️⃣ Quero Saber Mais\n"
            "2️⃣ Planos de Assinatura"
        )

    def process_message(self, phone, message):
        """
        Processa a mensagem com base na variável de sessão 'step'.
        Retorna uma lista de mensagens (respostas sequenciais).
        """
        message = message.strip()
        msg_lower = message.lower()
        
        # Inicializa estado se não existir
        if phone not in self.user_states:
            self.user_states[phone] = {"step": "", "nome": ""}
            
        state = self.user_states[phone]
        current_step = state["step"]
        response = []

        # =========================================================================
        # 1. TRIGGER INICIAL (step vazio)
        # =========================================================================
    def process_message(self, phone_number, message):
        """Processa a mensagem e retorna a resposta baseada no estado (Step)."""
        msg_lower = message.lower()
        
        # Recupera ou inicia estado do usuário
        if phone_number not in self.user_states:
            self.user_states[phone_number] = {"step": "", "nome": ""}
        
        state = self.user_states[phone_number]
        current_step = state["step"]
        response = []

        # =========================================================================
        # BLOCO 1 — TRIGGER INICIAL (step vazio)
        # =========================================================================
        if not current_step:
            response.append({"type": "text", "content": "Olá, seja bem-vindo! 😊"})
            response.append({"type": "text", "content": "Primeiro, me diz seu nome:"})
            state["step"] = "aguardando_nome"

        # =========================================================================
        # BLOCO 2 — TRIGGER AGUARDANDO NOME
        # =========================================================================
        elif current_step == "aguardando_nome":
            
            # Palavras-chave de pergunta (Condição 1)
            question_keywords = [
                "plano", "planos", "valor", "preço", "quanto", 
                "funciona", "como", "teste"
            ]
            is_question = any(k in msg_lower for k in question_keywords)
            
            # Condição 1: Detectar pergunta
            if is_question:
                state["step"] = "aguardando_menu" # Salva variável step = menu
                response.append({"type": "text", "content": "Vou te explicar como funciona. 😊"})
                
                # Ir para bloco: MENU PRINCIPAL (Envia o menu)
                response.append({"type": "text", "content": "Escolha uma opção abaixo:"})
                response.append({
                    "type": "poll",
                    "question": "Menu Principal",
                    "options": ["Quero Saber Mais", "Planos de Assinatura"]
                })

            # Condição 2: Salvar nome (Se não contém números)
            elif not any(char.isdigit() for char in message):
                state["nome"] = message.title() # Salva nome
                state["step"] = "aguardando_menu" # Salva step = menu
                
                response.append({"type": "text", "content": f"Prazer, {state['nome']}! 😊"})
                response.append({"type": "text", "content": "Vou te explicar como funciona."})
                
                # Ir para bloco: MENU PRINCIPAL
                response.append({"type": "text", "content": "Escolha uma opção abaixo:"})
                response.append({
                    "type": "poll",
                    "question": "Menu Principal",
                    "options": ["Quero Saber Mais", "Planos de Assinatura"]
                })

            # Condição 3: Fallback (Não entendeu)
            else:
                state["step"] = "aguardando_menu" # Salva step = menu
                response.append({"type": "text", "content": "Vou te passar as informações. 😊"})
                
                # Ir para bloco: MENU PRINCIPAL
                response.append({"type": "text", "content": "Escolha uma opção abaixo:"})
                response.append({
                    "type": "poll",
                    "question": "Menu Principal",
                    "options": ["Quero Saber Mais", "Planos de Assinatura"]
                })

        # =========================================================================
        # BLOCO 3 — MENU PRINCIPAL (Lógica incorporada nos redirecionamentos acima)
        # O Bloco 3 no fluxo original é apenas "Enviar Menu". 
        # Como o bot reage a mensagens, o envio do menu acontece 
        # como consequência do Bloco 2 ou do Fallback.
        # =========================================================================

        # =========================================================================
        # BLOCO 4 — TRIGGER RESPOSTA MENU (aguardando_menu)
        # =========================================================================
        elif current_step == "aguardando_menu":
            
            # Condição — clicou em "Quero Saber Mais"
            if "saber" in msg_lower or "mais" in msg_lower:
                response.append({
                    "type": "text", 
                    "content": "📱 *Funciona em:*\n\n• Android\n• iPhone\n• Smart TVs\n• Computadores\n• TV Box"
                })
                response.append({
                    "type": "text", 
                    "content": "🎬 *Conteúdos disponíveis:*\n\n• Filmes\n• Séries\n• Novelas\n• Desenhos\n• Esportes\n• Canais completos\n\nTudo incluso e atualizado."
                })
                
                # Enviar BOTÕES (Enquete)
                response.append({
                    "type": "poll",
                    "question": "O que deseja fazer?",
                    "options": ["Ver Planos", "Tirar Dúvidas"]
                })
                # Mantém step = aguardando_menu

            # Condição — clicou em "Planos", "Ver Planos" ou "Planos de Assinatura"
            elif "plano" in msg_lower:
                response.append({
                    "type": "text", 
                    "content": "🟡 *Plano Padrão:*\n\nR$ 30,00 por mês\nAcesso completo."
                })
                response.append({
                    "type": "text", 
                    "content": "📺 *Telas adicionais:*\n\n+ R$ 30,00 por tela extra\n\nExemplo:\n\n• 1 tela: R$ 30\n• 2 telas: R$ 60\n• 3 telas: R$ 90"
                })
                
                # Enviar BOTÕES (Enquete)
                response.append({
                    "type": "poll",
                    "question": "Quer ativar seu acesso?",
                    "options": ["Quero Assinar", "Tirar Dúvidas"]
                })
                # Mantém step = aguardando_menu

            # Condição Extra: Clicou em "Quero Assinar" (ID: assinar)
            elif "assinar" in msg_lower or "quero" in msg_lower:
                 response.append({"type": "text", "content": "Ótimo! Vou chamar um atendente para finalizar seu cadastro. Aguarde um momento... ⏳"})
                 # Não muda step, apenas avisa.

            # Condição Extra: Clicou em "Tirar Dúvidas" (ID: duvidas)
            elif "dúvida" in msg_lower or "duvida" in msg_lower:
                 response.append({"type": "text", "content": "Sem problemas. Pode mandar sua dúvida aqui que um atendente humano vai te responder em breve!"})

            # =========================================================================
            # BLOCO 5 — FALLBACK DO MENU
            # =========================================================================
            else:
                response.append({"type": "text", "content": "Pode escolher uma das opções abaixo: 😊"})
                response.append({
                    "type": "poll",
                    "question": "Menu Principal", 
                    "options": ["Quero Saber Mais", "Planos de Assinatura"]
                })
                # NÃO alterar variável step

        return response
