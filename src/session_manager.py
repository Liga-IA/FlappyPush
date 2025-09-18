import os
import json
from datetime import datetime

class SessionManager:
    """Gerenciador de sessão global para manter o estado do usuário logado"""
    
    _instance = None
    _session_file = None
    
    def __new__(cls):
        """Implementa padrão Singleton para garantir uma única instância"""
        if cls._instance is None:
            cls._instance = super(SessionManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Inicializa o gerenciador de sessão"""
        if self._initialized:
            return
            
        # Definir caminho do arquivo de sessão
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        session_dir = os.path.join(project_root, "temp")
        
        # Criar diretório temp se não existir
        if not os.path.exists(session_dir):
            os.makedirs(session_dir)
            
        self._session_file = os.path.join(session_dir, "session.json")
        
        # Dados da sessão atual
        self.current_user = None
        self.session_data = {
            'user_id': None,
            'username': None,
            'login_time': None,
            'last_activity': None
        }
        
        # Carregar sessão existente se houver
        self.load_session()
        self._initialized = True
    
    def login_user(self, user_id, username):
        """Registra o login do usuário na sessão"""
        current_time = datetime.now().isoformat()
        
        self.session_data = {
            'user_id': user_id,
            'username': username,
            'login_time': current_time,
            'last_activity': current_time
        }
        
        self.current_user = {
            'id': user_id,
            'username': username
        }
        
        self.save_session()
        print(f"Sessão iniciada para usuário: {username} (ID: {user_id})")
    
    def logout_user(self):
        """Remove o usuário da sessão"""
        if self.current_user:
            username = self.current_user['username']
            print(f"Encerrando sessão do usuário: {username}")
        
        self.current_user = None
        self.session_data = {
            'user_id': None,
            'username': None,
            'login_time': None,
            'last_activity': None
        }
        
        self.save_session()
    
    def is_logged_in(self):
        """Verifica se há um usuário logado"""
        return self.current_user is not None and self.session_data['user_id'] is not None
    
    def get_current_user(self):
        """Retorna os dados do usuário atual"""
        if self.is_logged_in():
            return self.current_user.copy()
        return None
    
    def get_user_id(self):
        """Retorna o ID do usuário atual"""
        if self.is_logged_in():
            return self.current_user['id']
        return None
    
    def get_username(self):
        """Retorna o nome do usuário atual"""
        if self.is_logged_in():
            return self.current_user['username']
        return None
    
    def update_activity(self):
        """Atualiza o timestamp da última atividade"""
        if self.is_logged_in():
            self.session_data['last_activity'] = datetime.now().isoformat()
            self.save_session()
    
    def save_session(self):
        """Salva os dados da sessão em arquivo"""
        try:
            with open(self._session_file, 'w', encoding='utf-8') as f:
                json.dump(self.session_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Erro ao salvar sessão: {e}")
    
    def load_session(self):
        """Carrega os dados da sessão do arquivo"""
        try:
            if os.path.exists(self._session_file):
                with open(self._session_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                # Verificar se os dados são válidos
                if data.get('user_id') and data.get('username'):
                    self.session_data = data
                    self.current_user = {
                        'id': data['user_id'],
                        'username': data['username']
                    }
                    print(f"Sessão restaurada para usuário: {data['username']}")
                else:
                    # Dados inválidos, limpar sessão
                    self.clear_session_file()
        except Exception as e:
            print(f"Erro ao carregar sessão: {e}")
            self.clear_session_file()
    
    def clear_session_file(self):
        """Remove o arquivo de sessão"""
        try:
            if os.path.exists(self._session_file):
                os.remove(self._session_file)
        except Exception as e:
            print(f"Erro ao limpar arquivo de sessão: {e}")
    
    def get_session_info(self):
        """Retorna informações completas da sessão"""
        return self.session_data.copy()

# Instância global do gerenciador de sessão
session_manager = SessionManager()