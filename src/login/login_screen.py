import pygame
import sys
import os

# Adicionar o diretório pai ao path para permitir importações
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from components import InputField, Button
from login.auth import Authentication

class LoginScreen:
    def __init__(self, screen_width=800, screen_height=600):
        """
        Inicializa a tela de login do jogo usando componentes modulares.
        
        Args:
            screen_width (int): Largura da tela
            screen_height (int): Altura da tela
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.screen = None
        self.clock = pygame.time.Clock()
        self.font_large = None
        self.font_medium = None
        self.font_small = None
        
        # Estado da tela
        self.running = True
        self.return_to_menu = False
        self.login_successful = False
        self.go_to_register = False
        self.current_user = None
        
        # Componentes da interface
        self.username_field = None
        self.password_field = None
        self.login_button = None
        self.voltar_button = None
        self.esqueci_senha_button = None
        self.criar_conta_button = None
        
        # Feedback para o usuário
        self.message = ""
        self.message_color = (255, 255, 255)
        self.message_timer = 0
        
        # Cores
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        self.BLUE = (0, 100, 200)
        self.GREEN = (0, 200, 0)
        self.RED = (200, 0, 0)
        self.GRAY = (128, 128, 128)
        self.LIGHT_BLUE = (100, 150, 255)
        
        # Sistema de autenticação
        self.auth = Authentication()
        
    def init_pygame(self):
        """
        Inicializa o pygame e configura a tela e componentes.
        """
        pygame.init()
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("FlappyPushUp - Login")
        
        # Inicializar fontes
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)
        
        # Criar componentes da interface
        self.create_components()
    
    def create_components(self):
        """
        Cria os componentes da interface usando as classes modulares.
        """
        # Campo de nome de usuário
        username_rect = pygame.Rect(300, 250, 200, 40)
        self.username_field = InputField(username_rect, "Usuário:", max_length=20)
        self.username_field.set_active(True)  # Começa ativo
        
        # Campo de senha
        password_rect = pygame.Rect(300, 320, 200, 40)
        self.password_field = InputField(password_rect, "Senha:", is_password=True, max_length=20)
        
        # Botão Login
        login_rect = pygame.Rect(300, 400, 100, 50)
        self.login_button = Button(login_rect, "Entrar", self.BLUE, self.WHITE)
        
        # Botão Voltar
        voltar_rect = pygame.Rect(420, 400, 80, 50)
        self.voltar_button = Button(voltar_rect, "Voltar", self.GRAY, self.WHITE)
        
        # Botão Esqueci Senha
        esqueci_rect = pygame.Rect(300, 470, 200, 30)
        self.esqueci_senha_button = Button(esqueci_rect, "Esqueci minha senha", self.LIGHT_BLUE, self.WHITE)
        
        # Botão Criar Conta
        criar_conta_rect = pygame.Rect(300, 510, 200, 30)
        self.criar_conta_button = Button(criar_conta_rect, "Criar minha conta", self.LIGHT_BLUE, self.WHITE)
    
    def validate_input(self):
        """
        Valida os dados inseridos nos campos usando os componentes.
        
        Returns:
            tuple: (bool, str) - (é_válido, mensagem_erro)
        """
        username = self.username_field.get_text().strip()
        password = self.password_field.get_text()
        
        validation = self.auth.validate_credentials_format(username, password)
        
        if not validation['valid']:
            return False, validation['errors'][0]  # Retorna o primeiro erro
        
        return True, ""
    
    def show_message(self, message, color, duration=3000):
        """
        Exibe uma mensagem temporária na tela.
        
        Args:
            message (str): Mensagem a ser exibida
            color (tuple): Cor da mensagem (R, G, B)
            duration (int): Duração em milissegundos
        """
        self.message = message
        self.message_color = color
        self.message_timer = pygame.time.get_ticks() + duration
    
    def handle_login(self):
        """
        Processa o login do usuário usando os dados dos componentes.
        """
        is_valid, error_msg = self.validate_input()
        
        if not is_valid:
            self.show_message(error_msg, self.RED)
            return
        
        # Obter dados dos componentes
        username = self.username_field.get_text().strip()
        password = self.password_field.get_text()
        
        # Tentar fazer login
        result = self.auth.login(username, password)
        
        if result['success']:
            self.show_message(result['message'], self.GREEN)
            self.current_user = self.auth.get_current_user()
            self.login_successful = True
            # Aguardar um pouco antes de sair para mostrar a mensagem
            pygame.time.wait(1500)
            self.running = False
        else:
            self.show_message(result['message'], self.RED)
            # Limpar senha em caso de erro
            self.password_field.clear()
    
    def handle_forgot_password(self):
        """
        Processa a solicitação de recuperação de senha.
        """
        username = self.username_field.get_text().strip()
        
        if not username:
            self.show_message("Digite seu nome de usuário primeiro", self.RED)
            return
        
        result = self.auth.reset_password_request(username)
        self.show_message(result['message'], self.RED if not result['success'] else self.GREEN)
    
    def handle_events(self):
        """
        Processa os eventos do pygame usando os componentes modulares.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.return_to_menu = True
                    self.running = False
                
                elif event.key == pygame.K_TAB:
                    # Navegar entre campos
                    if self.username_field.is_active:
                        self.username_field.set_active(False)
                        self.password_field.set_active(True)
                    else:
                        self.password_field.set_active(False)
                        self.username_field.set_active(True)
                
                elif event.key == pygame.K_RETURN:
                    self.handle_login()
                
                elif event.key == pygame.K_BACKSPACE:
                    # Remover último caractere do campo ativo
                    if self.username_field.is_active:
                        self.username_field.remove_char()
                    elif self.password_field.is_active:
                        self.password_field.remove_char()
                
                else:
                    # Adicionar caractere ao campo ativo
                    if event.unicode.isprintable():
                        if self.username_field.is_active:
                            self.username_field.add_char(event.unicode)
                        elif self.password_field.is_active:
                            self.password_field.add_char(event.unicode)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                
                # Verificar clique nos campos
                if self.username_field.contains_point(mouse_pos):
                    self.username_field.set_active(True)
                    self.password_field.set_active(False)
                elif self.password_field.contains_point(mouse_pos):
                    self.password_field.set_active(True)
                    self.username_field.set_active(False)
                else:
                    # Desativar campos se clicar fora
                    self.username_field.set_active(False)
                    self.password_field.set_active(False)
                
                # Verificar clique nos botões
                if self.login_button.contains_point(mouse_pos):
                    self.handle_login()
                elif self.voltar_button.contains_point(mouse_pos):
                    self.return_to_menu = True
                    self.running = False
                elif self.esqueci_senha_button.contains_point(mouse_pos):
                    self.handle_forgot_password()
                elif self.criar_conta_button.contains_point(mouse_pos):
                    self.go_to_register = True
                    self.running = False
    
    def draw(self):
        """
        Desenha todos os elementos da tela usando os componentes modulares.
        """
        # Limpar tela
        self.screen.fill(self.BLACK)
        
        # Título
        title_text = self.font_large.render("Login", True, self.WHITE)
        title_rect = title_text.get_rect(center=(self.screen_width // 2, 150))
        self.screen.blit(title_text, title_rect)
        
        # Desenhar componentes
        self.username_field.draw(self.screen, self.font_small, self.font_medium)
        self.password_field.draw(self.screen, self.font_small, self.font_medium)
        self.login_button.draw(self.screen, self.font_medium)
        self.voltar_button.draw(self.screen, self.font_medium)
        self.esqueci_senha_button.draw(self.screen, self.font_small)
        self.criar_conta_button.draw(self.screen, self.font_small)
        
        # Desenhar mensagem se houver
        current_time = pygame.time.get_ticks()
        if self.message and current_time < self.message_timer:
            message_text = self.font_medium.render(self.message, True, self.message_color)
            message_rect = message_text.get_rect(center=(self.screen_width // 2, 550))
            self.screen.blit(message_text, message_rect)
        elif current_time >= self.message_timer:
            self.message = ""
        
        # Atualizar tela
        pygame.display.flip()
    
    def run(self):
        """
        Loop principal da tela de login.
        
        Returns:
            str or dict: Resultado da execução
            - "register": Usuário quer ir para cadastro
            - "quit": Usuário quer sair
            - dict: Dados do usuário se login bem-sucedido
            - None: Voltar para home
        """
        self.init_pygame()
        
        while self.running:
            self.handle_events()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()
        
        # Retornar resultado no formato esperado pelo NavigationManager
        if self.login_successful:
            return self.current_user  # Retorna dados do usuário
        elif self.go_to_register:
            return "register"  # Navegar para cadastro
        elif self.return_to_menu:
            return "quit"  # Sair/voltar
        else:
            return None  # Voltar para home

# Exemplo de uso
if __name__ == "__main__":
    login_screen = LoginScreen()
    result = login_screen.run()
    
    if result['success']:
        print(f"Login bem-sucedido! Usuário: {result['user']['username']}")
    else:
        print("Login cancelado ou falhou")