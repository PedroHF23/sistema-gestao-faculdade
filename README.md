# APRENDA+

Sistema de gerenciamento acadêmico com chatbot integrado.

## Como executar

### Opção 1: Via Python (Recomendado para desenvolvimento)
1. Instale as dependências: `pip install customtkinter`
2. Execute o aplicativo principal: `python app.py`
3. Para executar apenas o chatbot: `python chatbot.py`

### Opção 2: Executável (Para usuários finais)
Baixe o arquivo `chatbot.exe` da seção Releases e execute-o diretamente (sem necessidade de instalar Python).

Para criar o executável você mesmo:
1. Instale PyInstaller: `pip install pyinstaller`
2. Execute: `pyinstaller chatbot.py`
3. O executável estará em `dist/chatbot.exe`

## Funcionalidades
- Dashboard para alunos e professores
- Gerenciamento de turmas e atividades
- Chatbot para consultas rápidas sobre notas, turmas e atividades

## Requisitos
- Python 3.8+
- CustomTkinter