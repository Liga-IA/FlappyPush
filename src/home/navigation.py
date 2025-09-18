import pygame
import os
import sys

# Adicionar diretórios ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class NavigationManager:
    """Gerencia a navegação entre todas as telas do jogo"""
    
    def __init__(self):
        self.current_screen = "home"
        self.user_data = None
        self.running = True
        
    def navigate_to_login(self):
        """Navega para a tela de login"""
        try:
            from login.login_screen import LoginScreen
            login_screen = LoginScreen()
            result = login_screen.run()
            
            if result == "quit":
                return "quit"
            elif result == "register":
                return self.navigate_to_register()
            elif result and isinstance(result, dict):  # Login bem-sucedido
                self.user_data = result
                return self.navigate_to_dashboard()
            else:
                return "home"  # Voltar para home se login falhou
                
        except ImportError as e:
            print(f"Erro ao importar tela de login: {e}")
            return "home"
    
    def navigate_to_register(self):
        """Navega para a tela de cadastro"""
        try:
            from register.create_user import CreateUserScreen
            register_screen = CreateUserScreen()
            result = register_screen.run()
            
            if result == "quit":
                return "quit"
            elif result == "success":
                # Após cadastro bem-sucedido, ir para login
                return self.navigate_to_login()
            elif result == "back":
                return self.navigate_to_login()
            else:
                return "home"
                
        except ImportError as e:
            print(f"Erro ao importar tela de cadastro: {e}")
            return "home"
    
    def navigate_to_dashboard(self):
        """Navega para o dashboard"""
        try:
            from dashboard.dashboard_screen import DashboardScreen
            dashboard_screen = DashboardScreen(self.user_data)
            result = dashboard_screen.run()
            
            if result == "quit":
                return "quit"
            elif result == "logout":
                self.user_data = None
                return "home"
            elif result == "game":
                return self.navigate_to_game()
            else:
                return "home"
                
        except ImportError as e:
            print(f"Erro ao importar dashboard: {e}")
            print("Dashboard ainda não implementado, voltando para home")
            return "home"
    
    def navigate_to_game(self):
        """Navega para o jogo principal"""
        try:
            from game.game import FlappyPushGame
            game = FlappyPushGame(self.user_data)
            result = game.run()
            
            if result == "quit":
                return "quit"
            elif result == "dashboard":
                return self.navigate_to_dashboard()  # Voltar para dashboard após o jogo
            else:
                return self.navigate_to_dashboard()  # Default para dashboard
                
        except ImportError as e:
            print(f"Erro ao importar jogo: {e}")
            print("Jogo ainda não implementado, voltando para dashboard")
            return self.navigate_to_dashboard()
        except Exception as e:
            print(f"Erro ao executar jogo: {e}")
            return self.navigate_to_dashboard()
    
    def handle_navigation_result(self, result):
        """Processa o resultado da navegação e determina próxima ação"""
        if result == "quit":
            self.running = False
            return "quit"
        elif result == "login":
            return self.navigate_to_login()
        elif result == "register":
            return self.navigate_to_register()
        elif result == "dashboard":
            return self.navigate_to_dashboard()
        elif result == "game":
            return self.navigate_to_game()
        elif result == "home":
            return "home"
        else:
            return "home"  # Default para home
    
    def get_user_data(self):
        """Retorna os dados do usuário logado"""
        return self.user_data
    
    def set_user_data(self, user_data):
        """Define os dados do usuário logado"""
        self.user_data = user_data
    
    def logout(self):
        """Faz logout do usuário"""
        self.user_data = None
        self.current_screen = "home"
    
    def is_user_logged_in(self):
        """Verifica se há um usuário logado"""
        return self.user_data is not None