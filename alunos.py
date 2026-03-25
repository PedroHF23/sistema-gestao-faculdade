# Arquivo: alunos.py

import customtkinter as ctk
from storage import list_alunos, add_nota, list_atividades 
from tkinter import messagebox
try:
    from CTkListbox import CTkListbox
    IS_LISTBOX_AVAILABLE = True
except ImportError:
    CTkListbox = ctk.CTkTextbox 
    IS_LISTBOX_AVAILABLE = False

class AlunosWindow(ctk.CTkFrame):
    def __init__(self, master, go_back_func=None, **kwargs):
        super().__init__(master, fg_color="white", **kwargs)
        self.master = master
        self.go_back_func = go_back_func
        self.alunos_data = list_alunos() 
        
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        header_frame = ctk.CTkFrame(self, fg_color="#F0F0F0", corner_radius=0)
        header_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        header_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(header_frame, text="Gerenciar Notas e Alunos", font=ctk.CTkFont(size=20, weight="bold"), text_color="black").pack(side="left", padx=20, pady=10)
        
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
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(content_frame, text="Selecione um aluno para lançar a nota:", font=ctk.CTkFont(size=16, weight="bold"), text_color="black").grid(row=0, column=0, pady=(0, 10), sticky="w")
        
        list_frame = ctk.CTkFrame(content_frame, fg_color="white", corner_radius=10)
        list_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(0, weight=1)

        self.list_alunos_view = CTkListbox(list_frame, fg_color="#F0F0F0", text_color="black", height=300)
        self.list_alunos_view.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        
        ctk.CTkButton(content_frame, text="Lançar Nota para Aluno Selecionado", command=self.open_grade_entry, fg_color="#00ADFF").grid(row=2, column=0, padx=20, pady=(10, 20))
        
        self.update_list()

    def update_list(self):
        """Atualiza a lista de alunos e mapeia a posição na lista para o RA."""
        
        is_listbox = IS_LISTBOX_AVAILABLE
        
        if is_listbox:
            self.list_alunos_view.delete(0, "end")
        else:
            self.list_alunos_view.configure(state="normal")
            self.list_alunos_view.delete("0.0", "end")

        self.alunos_data = list_alunos()
        
        if not self.alunos_data:
            msg = "Nenhum aluno cadastrado."
            if is_listbox:
                self.list_alunos_view.insert("end", msg)
            else:
                self.list_alunos_view.insert("0.0", msg + "\n")
            return

        for i, aluno in enumerate(self.alunos_data):
            display_text = f"[{aluno.get('ra', 'N/A')}] - {aluno.get('nome', 'N/A')}"
            
            if is_listbox:
                self.list_alunos_view.insert("end", display_text)
            else:
                self.list_alunos_view.insert("end", display_text + "\n" + "-"*40 + "\n")
                
        if not is_listbox:
            self.list_alunos_view.configure(state="disabled")

    def open_grade_entry(self):
        """Abre uma nova janela para lançar a nota do aluno selecionado."""
        
        if not IS_LISTBOX_AVAILABLE:
            messagebox.showwarning("Aviso", "A funcionalidade de seleção e lançamento de notas requer a biblioteca 'CTkListbox'.")
            return
        
        try:
            selected_index = self.list_alunos_view.curselection()
        except AttributeError:
             messagebox.showwarning("Aviso", "Falha interna ao obter a seleção.")
             return
            
        if selected_index is None:
            messagebox.showwarning("Aviso", "Selecione um aluno na lista primeiro.")
            return
        
        try:
            selected_aluno = self.alunos_data[selected_index]
        except IndexError:
            messagebox.showerror("Erro", "Aluno selecionado inválido. Tente atualizar a lista.")
            return
            
        aluno_ra = selected_aluno.get("ra")
        aluno_nome = selected_aluno.get("nome")
        
        if not aluno_ra:
            messagebox.showerror("Erro", "RA do aluno não encontrado.")
            return
        
        # --- Prepara dados da Atividade ---
        atividades = list_atividades()
        if not atividades:
            messagebox.showerror("Erro", "Nenhuma atividade cadastrada. Cadastre atividades primeiro.")
            return
            
        atividade_options = [f"{a['id']} - {a['nome']}" for a in atividades]
        
        # --- Criação da Janela Secundária (Toplevel) ---
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Lançar Nota para: {aluno_nome}")
        dialog.transient(self.master) 
        dialog.geometry("400x280")
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text=f"Aluno: {aluno_nome} (RA: {aluno_ra})", font=ctk.CTkFont(weight="bold")).pack(pady=10)
        
        ctk.CTkLabel(dialog, text="Selecione a Atividade:", text_color="black").pack(pady=(5, 0))
        atividade_var = ctk.StringVar(value=atividade_options[0])
        atividade_combobox = ctk.CTkComboBox(dialog, values=atividade_options, variable=atividade_var)
        atividade_combobox.pack(pady=5)
        
        ctk.CTkLabel(dialog, text="Nota (0.0 a 10.0):", text_color="black").pack(pady=(5, 0))
        entry_nota = ctk.CTkEntry(dialog, placeholder_text="Ex: 8.5")
        entry_nota.pack(pady=5)
        
        def submit_nota():
            nota_str = entry_nota.get().strip().replace(',', '.')
            selected_atividade_id = atividade_var.get().split(' - ')[0] 
            
            try:
                nota_float = float(nota_str)
            except ValueError:
                messagebox.showerror("Erro de Nota", "A nota deve ser um número válido (ex: 8.5).")
                return
                
            if not (0.0 <= nota_float <= 10.0):
                messagebox.showerror("Erro de Nota", "A nota deve estar entre 0.0 e 10.0.")
                return
            
            result = add_nota(str(aluno_ra), str(selected_atividade_id), nota_float)
            
            if result is True:
                messagebox.showinfo("Sucesso", f"Nota {nota_float:.2f} lançada para {aluno_nome} na atividade {atividade_var.get().split(' - ')[1]}!")
                dialog.destroy()
            else:
                messagebox.showerror("Erro ao Salvar", result) 
                
        ctk.CTkButton(dialog, text="Confirmar Lançamento", command=submit_nota, fg_color="green").pack(pady=15)
        
        self.master.wait_window(dialog)