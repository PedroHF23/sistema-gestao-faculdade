# Arquivo: dashboard.py

import customtkinter as ctk
from storage import list_alunos, list_turmas, list_atividades, calcular_media_e_status 
from alunos import AlunosWindow 
from chatbot import ChatbotWindow 
from atividades import AtividadesWindow 
from turmas import TurmasWindow 
from tkinter import messagebox

# --- Definição das Cores ---
BLUE_BG = "#004d99"      # Azul Escuro Profundo (Fundo principal)
ACCENT_BLUE = "#00ADFF"  # Azul Claro Vibrante (Sidebar)
DARK_TEXT = "black"      # Preto (Textos principais)
LIGHT_GRAY = "#DDDDDD"   # Cinza Claro (Hover de botões)
CARD_BG = "#F0F0F0"      # Fundo dos cards de estatísticas


class Dashboard(ctk.CTkFrame):
    def __init__(self, master, username, user_type, user_email, logout_func, **kwargs):
        super().__init__(master, **kwargs)
        self.username = username
        self.user_type = user_type        
        self.user_email = user_email       
        self.logout_func = logout_func
        
        self.current_content_frame = None
        self.chatbot_window_ref = None # Referência para a janela flutuante do Chatbot

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self._setup_sidebar()

        self.main_area = ctk.CTkFrame(self, fg_color="white") 
        self.main_area.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(0, weight=1)
        
        self.show_overview()


    def _setup_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=220, fg_color=ACCENT_BLUE, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(8, weight=1) 
        
        # Logo e Saudação
        ctk.CTkLabel(
            self.sidebar, 
            text=f"APRENDA+ \nOlá, {self.username}", 
            font=ctk.CTkFont(size=18, weight="bold"), 
            text_color="white"
        ).grid(row=1, column=0, padx=20, pady=20)

        def create_nav_button(text, row, command):
            ctk.CTkButton(
                self.sidebar, 
                text=text, 
                command=command,
                fg_color="white",            
                text_color="black",         
                hover_color=LIGHT_GRAY      
            ).grid(row=row, column=0, padx=20, pady=(10, 5), sticky="ew")

        # Botões de Navegação
        create_nav_button("Visão Geral", 2, self.show_overview)
        
        row_counter = 3
        
        if self.user_type == "professor":
            create_nav_button("Lançar Notas", row_counter, self.show_alunos_manager) 
            row_counter += 1
            create_nav_button("Gerenciar Turmas", row_counter, self.show_turmas_manager) 
            row_counter += 1
            create_nav_button("Gerenciar Atividades", row_counter, self.show_atividades_manager)
            row_counter += 1
        
        # Botão do Chatbot - Chama a função para abrir a janela flutuante
        create_nav_button("Chatbot", row_counter, self.open_chatbot_window)
        
        # Botão Sair
        ctk.CTkButton(
            self.sidebar, 
            text="Sair", 
            command=self.logout_func,
            fg_color="#CC0000", 
            hover_color="#990000"
        ).grid(row=9, column=0, padx=20, pady=(10, 20), sticky="s")


    def switch_content(self, new_frame_class, **kwargs):
        """Troca o frame dentro da área principal (self.main_area)."""
        if self.current_content_frame is not None:
            self.current_content_frame.destroy()

        self.current_content_frame = new_frame_class(master=self.main_area, **kwargs)
        self.current_content_frame.grid(row=0, column=0, sticky="nsew")


    def show_overview(self):
        """Exibe a tela principal."""
        if self.current_content_frame:
            self.current_content_frame.destroy()
            
        overview_content = ctk.CTkScrollableFrame(self.main_area, fg_color="white") 
        overview_content.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        overview_content.grid_columnconfigure(0, weight=1)
        self.current_content_frame = overview_content

        ctk.CTkLabel(overview_content, text=f"Bem-vindo(a), {self.username}!", 
                     font=ctk.CTkFont(size=24, weight="bold"), text_color="black").grid(row=0, column=0, pady=(20, 30))
        
        if self.user_type == "professor":
            self._show_professor_stats(overview_content)
        else: 
            self._show_aluno_grades(overview_content)


    def _show_professor_stats(self, parent_frame):
        """Exibe os cartões de estatísticas para o professor."""
        
        stats_frame = ctk.CTkFrame(parent_frame, fg_color="transparent")
        stats_frame.grid(row=1, column=0, sticky="ew", pady=(0, 20), padx=20)
        stats_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        try:
            alunos = list_alunos()
            turmas = list_turmas()
            atividades = list_atividades() 

            ctk.CTkLabel(stats_frame, text=f"Alunos\n{len(alunos)}", text_color="black", fg_color=CARD_BG).grid(row=0, column=0, padx=10, pady=5, sticky="nsew")
            ctk.CTkLabel(stats_frame, text=f"Turmas\n{len(turmas)}", text_color="black", fg_color=CARD_BG).grid(row=0, column=1, padx=10, pady=5, sticky="nsew")
            ctk.CTkLabel(stats_frame, text=f"Atividades\n{len(atividades)}", text_color="black", fg_color=CARD_BG).grid(row=0, column=2, padx=10, pady=5, sticky="nsew")
        except Exception:
              ctk.CTkLabel(stats_frame, text=f"Erro ao carregar dados.", text_color="red").grid(row=0, column=0, columnspan=3, pady=20)

    
    def _show_aluno_grades(self, parent_frame):
        """Exibe as notas, média do aluno, e a lista de atividades disponíveis."""
        
        ctk.CTkLabel(parent_frame, text="Seu Desempenho Acadêmico:", 
                     font=ctk.CTkFont(size=20, weight="bold"), text_color=ACCENT_BLUE).grid(row=1, column=0, pady=(10, 20))
        
        dados_aluno = calcular_media_e_status(self.user_email)
        
        if not isinstance(dados_aluno, dict):
            dados_aluno = {"media": "N/A", "status": "Dados não encontrados", "aprovado": False, "notas": {}}

        media_value = dados_aluno.get('media', 'N/A')
        status_value = dados_aluno.get('status', 'Dados não encontrados')
        aprovado = dados_aluno.get('aprovado', False)

        media_text = f"Média Geral (NP1, NP2, PIM): {media_value}"
        status_color = "green" if aprovado else "red"
        status_text = f"Status: {status_value} (Média de Aprovação: 7.0)"
        
        ctk.CTkLabel(parent_frame, text=media_text, 
                     font=ctk.CTkFont(size=18, weight="bold"), text_color="black").grid(row=2, column=0, pady=5)
        ctk.CTkLabel(parent_frame, text=status_text, 
                     font=ctk.CTkFont(size=14, weight="bold"), text_color=status_color).grid(row=3, column=0, pady=(5, 20))

        ctk.CTkLabel(parent_frame, text="Notas por Atividade:", 
                     font=ctk.CTkFont(size=16, weight="bold"), text_color="black").grid(row=4, column=0, pady=(20, 10))

        if dados_aluno.get("notas"):
            row_count = 5
            for atividade, nota in dados_aluno["notas"].items():
                ctk.CTkLabel(parent_frame, text=f"• {atividade}: {nota}", text_color="black").grid(row=row_count, column=0, sticky="w", padx=50)
                row_count += 1
        else:
            ctk.CTkLabel(parent_frame, text="Nenhuma nota lançada ainda.", text_color="gray").grid(row=5, column=0, pady=10)


        ctk.CTkLabel(parent_frame, text="Todas as Atividades do Semestre:", 
                     font=ctk.CTkFont(size=20, weight="bold"), text_color=ACCENT_BLUE).grid(row=10, column=0, pady=(40, 15))
        
        ctk.CTkLabel(parent_frame, text="Consulte as tarefas e informações para cada avaliação:", 
                     font=ctk.CTkFont(size=14), text_color="black").grid(row=11, column=0, pady=(0, 10))

        atividades = list_atividades()
        
        if atividades:
            row_count = 12
            for ativ in atividades:
                nome = ativ.get('nome', 'N/A')
                desc = ativ.get('descricao', 'Sem descrição.')
                
                card_frame = ctk.CTkFrame(parent_frame, fg_color=CARD_BG)
                card_frame.grid(row=row_count, column=0, sticky="ew", padx=20, pady=5)
                card_frame.grid_columnconfigure(0, weight=1)
                
                ctk.CTkLabel(card_frame, text=f"📝 {nome} (ID {ativ.get('id', 'N/A')})", 
                              font=ctk.CTkFont(size=16, weight="bold"), text_color=ACCENT_BLUE).grid(row=0, column=0, sticky="w", padx=15, pady=(10, 0))
                
                ctk.CTkLabel(card_frame, text=desc, 
                              text_color="black", wraplength=700, justify="left").grid(row=1, column=0, sticky="w", padx=15, pady=(0, 10))
                
                row_count += 1
        else:
            ctk.CTkLabel(parent_frame, text="Nenhuma atividade cadastrada.", text_color="gray").grid(row=12, column=0, pady=10)


    # --- Funções de Navegação para CTkFrames ---
    def show_alunos_manager(self):
        """Troca para a tela de gerenciamento de Alunos (Lançamento de Notas)."""
        if self.user_type == "professor":
            self.switch_content(AlunosWindow, go_back_func=self.show_overview)
        else:
            messagebox.showwarning("Acesso Negado", "Você não tem permissão para acessar esta área.")


    def show_turmas_manager(self):
        """Troca para a tela de gerenciamento de Turmas."""
        if self.user_type == "professor":
            self.switch_content(TurmasWindow, go_back_func=self.show_overview)
        else:
            messagebox.showwarning("Acesso Negado", "Você não tem permissão para acessar esta área.")
            
            
    def show_atividades_manager(self):
        """Troca para a tela de gerenciamento de Atividades."""
        if self.user_type == "professor":
            self.switch_content(AtividadesWindow, go_back_func=self.show_overview)
        else:
            messagebox.showwarning("Acesso Negado", "Você não tem permissão para acessar esta área.")

    
    # --- FUNÇÃO CORRIGIDA PARA O CHATBOT (CTkToplevel) ---
    def open_chatbot_window(self):
        """Abre o Chatbot em uma janela flutuante (CTkToplevel)."""
        
        # 1. Inicializa a referência da janela se ainda não existir
        if not hasattr(self, "chatbot_window_ref"):
            self.chatbot_window_ref = None

        # 2. Verifica se a janela existe E se foi destruída
        if self.chatbot_window_ref is None or not self.chatbot_window_ref.winfo_exists():
            
            # 3. Cria a nova janela flutuante
            self.chatbot_window_ref = ChatbotWindow(
                self.master, 
                username=self.username, 
                user_email=self.user_email
            )
            
            # Foca na nova janela (Adiciona um pequeno atraso para garantir que a janela apareça)
            self.chatbot_window_ref.after(100, self.chatbot_window_ref.focus) 
        else:
            # Se já estiver aberta, apenas traz para a frente
            self.chatbot_window_ref.focus()