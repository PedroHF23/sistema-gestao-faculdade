# Arquivo: storage.py

import json
import os
from datetime import datetime

# Nome do arquivo de dados JSON
FILE_NAME = "data.json"

def load_data():
    """Carrega os dados do arquivo JSON."""
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                # Caso o arquivo esteja vazio ou corrompido
                return {"usuarios": [], "turmas": [], "atividades": [], "notas": [], "chats": []}
    # Se o arquivo não existir, retorna a estrutura inicial
    return {"usuarios": [], "turmas": [], "atividades": [], "notas": [], "chats": []}

def save_data(data):
    """Salva os dados no arquivo JSON."""
    with open(FILE_NAME, 'w') as f:
        json.dump(data, f, indent=4)

# --- Funções de Autenticação e Cadastro ---

def add_user(nome, email, password, user_type, ra=None):
    """Adiciona um novo usuário (Aluno ou Professor)."""
    data = load_data()
    
    # 1. Checa se o usuário já existe
    if any(u['email'] == email for u in data['usuarios']):
        return "Erro: Email já cadastrado."
        
    # 2. Gera o novo ID (o maior ID + 1)
    new_id = max((u.get('id', 0) for u in data['usuarios']), default=0) + 1
    
    new_user = {
        "id": new_id,
        "nome": nome,
        "email": email,
        "password": password, # Em um sistema real, use hash (ex: bcrypt)
        "user_type": user_type,
    }
    
    # Adiciona RA apenas para alunos
    if user_type == "aluno":
        if not ra:
             return "Erro: Alunos devem ter um RA válido."
        # Checa se o RA já existe
        if any(u.get('ra') == ra for u in data['usuarios']):
            return "Erro: RA já cadastrado."
        new_user['ra'] = ra

    data['usuarios'].append(new_user)
    save_data(data)
    return True

def check_login(email, password):
    """Verifica as credenciais de login."""
    data = load_data()
    for user in data['usuarios']:
        if user['email'] == email and user['password'] == password:
            # Retorna nome, tipo e email (e RA se for aluno)
            return {
                "nome": user['nome'],
                "type": user['user_type'],
                "email": user['email'],
                "ra": user.get('ra') # Retorna RA para aluno ou None para professor
            }
    return None # Credenciais inválidas


# --- Funções do Chatbot ---

def add_chat(user_email, user_message, bot_response):
    """Registra uma entrada de chat."""
    data = load_data()
    new_chat = {
        "email": user_email,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "user_msg": user_message,
        "bot_response": bot_response
    }
    data['chats'].append(new_chat)
    save_data(data)
    return True

# --- Funções de Listagem (Usadas no Dashboard e Outras Telas) ---

def list_alunos():
    """Retorna apenas os usuários do tipo 'aluno'."""
    data = load_data()
    # Filtra e garante que o campo 'ra' existe (importante para combo boxes)
    return [u for u in data['usuarios'] if u['user_type'] == 'aluno' and u.get('ra')]

def list_atividades():
    """Retorna todas as atividades cadastradas."""
    return load_data().get('atividades', [])

def list_turmas():
    """Retorna todas as turmas cadastradas."""
    return load_data().get('turmas', [])

# --- Funções de Turmas (Exigidas em turmas.py) ---

def add_turma(nome):
    """Adiciona uma nova turma."""
    data = load_data()
    if any(t['nome'] == nome for t in data['turmas']):
        return "Erro: Já existe uma turma com este nome."
    
    data['turmas'].append({"nome": nome, "alunos_ra": []})
    save_data(data)
    return True

def add_aluno_to_turma(aluno_ra, turma_nome):
    """Adiciona o RA de um aluno a uma turma."""
    data = load_data()
    
    # Checa se o RA existe
    if not any(u.get('ra') == aluno_ra for u in data['usuarios'] if u['user_type'] == 'aluno'):
        return f"Erro: Aluno com RA {aluno_ra} não encontrado."

    for turma in data['turmas']:
        if turma['nome'] == turma_nome:
            if aluno_ra in turma['alunos_ra']:
                return f"Erro: Aluno RA {aluno_ra} já está na turma '{turma_nome}'."
            
            turma['alunos_ra'].append(aluno_ra)
            save_data(data)
            return True
            
    return f"Erro: Turma '{turma_nome}' não encontrada."


