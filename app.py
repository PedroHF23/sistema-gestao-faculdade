# Arquivo: app.py

import customtkinter as ctk
from storage import add_user, check_login, load_data, save_data 
from tkinter import messagebox
from dashboard import Dashboard 
from atividades import AtividadesWindow 
from turmas import TurmasWindow 
from alunos import AlunosWindow 
from chatbot import ChatbotWindow 

# --- Definição das Cores e Fontes ---
BLUE_BG = "#004d99"      # Azul Escuro Profundo (Fundo principal)
WHITE_CARD = "white"     # Branco Puro (Fundo do card de Login/Cadastro)
ACCENT_BLUE = "#00ADFF"  # Azul Claro Vibrante (Destaques e Botões)
DARK_TEXT = "black"      # Preto (Textos principais)
LIGHT_TEXT = "#333333"   # Cinza Escuro (Rótulos dos campos)
ENTRY_BG = "#F0F0F0"     # Fundo Cinza Claro para as caixas de texto

# Tenta usar uma fonte limpa e moderna. Se não estiver disponível, usa a padrão.
LOGO_FONT_FAMILY = "Verdana" 
LOGO_FONT_SIZE = 36


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("APRENDA+ - Sistema de Gestão Acadêmica")
        self.geometry("900x600")
        
        ctk.set_appearance_mode("light") 
        ctk.set_default_color_theme("blue")
        
        self.current_frame = None
        
        self.logged_in_username = None
        self.logged_in_user_type = None
        self.logged_in_user_email = None
        
        self.configure(fg_color=BLUE_BG) 
        
        load_data() 
        
        self.show_login_cadastro_screen()

    def switch_frame(self, new_frame_class, **kwargs):
        """Alterna entre as telas principais."""
        if self.current_frame:
            self.current_frame.destroy()
            
        self.current_frame = new_frame_class(self, **kwargs)
        self.current_frame.grid(row=0, column=0, sticky="nsew")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    # ... (Funções show_login_cadastro_screen, show_dashboard, logout, try_login permanecem iguais)
    def show_login_cadastro_screen(self):
        """Exibe a tela principal com Login e Cadastro."""
        self.switch_frame(LoginCadastroFrame, fg_color=BLUE_BG) 
        
    def show_dashboard(self):
        """Exibe o Dashboard após um login bem-sucedido."""
        self.switch_frame(
            Dashboard, 
            username=self.logged_in_username, 
            user_type=self.logged_in_user_type,
            user_email=self.logged_in_user_email,
            logout_func=self.logout
        )

    def logout(self):
        """Limpa o estado do usuário e retorna à tela de login."""
        self.logged_in_username = None
        self.logged_in_user_type = None
        self.logged_in_user_email = None
        self.show_login_cadastro_screen()

    def try_login(self, email, password):
        """Tenta autenticar o usuário."""
        user_info = check_login(email, password)
        
        if user_info:
            self.logged_in_username = user_info['nome']
            self.logged_in_user_type = user_info['type']
            self.logged_in_user_email = user_info['email']
            messagebox.showinfo("Sucesso", f"Login realizado com sucesso! Bem-vindo(a), {self.logged_in_username}.")
            self.show_dashboard()
        else:
            messagebox.showerror("Erro de Login", "Email ou senha inválidos.")


class LoginCadastroFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs) 
        self.master = master
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.login_form = LoginForm(self, master.try_login, width=400, height=480, corner_radius=20)
        self.login_form.grid(row=0, column=0, padx=20, pady=20, sticky="") 

    def switch_to_cadastro(self):
        self.login_form.grid_forget()
        self.cadastro_form = CadastroForm(self, self.master.show_login_cadastro_screen, width=450, height=600, corner_radius=20)
        self.cadastro_form.grid(row=0, column=0, padx=20, pady=20, sticky="")
        
    def switch_to_login(self):
        self.cadastro_form.grid_forget()
        self.login_form = LoginForm(self, self.master.try_login, width=400, height=480, corner_radius=20)
        self.login_form.grid(row=0, column=0, padx=20, pady=20, sticky="")


