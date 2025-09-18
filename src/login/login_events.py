import pygame
from typing import Dict, Any, Optional

class LoginEvents:
    """
    Classe responsável pelo gerenciamento de eventos específicos do sistema de login.
    Centraliza a lógica de eventos para facilitar manutenção e reutilização.
    """
    
    def __init__(self):
        """
        Inicializa o gerenciador de eventos de login.
        """
        self.event_handlers = {
            pygame.QUIT: self._handle_quit,
            pygame.KEYDOWN: self._handle_keydown,
            pygame.MOUSEBUTTONDOWN: self._handle_mouse_click
        }
        
        # Estado dos eventos
        self.should_quit = False
        self.should_return_to_menu = False
        self.should_attempt_login = False
        self.should_reset_password = False
        self.field_navigation_requested = False
        self.target_field = None
        
    def reset_event_flags(self):
        """
        Reseta todas as flags de eventos para o estado inicial.
        """
        self.should_quit = False
        self.should_return_to_menu = False
        self.should_attempt_login = False
        self.should_reset_password = False
        self.field_navigation_requested = False
        self.target_field = None
    
    def process_events(self, events: list, components: Dict[str, Any]) -> Dict[str, Any]:
        """
        Processa uma lista de eventos do pygame e retorna ações a serem executadas.
        
        Args:
            events (list): Lista de eventos do pygame
            components (dict): Dicionário com os componentes da interface
                - username_field: Campo de nome de usuário
                - password_field: Campo de senha
                - login_button: Botão de login
                - voltar_button: Botão voltar
                - esqueci_senha_button: Botão esqueci senha
        
        Returns:
            dict: Dicionário com as ações a serem executadas
        """
        self.reset_event_flags()
        
        for event in events:
            if event.type in self.event_handlers:
                self.event_handlers[event.type](event, components)
        
        return self._get_action_summary()
    
    def _handle_quit(self, event: pygame.event.Event, components: Dict[str, Any]):
        """
        Manipula eventos de fechamento da janela.
        
        Args:
            event: Evento pygame
            components: Componentes da interface
        """
        self.should_quit = True
    
    def _handle_keydown(self, event: pygame.event.Event, components: Dict[str, Any]):
        """
        Manipula eventos de teclas pressionadas.
        
        Args:
            event: Evento pygame
            components: Componentes da interface
        """
        if event.key == pygame.K_ESCAPE:
            self.should_return_to_menu = True
        
        elif event.key == pygame.K_TAB:
            self._handle_tab_navigation(components)
        
        elif event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
            self.should_attempt_login = True
        
        elif event.key == pygame.K_BACKSPACE:
            self._handle_backspace(components)
        
        elif event.unicode.isprintable():
            self._handle_text_input(event.unicode, components)
    
    def _handle_mouse_click(self, event: pygame.event.Event, components: Dict[str, Any]):
        """
        Manipula eventos de clique do mouse.
        
        Args:
            event: Evento pygame
            components: Componentes da interface
        """
        mouse_pos = pygame.mouse.get_pos()
        
        # Verificar clique nos campos de entrada
        if components['username_field'].contains_point(mouse_pos):
            self.field_navigation_requested = True
            self.target_field = 'username'
        
        elif components['password_field'].contains_point(mouse_pos):
            self.field_navigation_requested = True
            self.target_field = 'password'
        
        else:
            # Clique fora dos campos - desativar todos
            self.field_navigation_requested = True
            self.target_field = 'none'
        
        # Verificar clique nos botões
        if components['login_button'].contains_point(mouse_pos):
            self.should_attempt_login = True
        
        elif components['voltar_button'].contains_point(mouse_pos):
            self.should_return_to_menu = True
        
        elif components['esqueci_senha_button'].contains_point(mouse_pos):
            self.should_reset_password = True
    
    def _handle_tab_navigation(self, components: Dict[str, Any]):
        """
        Manipula a navegação entre campos usando TAB.
        
        Args:
            components: Componentes da interface
        """
        username_field = components['username_field']
        password_field = components['password_field']
        
        if username_field.is_active:
            self.field_navigation_requested = True
            self.target_field = 'password'
        elif password_field.is_active:
            self.field_navigation_requested = True
            self.target_field = 'username'
        else:
            # Nenhum campo ativo, ativar o primeiro
            self.field_navigation_requested = True
            self.target_field = 'username'
    
    def _handle_backspace(self, components: Dict[str, Any]):
        """
        Manipula a tecla backspace para remover caracteres.
        
        Args:
            components: Componentes da interface
        """
        username_field = components['username_field']
        password_field = components['password_field']
        
        if username_field.is_active:
            username_field.remove_char()
        elif password_field.is_active:
            password_field.remove_char()
    
    def _handle_text_input(self, char: str, components: Dict[str, Any]):
        """
        Manipula a entrada de texto nos campos.
        
        Args:
            char: Caractere digitado
            components: Componentes da interface
        """
        username_field = components['username_field']
        password_field = components['password_field']
        
        if username_field.is_active:
            username_field.add_char(char)
        elif password_field.is_active:
            password_field.add_char(char)
    
    def _get_action_summary(self) -> Dict[str, Any]:
        """
        Retorna um resumo das ações que devem ser executadas baseadas nos eventos processados.
        
        Returns:
            dict: Resumo das ações
        """
        return {
            'quit': self.should_quit,
            'return_to_menu': self.should_return_to_menu,
            'attempt_login': self.should_attempt_login,
            'reset_password': self.should_reset_password,
            'navigate_field': {
                'requested': self.field_navigation_requested,
                'target': self.target_field
            }
        }
    
    def apply_field_navigation(self, components: Dict[str, Any], target_field: Optional[str] = None):
        """
        Aplica a navegação entre campos baseada no target especificado.
        
        Args:
            components: Componentes da interface
            target_field: Campo alvo ('username', 'password', 'none', ou None para usar self.target_field)
        """
        if target_field is None:
            target_field = self.target_field
        
        username_field = components['username_field']
        password_field = components['password_field']
        
        if target_field == 'username':
            username_field.set_active(True)
            password_field.set_active(False)
        elif target_field == 'password':
            username_field.set_active(False)
            password_field.set_active(True)
        elif target_field == 'none':
            username_field.set_active(False)
            password_field.set_active(False)
    
    def get_keyboard_shortcuts_help(self) -> Dict[str, str]:
        """
        Retorna um dicionário com os atalhos de teclado disponíveis.
        
        Returns:
            dict: Atalhos de teclado e suas descrições
        """
        return {
            'ESC': 'Voltar ao menu principal',
            'TAB': 'Navegar entre campos',
            'ENTER': 'Fazer login',
            'BACKSPACE': 'Apagar caractere'
        }
    
    def validate_components(self, components: Dict[str, Any]) -> bool:
        """
        Valida se todos os componentes necessários estão presentes.
        
        Args:
            components: Componentes da interface
        
        Returns:
            bool: True se todos os componentes estão presentes
        """
        required_components = [
            'username_field',
            'password_field', 
            'login_button',
            'voltar_button',
            'esqueci_senha_button'
        ]
        
        for component_name in required_components:
            if component_name not in components or components[component_name] is None:
                return False
        
        return True