# --- Funções de Atividades (Exigidas em atividades.py) ---

def add_atividade(nome, descricao, peso=1):
    """Adiciona uma nova atividade com um ID único."""
    data = load_data()
    
    # 1. Gera o novo ID (ID da atividade)
    atividade_id = max((a.get('id', 0) for a in data['atividades']), default=0) + 1
    
    new_atividade = {
        "id": atividade_id,
        "nome": nome,
        "descricao": descricao,
        "peso": peso
    }
    data['atividades'].append(new_atividade)
    save_data(data)
    return True

# --- Funções de Notas (Exigidas em alunos.py) ---

def add_nota(aluno_ra, atividade_id, nota_float):
    """Lança uma nota para um aluno em uma atividade."""
    data = load_data()

    aluno = next((u for u in data['usuarios'] if u.get('ra') == aluno_ra), None)
    if not aluno:
        return f"Erro: Aluno com RA {aluno_ra} não encontrado."

    atividade = next((a for a in data['atividades'] if str(a['id']) == atividade_id), None)
    if not atividade:
        return f"Erro: Atividade com ID {atividade_id} não encontrada."
    
    # A nota é armazenada no formato: {"ra": "123", "atividade_id": "1", "nota": 8.5}
    
    # 1. Remove nota existente, se houver, para sobrescrever
    data['notas'] = [
        n for n in data['notas'] 
        if not (n['ra'] == aluno_ra and str(n['atividade_id']) == atividade_id)
    ]
    
    # 2. Adiciona a nova nota
    data['notas'].append({
        "ra": aluno_ra,
        "atividade_id": int(atividade_id), # Garante que o ID seja int para consistência
        "nota": nota_float
    })
    
    save_data(data)
    return True

# --- Funções de Relatório (Exigidas em dashboard.py) ---

def get_aluno_ra_by_email(email):
    """Obtém o RA de um aluno pelo email."""
    data = load_data()
    aluno = next((u for u in data['usuarios'] if u['email'] == email and u['user_type'] == 'aluno'), None)
    return aluno.get('ra') if aluno else None

def calcular_media_e_status(aluno_email):
    """Calcula a média ponderada do aluno e determina o status (Aprovado/Reprovado)."""
    ra = get_aluno_ra_by_email(aluno_email)
    
    if not ra:
        return {"media": "N/A", "status": "Aluno não encontrado ou sem RA.", "aprovado": False, "notas": {}}

    data = load_data()
    
    # Filtra notas e atividades relevantes
    notas_aluno = [n for n in data['notas'] if n['ra'] == ra]
    atividades = {a['id']: a for a in data['atividades']}

    total_pontos = 0
    total_peso = 0
    notas_detalhe = {}
    
    # Assume que as atividades NP1, NP2 e PIM são as principais e têm peso 1
    
    for nota_entry in notas_aluno:
        atividade_id = nota_entry['atividade_id']
        nota = nota_entry['nota']
        
        atividade = atividades.get(atividade_id)
        
        if atividade:
            # Usa o nome da atividade como chave para o detalhe
            atividade_nome = atividade['nome']
            peso = atividade.get('peso', 1) 
            
            total_pontos += nota * peso
            total_peso += peso
            notas_detalhe[atividade_nome] = f"{nota:.2f}"
            
    media = total_pontos / total_peso if total_peso > 0 else 0.0
    
    media_aprovacao = 7.0
    aprovado = media >= media_aprovacao
    
    if total_peso == 0:
        status = "Sem notas para cálculo."
    elif aprovado:
        status = "APROVADO"
    else:
        status = "REPROVADO"

    return {
        "media": f"{media:.2f}",
        "status": status,
        "aprovado": aprovado,
        "notas": notas_detalhe
    }