# Arquivo: chatbot.py

import customtkinter as ctk

# --- Definição das Cores ---
ACCENT_BLUE = "#00ADFF"  # Azul Claro Vibrante (Botões e Destaques)
DARK_TEXT = "black"      # Preto (Textos principais)
CHAT_BG = "#F0F0F0"      # Cinza Claro (Fundo do chat display)
WHITE_CARD = "white"     # Branco (Fundo da área de mensagens)


# A janela do chatbot DEVE herdar de CTkToplevel para ser uma janela separada
class ChatbotWindow(ctk.CTkToplevel):
    # Aceita os argumentos passados pelo Dashboard (CORREÇÃO DE TypeError)
    def __init__(self, master, username=None, user_email=None): 
        super().__init__(master)
        
        self.username = username
        self.user_email = user_email
        
        self.title("Chatbot APRENDA+")
        self.geometry("500x550")
        self.resizable(False, False) 
        self.transient(master) # Mantém na frente da janela principal
        
        # Garante o modo de aparência 'light' para o card branco
        ctk.set_appearance_mode("light")
        self.configure(fg_color=WHITE_CARD) # Fundo da janela

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1) # Linha 0 (Display) cresce
        
        # --- 1. Área de Exibição de Mensagens (Display) ---
        self.message_frame = ctk.CTkFrame(self, fg_color=WHITE_CARD)
        self.message_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 5))
        self.message_frame.grid_rowconfigure(0, weight=1)
        self.message_frame.grid_columnconfigure(0, weight=1)
        
        # Textbox para exibir as mensagens (Scrollable)
        self.chat_display = ctk.CTkTextbox(self.message_frame, 
                                           wrap="word", 
                                           state="disabled", 
                                           fg_color=CHAT_BG,
                                           text_color=DARK_TEXT,
                                           font=ctk.CTkFont(size=14))
        self.chat_display.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # --- 2. Área de Entrada do Usuário ---
        self.input_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.input_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(5, 10))
        self.input_frame.grid_columnconfigure(0, weight=1)

        self.user_input = ctk.CTkEntry(self.input_frame, 
                                       placeholder_text="Digite sua pergunta...", 
                                       fg_color=CHAT_BG,
                                       text_color=DARK_TEXT,
                                       font=ctk.CTkFont(size=14))
        self.user_input.grid(row=0, column=0, sticky="ew", padx=(0, 10), ipady=5)
        # Permite enviar com a tecla Enter
        self.user_input.bind("<Return>", self.send_message_event)
        
        self.send_button = ctk.CTkButton(self.input_frame, 
                                         text="Enviar", 
                                         command=self.send_message, 
                                         fg_color=ACCENT_BLUE, 
                                         hover_color="#0080C0")
        self.send_button.grid(row=0, column=1, sticky="e")
        
        # Inicia a interação com uma mensagem de boas-vindas
        self.display_message("bot", f"Olá, {self.username}! Eu sou o Chatbot do APRENDA+. Em que posso te ajudar com suas informações acadêmicas hoje?")

        # Garante o foco na janela e o bloqueio de outras interações
        self.grab_set() 
        self.focus()
        
    # --- Métodos de Lógica do Chat ---

    def display_message(self, sender, message):
        """Adiciona uma nova mensagem ao display do chat."""
        self.chat_display.configure(state="normal")
        
        if sender == "user":
            formatted_message = f"\nVocê: {message}"
            color = "blue"
        elif sender == "bot":
            formatted_message = f"\nChatbot: {message}"
            color = "green"
        else:
            formatted_message = f"\n[{sender}]: {message}"
            color = "gray"
            
        self.chat_display.insert("end", formatted_message)
        # Adiciona tags para formatação de cores (opcional, mas melhora o visual)
        # Nota: CustomTkinter usa cores padrão para tags de texto.
        
        self.chat_display.configure(state="disabled")
        self.chat_display.see("end") # Rola para a última mensagem

    def send_message(self):
        """Processa o envio da mensagem do usuário."""
        user_text = self.user_input.get().strip()
        if user_text:
            self.display_message("user", user_text)
            self.user_input.delete(0, "end")
            
            # Chama a função de resposta
            response = self.get_bot_response(user_text)
            # Atraso para simular o processamento da IA
            self.after(500, lambda: self.display_message("bot", response))

    def send_message_event(self, event):
        """Permite enviar a mensagem pressionando Enter."""
        self.send_message()

    def get_bot_response(self, text):
        """Lógica de resposta simples do chatbot (Simulação)."""
        text_lower = text.lower()
        
        if "nota" in text_lower or "media" in text_lower:
            return "Para verificar suas notas e média geral, acesse a 'Visão Geral' no painel principal. Lá você encontrará seu desempenho atualizado."
        elif "turma" in text_lower or "disciplina" in text_lower:
            return "As informações sobre turmas e disciplinas estão na seção 'Gerenciar Turmas' (apenas para Professores) ou na lista de atividades para Alunos."
        elif "atividade" in text_lower or "pim" in text_lower:
            return "Você pode conferir o status e a descrição de todas as atividades na lista 'Todas as Atividades do Semestre' na sua Visão Geral."
        elif "email" in text_lower:
            return f"Seu email de login é: {self.user_email}. Quer que eu verifique algo relacionado à sua conta?"
        elif "quem" in text_lower or "o que voce faz" in text_lower:
            return "Eu sou o assistente virtual do APRENDA+, e minha função é ajudar você a navegar no sistema e encontrar informações rápidas sobre suas notas, turmas e atividades."
        elif "sair" in text_lower or "fechar" in text_lower or "tchau" in text_lower:
            # Fecha a janela do chatbot após a resposta
            self.after(1000, self.destroy)
            return "Até logo! Lembre-se de me consultar se precisar de ajuda com o sistema APRENDA+."
        else:
            return "Desculpe, ainda estou aprendendo. Tente perguntar sobre 'notas', 'atividades' ou 'turmas'!"


if __name__ == "__main__":
    # Para executar o chatbot de forma independente
    import customtkinter as ctk
    
    # Cria a janela raiz
    root = ctk.CTk()
    root.title("APRENDA+ - Chatbot Standalone")
    root.geometry("500x550")
    root.resizable(False, False)
    
    # Valores padrão para execução independente
    username = "Usuário"  # Você pode alterar ou pedir input
    user_email = "usuario@exemplo.com"  # Você pode alterar ou pedir input
    
    # Cria a janela do chatbot
    chatbot = ChatbotWindow(root, username=username, user_email=user_email)
    
    # Inicia o loop principal
    root.mainloop()