# Exemplo de uso integrado
class LoginEventManager:
    """
    Classe de conveniência que integra o LoginEvents com uma interface de login.
    """
    
    def __init__(self, login_screen):
        """
        Inicializa o gerenciador integrado.
        
        Args:
            login_screen: Instância da tela de login
        """
        self.login_screen = login_screen
        self.events = LoginEvents()
    
    def process_frame_events(self):
        """
        Processa todos os eventos de um frame e aplica as ações necessárias.
        
        Returns:
            dict: Resumo das ações executadas
        """
        pygame_events = pygame.event.get()
        
        components = {
            'username_field': self.login_screen.username_field,
            'password_field': self.login_screen.password_field,
            'login_button': self.login_screen.login_button,
            'voltar_button': self.login_screen.voltar_button,
            'esqueci_senha_button': self.login_screen.esqueci_senha_button
        }
        
        # Validar componentes
        if not self.events.validate_components(components):
            return {'error': 'Componentes inválidos ou ausentes'}
        
        # Processar eventos
        actions = self.events.process_events(pygame_events, components)
        
        # Aplicar ações
        if actions['quit']:
            self.login_screen.running = False
        
        if actions['return_to_menu']:
            self.login_screen.return_to_menu = True
            self.login_screen.running = False
        
        if actions['attempt_login']:
            self.login_screen.handle_login()
        
        if actions['reset_password']:
            self.login_screen.handle_forgot_password()
        
        if actions['navigate_field']['requested']:
            self.events.apply_field_navigation(components)
        
        return actions