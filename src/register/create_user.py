import pygame
import sys
import os

# Adicionar o diretório pai ao path para permitir importações
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import GameDatabase as Database
from components import InputField, Button

class CreateUserScreen:
    def __init__(self, screen_width=800, screen_height=600):
        """
        Inicializa a tela de criação de usuário do jogo usando componentes modulares.
        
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
        
        # Componentes da interface
        self.username_field = None
        self.password_field = None
        self.cadastrar_button = None
        self.voltar_button = None
        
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
        
        # Banco de dados
        self.db = Database()
        
    # Configuração de tela    
    def init_pygame(self):
        """
        Inicializa o pygame e configura a tela e componentes.
        """
        pygame.init()
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("FlappyPushUp - Novo Jogador")
        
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
        self.username_field = InputField(username_rect, "Nome de Usuário:", max_length=20)
        self.username_field.set_active(True)  # Começa ativo
        
        # Campo de senha
        password_rect = pygame.Rect(300, 320, 200, 40)
        self.password_field = InputField(password_rect, "Senha:", is_password=True, max_length=20)
        
        # Botão Cadastrar
        cadastrar_rect = pygame.Rect(250, 400, 120, 50)
        self.cadastrar_button = Button(cadastrar_rect, "Cadastrar", self.BLUE, self.WHITE)
        
        # Botão Voltar
        voltar_rect = pygame.Rect(430, 400, 120, 50)
        self.voltar_button = Button(voltar_rect, "Voltar", self.GRAY, self.WHITE)
    
    # Validação de entrada
    def validate_input(self):
        """
        Valida os dados inseridos nos campos usando os componentes.
        
        Returns:
            tuple: (bool, str) - (é_válido, mensagem_erro)
        """
        username = self.username_field.get_text().strip()
        password = self.password_field.get_text()
        
        if not username:
            return False, "Nome vazio!"
        
        if len(username) < 3:
            return False, "Nome de usuário deve ter pelo menos 3 caracteres!"
        
        if not password:
            return False, "Senha não pode estar vazia!"
        
        if len(password) < 4:
            return False, "Senha deve ter pelo menos 4 caracteres!"
        
        return True, ""
    
    # Mensagem de erro
    def show_message(self, message, color, duration=3000):
        self.message = message
        self.message_color = color
        self.message_timer = pygame.time.get_ticks() + duration
    
    
    # Processamento de cadastro
    def handle_cadastro(self):
        """
        Processa o cadastro do usuário usando os dados dos componentes.
        """
        is_valid, error_msg = self.validate_input()
        
        if not is_valid:
            self.show_message(error_msg, self.RED)
            return
        
        # Obter dados dos componentes
        username = self.username_field.get_text().strip()
        password = self.password_field.get_text()
        
        # Tentar registrar o usuário
        success = self.db.registrar_usuario(username, password)
        
        if success:
            self.show_message(f"Usuário '{username}' cadastrado com sucesso!", self.GREEN)
            # Limpar campos após sucesso
            self.username_field.clear()
            self.password_field.clear()
            self.username_field.set_active(True)
            self.password_field.set_active(False)
        else:
            self.show_message(f"Erro: Usuário '{username}' já existe!", self.RED)
    
    # Gerenciamento de eventos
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
                    self.handle_cadastro()
                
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
                
                # Verificar clique nos botões
                elif self.cadastrar_button.handle_mouse_down(mouse_pos):
                    pass  # O clique será processado no mouse_up
                elif self.voltar_button.handle_mouse_down(mouse_pos):
                    pass  # O clique será processado no mouse_up
            
            elif event.type == pygame.MOUSEBUTTONUP:
                mouse_pos = pygame.mouse.get_pos()
                
                # Processar cliques nos botões
                if self.cadastrar_button.handle_mouse_up(mouse_pos):
                    self.handle_cadastro()
                elif self.voltar_button.handle_mouse_up(mouse_pos):
                    self.return_to_menu = True
                    self.running = False
            
            elif event.type == pygame.MOUSEMOTION:
                mouse_pos = pygame.mouse.get_pos()
                
                # Atualizar estado de hover dos botões
                self.cadastrar_button.handle_mouse_motion(mouse_pos)
                self.voltar_button.handle_mouse_motion(mouse_pos)
    
    # Renderização
    def draw(self):
        """
        Desenha todos os elementos da tela usando os componentes modulares.
        """
        # Limpar tela
        self.screen.fill(self.BLACK)
        
        # Título
        title_text = self.font_large.render("Cadastro de Usuário", True, self.WHITE)
        title_rect = title_text.get_rect(center=(self.screen_width // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # Desenhar componentes
        self.username_field.draw(self.screen, self.font_small, self.font_medium)
        self.password_field.draw(self.screen, self.font_small, self.font_medium)
        self.cadastrar_button.draw(self.screen, self.font_medium)
        self.voltar_button.draw(self.screen, self.font_medium)
        
        # Desenhar mensagem se houver
        if self.message and pygame.time.get_ticks() < self.message_timer:
            message_surface = self.font_small.render(self.message, True, self.message_color)
            message_rect = message_surface.get_rect(center=(self.screen_width // 2, 500))
            self.screen.blit(message_surface, message_rect)
        elif pygame.time.get_ticks() >= self.message_timer:
            self.message = ""  # Limpar mensagem expirada
        
        # Atualizar tela
        pygame.display.flip()
    
    # Loop principal
    def run(self):
        """
        Loop principal da tela de cadastro.
        
        Returns:
            bool: True se deve retornar ao menu, False caso contrário
        """
        self.init_pygame()
        
        while self.running:
            self.handle_events()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()
        return self.return_to_menu


# Exemplo de uso
if __name__ == "__main__":
    screen = CreateUserScreen()
    screen.run()
    
    
    
    