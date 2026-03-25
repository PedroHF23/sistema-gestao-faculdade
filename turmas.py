# Arquivo: turmas.py

import customtkinter as ctk
from storage import list_turmas, add_turma, list_alunos, add_aluno_to_turma 
from tkinter import messagebox
try:
    from CTkListbox import CTkListbox
    IS_LISTBOX_AVAILABLE = True
except ImportError:
    CTkListbox = ctk.CTkTextbox
    IS_LISTBOX_AVAILABLE = False

class TurmasWindow(ctk.CTkFrame):
    """Interface para o professor gerenciar e cadastrar turmas."""
    
    def __init__(self, master, go_back_func=None, **kwargs):
        super().__init__(master, fg_color="white", **kwargs)
        self.master = master
        self.go_back_func = go_back_func
        
        self.turmas_data = list_turmas()
        self.alunos_data = list_alunos()
        
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        header_frame = ctk.CTkFrame(self, fg_color="#F0F0F0", corner_radius=0)
        header_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        header_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(header_frame, text="Gerenciar Turmas", font=ctk.CTkFont(size=20, weight="bold"), text_color="black").pack(side="left", padx=20, pady=10)
        
        if self.go_back_func:
            ctk.CTkButton(
                header_frame, 
                text="< Voltar ao Painel", 
                command=self.go_back_func,
                fg_color="#CC0000",
                hover_color="#990000"
            ).pack(side="right", padx=20, pady=10)


        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
        content_frame.grid_columnconfigure((0, 1), weight=1)
        content_frame.grid_rowconfigure(0, weight=1)

        list_area = ctk.CTkFrame(content_frame, fg_color="#F0F0F0")
        list_area.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        list_area.grid_rowconfigure(1, weight=1)
        list_area.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(list_area, text="Turmas Cadastradas:", 
                     font=ctk.CTkFont(size=14, weight="bold"), text_color="black").grid(row=0, column=0, pady=(15, 10), padx=15, sticky="w")
        
        self.list_turmas_view = CTkListbox(list_area, fg_color="white", text_color="black", height=300)
        self.list_turmas_view.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        
        
        actions_area = ctk.CTkScrollableFrame(content_frame, fg_color="#E0E0E0")
        actions_area.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        actions_area.grid_columnconfigure(0, weight=1)
        
        # --- Seção 1: Cadastrar Nova Turma ---
        ctk.CTkLabel(actions_area, text="Cadastrar Nova Turma", 
                     font=ctk.CTkFont(size=14, weight="bold"), text_color="black").grid(row=0, column=0, pady=(15, 10))
        
        ctk.CTkLabel(actions_area, text="Nome da Turma:", text_color="black").grid(row=1, column=0, padx=20, pady=(10, 0), sticky="w")
        self.entry_nome_turma = ctk.CTkEntry(actions_area)
        self.entry_nome_turma.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="ew")

        ctk.CTkButton(actions_area, text="Criar Turma", command=self.submit_cadastro_turma, fg_color="green").grid(row=3, column=0, padx=20, pady=(0, 30))

        # --- Seção 2: Alocar Aluno em Turma ---
        ctk.CTkLabel(actions_area, text="Alocar Aluno em Turma", 
                     font=ctk.CTkFont(size=14, weight="bold"), text_color="black").grid(row=4, column=0, pady=(15, 10))
        
        aluno_options = [f"RA: {a['ra']} - {a['nome']}" for a in self.alunos_data if 'ra' in a]
        if not aluno_options:
             aluno_options = ["Nenhum aluno cadastrado"]
             
        ctk.CTkLabel(actions_area, text="Aluno:", text_color="black").grid(row=5, column=0, padx=20, pady=(10, 0), sticky="w")
        self.aluno_var = ctk.StringVar(value=aluno_options[0])
        self.aluno_combobox = ctk.CTkComboBox(actions_area, values=aluno_options, variable=self.aluno_var)
        self.aluno_combobox.grid(row=6, column=0, padx=20, pady=(0, 10), sticky="ew")

        turma_options = [t['nome'] for t in self.turmas_data]
        if not turma_options:
             turma_options = ["Nenhuma turma cadastrada"]
             
        ctk.CTkLabel(actions_area, text="Turma:", text_color="black").grid(row=7, column=0, padx=20, pady=(10, 0), sticky="w")
        self.turma_var = ctk.StringVar(value=turma_options[0])
        self.turma_combobox = ctk.CTkComboBox(actions_area, values=turma_options, variable=self.turma_var)
        self.turma_combobox.grid(row=8, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        ctk.CTkButton(actions_area, text="Alocar Aluno", command=self.submit_alocar_aluno, fg_color="#00ADFF").grid(row=9, column=0, padx=20, pady=(0, 20))

        self.update_list()


    def update_list(self):
        """Atualiza a lista de turmas cadastradas e opções de combo box."""
        
        is_listbox = IS_LISTBOX_AVAILABLE
        
        if is_listbox:
            self.list_turmas_view.delete(0, "end")
        else:
            self.list_turmas_view.configure(state="normal")
            self.list_turmas_view.delete("0.0", "end")

        self.turmas_data = list_turmas()
        
        if not self.turmas_data:
            msg = "Nenhuma turma cadastrada."
            if is_listbox:
                self.list_turmas_view.insert("end", msg)
            else:
                self.list_turmas_view.insert("0.0", msg + "\n")
            
        else:
            for turma in self.turmas_data:
                num_alunos = len(turma.get('alunos_ra', []))
                display_text = f"Turma: {turma.get('nome', 'N/A')}\nAlunos: {num_alunos} cadastrados"
                
                if is_listbox:
                    self.list_turmas_view.insert("end", display_text)
                else:
                    self.list_turmas_view.insert("end", display_text + "\n" + "-"*40 + "\n") 
                    
            if not is_listbox:
                self.list_turmas_view.configure(state="disabled")
        
        # --- Atualiza Comboboxes ---
        
        # 1. Turmas
        turma_options = [t['nome'] for t in self.turmas_data]
        self.turma_combobox.configure(values=turma_options if turma_options else ["Nenhuma turma cadastrada"])
        if turma_options and not self.turma_var.get() in turma_options:
            self.turma_var.set(turma_options[0])

        # 2. Alunos
        self.alunos_data = list_alunos()
        aluno_options = [f"RA: {a['ra']} - {a['nome']}" for a in self.alunos_data if 'ra' in a]
        self.aluno_combobox.configure(values=aluno_options if aluno_options else ["Nenhum aluno cadastrado"])
        if aluno_options and not self.aluno_var.get() in aluno_options:
             self.aluno_var.set(aluno_options[0])


    def submit_cadastro_turma(self):
        """Chama a função para adicionar a nova turma."""
        nome = self.entry_nome_turma.get().strip()
        
        if not nome:
            messagebox.showwarning("Aviso", "O nome da turma é obrigatório.")
            return
            
        result = add_turma(nome)
        
        if result is True:
            messagebox.showinfo("Sucesso", f"Turma '{nome}' criada com sucesso!")
            self.entry_nome_turma.delete(0, "end")
            self.update_list() 
        else:
            messagebox.showerror("Erro", result)

    def submit_alocar_aluno(self):
        """Chama a função para alocar um aluno em uma turma."""
        aluno_selection = self.aluno_var.get()
        turma_selection = self.turma_var.get()
        
        if "Nenhum aluno cadastrado" in aluno_selection or "Nenhuma turma cadastrada" in turma_selection:
            messagebox.showwarning("Aviso", "Cadastre pelo menos um aluno (com RA) e uma turma primeiro.")
            return

        try:
            aluno_ra = aluno_selection.split(' - ')[0].replace('RA: ', '').strip()
        except IndexError:
            messagebox.showerror("Erro de Seleção", "Não foi possível extrair o RA do aluno selecionado.")
            return
        
        result = add_aluno_to_turma(aluno_ra, turma_selection)
        
        if result is True:
            messagebox.showinfo("Sucesso", f"Aluno RA {aluno_ra} alocado na turma '{turma_selection}'.")
            self.update_list()
        else:
            messagebox.showerror("Erro", result)