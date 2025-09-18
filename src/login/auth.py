import sys
import os

# Adicionar o diretório pai ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db import GameDatabase
from session_manager import SessionManager

class Authentication:
    """Classe responsável pela autenticação de usuários no sistema."""
    
    def __init__(self):
        """Inicializa a classe de autenticação com conexão ao banco de dados."""
        self.db = GameDatabase()
        self.session_manager = SessionManager()
        self.current_user_id = None
        self.current_username = None
    
    def login(self, username, password):
        """
        Realiza o login do usuário.
        
        Args:
            username (str): Nome do usuário
            password (str): Senha do usuário
            
        Returns:
            dict: Resultado do login com status e mensagem
        """
        if not username or not password:
            return {
                'success': False,
                'message': 'Usuário e senha são obrigatórios',
                'user_id': None
            }
        
        if len(username.strip()) < 3:
            return {
                'success': False,
                'message': 'Nome de usuário deve ter pelo menos 3 caracteres',
                'user_id': None
            }
        
        if len(password) < 4:
            return {
                'success': False,
                'message': 'Senha deve ter pelo menos 4 caracteres',
                'user_id': None
            }
        
        # Tentar fazer login no banco de dados
        user_id = self.db.login_usuario(username.strip(), password)
        
        if user_id:
            self.current_user_id = user_id
            self.current_username = username.strip()
            # Registrar login no SessionManager
            self.session_manager.login_user(user_id, username.strip())
            return {
                'success': True,
                'message': f'Login realizado com sucesso! Bem-vindo, {username}!',
                'user_id': user_id
            }
        else:
            return {
                'success': False,
                'message': 'Usuário ou senha incorretos',
                'user_id': None
            }
    
    def logout(self):
        """
        Realiza o logout do usuário atual.
        
        Returns:
            dict: Resultado do logout
        """
        if self.current_user_id:
            username = self.current_username
            self.current_user_id = None
            self.current_username = None
            # Registrar logout no SessionManager
            self.session_manager.logout_user()
            return {
                'success': True,
                'message': f'Logout realizado com sucesso! Até logo, {username}!'
            }
        else:
            return {
                'success': False,
                'message': 'Nenhum usuário logado'
            }
    
    def is_logged_in(self):
        """
        Verifica se há um usuário logado.
        
        Returns:
            bool: True se há usuário logado, False caso contrário
        """
        return self.current_user_id is not None
    
    def get_current_user(self):
        """
        Retorna informações do usuário atual.
        
        Returns:
            dict: Informações do usuário ou None se não logado
        """
        if self.current_user_id:
            return {
                'user_id': self.current_user_id,
                'username': self.current_username
            }
        return None
    
    def get_user_metrics(self):
        """
        Retorna as métricas do usuário atual.
        
        Returns:
            dict: Métricas do usuário ou None se não logado
        """
        if self.current_user_id:
            return self.db.consultar_metricas(self.current_user_id)
        return None
    
    def validate_credentials_format(self, username, password):
        """
        Valida o formato das credenciais sem fazer login.
        
        Args:
            username (str): Nome do usuário
            password (str): Senha do usuário
            
        Returns:
            dict: Resultado da validação
        """
        errors = []
        
        if not username or not username.strip():
            errors.append('Nome de usuário é obrigatório')
        elif len(username.strip()) < 3:
            errors.append('Nome de usuário deve ter pelo menos 3 caracteres')
        
        if not password:
            errors.append('Senha é obrigatória')
        elif len(password) < 4:
            errors.append('Senha deve ter pelo menos 4 caracteres')
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
    
    def reset_password_request(self, username):
        """
        Placeholder para funcionalidade de recuperação de senha.
        
        Args:
            username (str): Nome do usuário
            
        Returns:
            dict: Resultado da solicitação
        """
        # TODO: Implementar lógica de recuperação de senha
        return {
            'success': False,
            'message': 'Funcionalidade de recuperação de senha ainda não implementada. Entre em contato com o administrador.'
        }