class LoginForm(ctk.CTkFrame):
    def __init__(self, master, login_command, **kwargs):
        super().__init__(master, fg_color=WHITE_CARD, **kwargs) 
        self.grid_columnconfigure(0, weight=1)
        
        # --- LOGO ESTILIZADA NOVA FONTE ---
        ctk.CTkLabel(self, 
                     text="APRENDA+", 
                     font=ctk.CTkFont(family=LOGO_FONT_FAMILY, size=LOGO_FONT_SIZE, weight="bold"), 
                     text_color=ACCENT_BLUE).grid(row=0, column=0, pady=(30, 10))
        
        # Título "Entrar" (Sub-título)
        ctk.CTkLabel(self, text="Acesse sua conta", font=ctk.CTkFont(size=18, weight="bold"), text_color=DARK_TEXT).grid(row=1, column=0, pady=(0, 40))


        # Rótulo Email
        ctk.CTkLabel(self, text="Email:", text_color=LIGHT_TEXT, font=ctk.CTkFont(size=14, weight="bold")).grid(row=2, column=0, padx=60, sticky="w")
        
        # Campo de Entrada Email (Caixa)
        self.email_entry = ctk.CTkEntry(self, 
                                        placeholder_text="seu.email@exemplo.com", 
                                        width=280, 
                                        fg_color=ENTRY_BG, 
                                        text_color=DARK_TEXT, 
                                        border_color="#CCCCCC",
                                        border_width=1,
                                        font=ctk.CTkFont(size=16))
        self.email_entry.grid(row=3, column=0, padx=60, pady=(5, 30), ipady=5, sticky="ew")

        # Rótulo Senha
        ctk.CTkLabel(self, text="Senha:", text_color=LIGHT_TEXT, font=ctk.CTkFont(size=14, weight="bold")).grid(row=4, column=0, padx=60, sticky="w")
        
        # Campo de Entrada Senha (Caixa)
        self.password_entry = ctk.CTkEntry(self, 
                                           placeholder_text="********", 
                                           show="*", 
                                           width=280, 
                                           fg_color=ENTRY_BG, 
                                           text_color=DARK_TEXT, 
                                           border_color="#CCCCCC",
                                           border_width=1,
                                           font=ctk.CTkFont(size=16))
        self.password_entry.grid(row=5, column=0, padx=60, pady=(5, 50), ipady=5, sticky="ew")
        self.password_entry.bind("<Return>", lambda event: self.submit_login(login_command))

        # Botão "FAZER LOGIN" (Azul)
        self.login_button = ctk.CTkButton(self, text="FAZER LOGIN", command=lambda: self.submit_login(login_command), 
                                          fg_color=ACCENT_BLUE, hover_color="#0080C0", text_color="white", 
                                          font=ctk.CTkFont(size=16, weight="bold"), height=45)
        self.login_button.grid(row=6, column=0, padx=60, pady=(0, 20), sticky="ew")
        
        # Botão Cadastro 
        ctk.CTkButton(self, text="CADASTRAR", command=master.switch_to_cadastro, 
                      fg_color="transparent", hover_color="#EEEEEE", text_color="red", 
                      font=ctk.CTkFont(size=14, weight="bold", underline=True)).grid(row=7, column=0, padx=60, pady=(0, 30))

    def submit_login(self, login_command):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not email or not password:
            messagebox.showwarning("Aviso", "Preencha todos os campos.")
            return

        login_command(email, password)


