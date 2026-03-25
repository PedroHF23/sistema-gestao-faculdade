import customtkinter as ctk
from storage import add_user, validate_user # Agora usam hash de senha
from tkinter import messagebox

class LoginWindow(ctk.CTkFrame):
    def __init__(self, master, on_login_success=None):
        super().__init__(master, fg_color="white")
        self.master = master
        self.on_login_success = on_login_success

        self.grid_rowconfigure((0, 2), weight=1)
        self.grid_columnconfigure((0, 2), weight=1)

        main_content = ctk.CTkFrame(self, fg_color="transparent")
        main_content.grid(row=1, column=1, padx=20, pady=20, sticky="nsew")
        main_content.grid_rowconfigure(2, weight=1)
        main_content.grid_columnconfigure(0, weight=1)

        title_frame = ctk.CTkFrame(main_content, fg_color="#00ADFF", corner_radius=10)
        title_frame.grid(row=0, column=0, pady=(20, 10), sticky="ew")
        title_frame.grid_columnconfigure(0, weight=1)
        
        logo_container = ctk.CTkFrame(title_frame, fg_color="#00ADFF")
        logo_container.grid(row=0, column=0, pady=25) # Aumentei o PADY para mais espaço
        
        font_logo = ctk.CTkFont(family="Arial Black", size=30, weight="bold")
        ctk.CTkLabel(logo_container, text="APRENDA+", font=font_logo, text_color="white").pack(padx=20)


        self.form_frame = ctk.CTkFrame(main_content, fg_color="#F0F0F0")
        # Ajustei o PADY/PADX para dar mais espaço ao formulário
        self.form_frame.grid(row=1, column=0, sticky="ew", padx=50, pady=(30, 40)) 
        self.form_frame.grid_columnconfigure(0, weight=1)
        
        self.mode = ctk.StringVar(value="Login")
        
        ctk.CTkSegmentedButton(
            self.form_frame, 
            values=["Login", "Cadastro"], 
            variable=self.mode, 
            command=self._switch_mode,
            fg_color="white", 
            selected_color="#00ADFF", 
            selected_hover_color="#007FAD",
            text_color="black"
        ).grid(row=0, column=0, padx=30, pady=(20, 10), sticky="ew")

        self.widgets = {} 
        self._build_login_widgets()


    def _clear_widgets(self):
        """Remove todos os widgets do formulário, garantindo que o erro 'destroy' não ocorra."""
        for widget in self.widgets.values():
            widget.destroy()
        self.widgets = {}
        
    def _build_login_widgets(self):
        """Cria e exibe os widgets para o modo Login."""
        self._clear_widgets()
        
        self.widgets['email_label'] = ctk.CTkLabel(self.form_frame, text="E-mail:", text_color="black")
        self.widgets['email_label'].grid(row=1, column=0, padx=30, pady=(10, 0), sticky="w")
        
        self.widgets['email_entry'] = ctk.CTkEntry(self.form_frame, placeholder_text="seu.email@exemplo.com")
        self.widgets['email_entry'].grid(row=2, column=0, padx=30, pady=(0, 10), sticky="ew")
        
        self.widgets['senha_label'] = ctk.CTkLabel(self.form_frame, text="Senha:", text_color="black")
        self.widgets['senha_label'].grid(row=3, column=0, padx=30, pady=(10, 0), sticky="w")
        
        self.widgets['senha_entry'] = ctk.CTkEntry(self.form_frame, show="*")
        self.widgets['senha_entry'].grid(row=4, column=0, padx=30, pady=(0, 20), sticky="ew")
        
        self.widgets['submit_button'] = ctk.CTkButton(self.form_frame, text="Entrar", command=self._login, fg_color="#00ADFF")
        self.widgets['submit_button'].grid(row=5, column=0, padx=30, pady=(0, 20), sticky="ew")

    def _build_cadastro_widgets(self):
        """Cria e exibe os widgets para o modo Cadastro."""
        self._clear_widgets()
        
        widgets_data = [
            ("nome", "Nome Completo:", "Digite seu nome", None),
            ("email", "E-mail:", "seu.email@exemplo.com", None),
            ("senha", "Senha:", "Crie uma senha (min. 6 caracteres)", "*")
        ]
        
        row_counter = 1
        for key, label_text, placeholder, show in widgets_data:
            self.widgets[f'{key}_label'] = ctk.CTkLabel(self.form_frame, text=label_text, text_color="black")
            self.widgets[f'{key}_label'].grid(row=row_counter, column=0, padx=30, pady=(5, 0), sticky="w")
            row_counter += 1
            
            self.widgets[f'{key}_entry'] = ctk.CTkEntry(self.form_frame, placeholder_text=placeholder, show=show) if show else ctk.CTkEntry(self.form_frame, placeholder_text=placeholder)
            self.widgets[f'{key}_entry'].grid(row=row_counter, column=0, padx=30, pady=(0, 5), sticky="ew")
            row_counter += 1
            
        self.widgets['tipo_label'] = ctk.CTkLabel(self.form_frame, text="Tipo de Usuário:", text_color="black")
        self.widgets['tipo_label'].grid(row=row_counter, column=0, padx=30, pady=(10, 0), sticky="w")
        row_counter += 1
        
        self.widgets['tipo_var'] = ctk.StringVar(value="aluno") 
        self.widgets['tipo_radio_aluno'] = ctk.CTkRadioButton(self.form_frame, text="Aluno", variable=self.widgets['tipo_var'], value="aluno")
        self.widgets['tipo_radio_aluno'].grid(row=row_counter, column=0, padx=30, pady=(0, 5), sticky="w")
        row_counter += 1

        self.widgets['tipo_radio_prof'] = ctk.CTkRadioButton(self.form_frame, text="Professor", variable=self.widgets['tipo_var'], value="professor")
        self.widgets['tipo_radio_prof'].grid(row=row_counter, column=0, padx=30, pady=(0, 20), sticky="w")
        row_counter += 1
        
        self.widgets['submit_button'] = ctk.CTkButton(self.form_frame, text="Cadastrar", command=self._cadastro, fg_color="#00ADFF")
        self.widgets['submit_button'].grid(row=row_counter, column=0, padx=30, pady=(0, 20), sticky="ew")


    def _switch_mode(self, new_mode):
        """Alterna entre as telas de Login e Cadastro."""
        if new_mode == "Login":
            self._build_login_widgets()
        else:
            self._build_cadastro_widgets()


    def _login(self):
        """Processa a tentativa de login."""
        email = self.widgets['email_entry'].get().strip()
        senha = self.widgets['senha_entry'].get()
        
        # validate_user agora usa o hash da senha
        user = validate_user(email, senha) 
        
        if user:
            messagebox.showinfo("Sucesso", f"Bem-vindo(a), {user['nome']}!")
            if self.on_login_success:
                self.on_login_success(user)
        else:
            messagebox.showerror("Erro de Login", "E-mail ou senha incorretos.")

    def _cadastro(self):
        """Processa o cadastro de um novo usuário."""
        # Note: 'nome_entry' só existe se estiver no modo cadastro
        if self.mode.get() == "Cadastro":
            nome = self.widgets['nome_entry'].get().strip()
            tipo = self.widgets['tipo_var'].get()
        else: # Caso excepcional
            messagebox.showwarning("Erro", "Clique no botão 'Cadastro' para preencher os dados completos.")
            return

        email = self.widgets['email_entry'].get().strip()
        senha = self.widgets['senha_entry'].get()
        
        if not nome or not email or not senha:
            messagebox.showwarning("Aviso", "Todos os campos são obrigatórios.")
            return

        if "@" not in email or "." not in email:
            messagebox.showwarning("Aviso", "E-mail inválido.")
            return
            
        if len(senha) < 6:
            messagebox.showwarning("Aviso", "A senha deve ter pelo menos 6 caracteres.")
            return

        # add_user agora salva o hash da senha
        success = add_user(nome, email, senha, tipo)
        
        if success:
            messagebox.showinfo("Sucesso", f"Cadastro de {tipo} realizado com sucesso! Você já pode fazer login.")
            self.mode.set("Login")
            self._build_login_widgets()
        else:
            messagebox.showerror("Erro de Cadastro", "Este e-mail já está cadastrado.")