class CadastroForm(ctk.CTkFrame):
    def __init__(self, master, go_back_command, **kwargs):
        super().__init__(master, fg_color=WHITE_CARD, **kwargs) 
        self.grid_columnconfigure(0, weight=1)
        
        # Logo e Título
        ctk.CTkLabel(self, 
                     text="APRENDA+", 
                     font=ctk.CTkFont(family=LOGO_FONT_FAMILY, size=30, weight="bold"), 
                     text_color=ACCENT_BLUE).grid(row=0, column=0, pady=(20, 0))
        ctk.CTkLabel(self, text="Cadastrar Nova Conta", font=ctk.CTkFont(size=16, weight="bold"), text_color=DARK_TEXT).grid(row=1, column=0, pady=(0, 20))


        # Nome
        ctk.CTkLabel(self, text="Nome Completo:", text_color=LIGHT_TEXT, font=ctk.CTkFont(size=14, weight="bold")).grid(row=2, column=0, padx=60, sticky="w")
        self.nome_entry = ctk.CTkEntry(self, placeholder_text="", width=330, fg_color=ENTRY_BG, text_color=DARK_TEXT, border_color="#CCCCCC", border_width=1, font=ctk.CTkFont(size=16))
        self.nome_entry.grid(row=3, column=0, padx=60, pady=(5, 15), ipady=5, sticky="ew")
        
        # Email
        ctk.CTkLabel(self, text="Email:", text_color=LIGHT_TEXT, font=ctk.CTkFont(size=14, weight="bold")).grid(row=4, column=0, padx=60, sticky="w")
        self.email_entry = ctk.CTkEntry(self, placeholder_text="", width=330, fg_color=ENTRY_BG, text_color=DARK_TEXT, border_color="#CCCCCC", border_width=1, font=ctk.CTkFont(size=16))
        self.email_entry.grid(row=5, column=0, padx=60, pady=(5, 15), ipady=5, sticky="ew")
        
        # Senha
        ctk.CTkLabel(self, text="Senha:", text_color=LIGHT_TEXT, font=ctk.CTkFont(size=14, weight="bold")).grid(row=6, column=0, padx=60, sticky="w")
        self.password_entry = ctk.CTkEntry(self, placeholder_text="", show="*", width=330, fg_color=ENTRY_BG, text_color=DARK_TEXT, border_color="#CCCCCC", border_width=1, font=ctk.CTkFont(size=16))
        self.password_entry.grid(row=7, column=0, padx=60, pady=(5, 15), ipady=5, sticky="ew")

        # Tipo de Usuário
        ctk.CTkLabel(self, text="Tipo de Usuário:", text_color=DARK_TEXT, font=ctk.CTkFont(size=14, weight="bold")).grid(row=8, column=0, padx=60, pady=(10, 0), sticky="w")
        self.user_type_var = ctk.StringVar(value="aluno")
        self.aluno_radio = ctk.CTkRadioButton(self, text="Aluno", variable=self.user_type_var, value="aluno", command=self.toggle_ra_entry, text_color=DARK_TEXT, fg_color=ACCENT_BLUE, hover_color="#0080C0")
        self.prof_radio = ctk.CTkRadioButton(self, text="Professor", variable=self.user_type_var, value="professor", command=self.toggle_ra_entry, text_color=DARK_TEXT, fg_color=ACCENT_BLUE, hover_color="#0080C0")
        self.aluno_radio.grid(row=9, column=0, padx=(60, 0), sticky="w")
        self.prof_radio.grid(row=9, column=0, padx=(180, 0), sticky="w") 

        # RA (Apenas para Aluno)
        self.ra_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.ra_frame.grid(row=10, column=0, sticky="ew", padx=60)
        self.ra_frame.grid_columnconfigure(0, weight=1)
        
        self.ra_label = ctk.CTkLabel(self.ra_frame, text="RA (Registro Acadêmico):", text_color=DARK_TEXT, font=ctk.CTkFont(size=14, weight="bold"))
        self.ra_label.grid(row=0, column=0, pady=(10, 0), sticky="w")
        self.ra_entry = ctk.CTkEntry(self.ra_frame, placeholder_text="", width=330, fg_color=ENTRY_BG, text_color=DARK_TEXT, border_color="#CCCCCC", border_width=1, font=ctk.CTkFont(size=16))
        self.ra_entry.grid(row=1, column=0, pady=(5, 30), ipady=5, sticky="ew")
        
        self.toggle_ra_entry() 
        
        # Botão Cadastro
        ctk.CTkButton(self, text="CONCLUIR CADASTRO", command=self.submit_cadastro, 
                      fg_color="green", hover_color="#008800", text_color="white", 
                      font=ctk.CTkFont(size=16, weight="bold"), height=45).grid(row=11, column=0, padx=60, pady=(0, 10), sticky="ew")

        # Botão Voltar
        ctk.CTkButton(self, text="VOLTAR AO LOGIN", command=go_back_command, 
                      fg_color="transparent", hover_color="#EEEEEE", text_color="red", 
                      font=ctk.CTkFont(size=14, weight="bold", underline=True)).grid(row=12, column=0, padx=60, pady=(0, 20))


    def toggle_ra_entry(self):
        """Alterna a visibilidade do campo RA com base no tipo de usuário."""
        if self.user_type_var.get() == "professor":
            self.ra_frame.grid_forget()
        else:
            self.ra_frame.grid(row=10, column=0, sticky="ew", padx=60)

    def submit_cadastro(self):
        nome = self.nome_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        user_type = self.user_type_var.get()
        ra = self.ra_entry.get().strip() if user_type == "aluno" else None

        if not nome or not email or not password:
            messagebox.showwarning("Aviso", "Nome, Email e Senha são obrigatórios.")
            return

        if user_type == "aluno" and not ra and self.user_type_var.get() == "aluno":
            messagebox.showwarning("Aviso", "O Registro Acadêmico (RA) é obrigatório para Alunos.")
            return
            
        result = add_user(nome, email, password, user_type, ra)
        
        if result is True:
            messagebox.showinfo("Sucesso", "Cadastro realizado! Faça login para continuar.")
            self.master.switch_to_login()
        else:
            messagebox.showerror("Erro de Cadastro", result)


if __name__ == "__main__":
    app = App()
    app.mainloop()