import pygame
import os
import sys

# Adicionar o diretório pai ao path para importar componentes
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from components import Button
from dashboard.metrics import PlayerMetrics
from dashboard.ranking import PlayerRanking
from session_manager import SessionManager

class DashboardScreen:
    def __init__(self, user_data):
        pygame.init()
        self.screen = pygame.display.set_mode((1000, 700))
        pygame.display.set_caption("FlappyPush - Dashboard")
        self.clock = pygame.time.Clock()
        self.running = True
        self.user_data = user_data or {"username": "Jogador", "id": 1}
        self.session = SessionManager()
        self.current_user = None
        
        # Cores
        self.BLACK = (0, 0, 0)
        self.WHITE = (255, 255, 255)
        self.BLUE = (0, 100, 200)
        self.GREEN = (0, 200, 0)
        self.GRAY = (128, 128, 128)
        self.LIGHT_GRAY = (200, 200, 200)
        self.DARK_GRAY = (64, 64, 64)
        
        # Fontes
        self.title_font = pygame.font.Font(None, 48)
        self.subtitle_font = pygame.font.Font(None, 32)
        self.text_font = pygame.font.Font(None, 24)
        
        # Componentes
        self.metrics = PlayerMetrics(self.user_data)
        self.ranking = PlayerRanking()
        
        # Botões
        self.create_buttons()
        
        # Carregar dados iniciais
        self.refresh_data()
        
    def create_buttons(self):
        """Cria os botões da interface"""
        # Botão Jogar
        self.play_button = Button(
            x=400, y=600, width=200, height=50,
            text="Jogar Agora",
            font_size=24,
            colors={
                'normal': self.GREEN,
                'hover': (0, 150, 0),
                'pressed': (0, 100, 0),
                'text': self.WHITE,
                'border': self.WHITE
            }
        )
        
        # Botão Logout
        self.logout_button = Button(
            x=850, y=20, width=120, height=40,
            text="Sair",
            font_size=20,
            colors={
                'normal': self.GRAY,
                'hover': (100, 100, 100),
                'pressed': (80, 80, 80),
                'text': self.WHITE,
                'border': self.WHITE
            }
        )
        
        # Botão Atualizar
        self.refresh_button = Button(
            x=720, y=20, width=120, height=40,
            text="Atualizar",
            font_size=20,
            colors={
                'normal': self.BLUE,
                'hover': (0, 80, 160),
                'pressed': (0, 60, 120),
                'text': self.WHITE,
                'border': self.WHITE
            }
        )
    
    def handle_events(self):
        """Gerencia eventos do dashboard"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return "quit"
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "logout"
                elif event.key == pygame.K_SPACE:
                    return "game"
                elif event.key == pygame.K_F5:
                    self.refresh_data()
            
            # Eventos dos botões
            if self.play_button.handle_event(event):
                return "game"
            
            if self.logout_button.handle_event(event):
                return "logout"
            
            if self.refresh_button.handle_event(event):
                self.refresh_data()
                
        return None
    
    def refresh_data(self):
        """Atualiza os dados das métricas e ranking com informações reais do banco de dados"""
        try:
            # Verificar se há usuário logado
            self.current_user = self.session.get_current_user()
            
            if self.current_user:
                # Atualizar dados do usuário atual
                self.user_data = {
                    "username": self.current_user.get('username', 'Jogador'),
                    "id": self.current_user.get('id', 1)
                }
            
            # Atualizar componentes
            self.metrics.refresh_data()
            self.ranking.refresh_data()
            
        except Exception as e:
            print(f"Erro ao atualizar dados: {e}")
    
    def draw_header(self):
        """Desenha o cabeçalho do dashboard"""
        # Título
        title_text = self.title_font.render("Dashboard - FlappyPush", True, self.WHITE)
        self.screen.blit(title_text, (30, 20))
        
        # Saudação ao usuário personalizada
        if self.current_user:
            username = self.current_user.get('username', 'Jogador')
        else:
            username = self.user_data.get("username", "Jogador")
        welcome_text = self.subtitle_font.render(f"Bem-vindo, {username}!", True, self.LIGHT_GRAY)
        self.screen.blit(welcome_text, (30, 70))
        
        # Linha divisória
        pygame.draw.line(self.screen, self.GRAY, (30, 110), (970, 110), 2)
    
    def draw_layout(self):
        """Desenha o layout principal dividido"""
        # Área das métricas (esquerda)
        metrics_rect = pygame.Rect(30, 130, 460, 450)
        pygame.draw.rect(self.screen, self.DARK_GRAY, metrics_rect)
        pygame.draw.rect(self.screen, self.WHITE, metrics_rect, 2)
        
        # Título da seção de métricas
        metrics_title = self.subtitle_font.render("Suas Estatísticas", True, self.WHITE)
        self.screen.blit(metrics_title, (50, 145))
        
        # Área do ranking (direita)
        ranking_rect = pygame.Rect(510, 130, 460, 450)
        pygame.draw.rect(self.screen, self.DARK_GRAY, ranking_rect)
        pygame.draw.rect(self.screen, self.WHITE, ranking_rect, 2)
        
        # Título da seção de ranking
        ranking_title = self.subtitle_font.render("Ranking dos Jogadores", True, self.WHITE)
        self.screen.blit(ranking_title, (530, 145))
        
        return metrics_rect, ranking_rect
    
    def draw(self):
        """Desenha todos os elementos do dashboard"""
        # Limpar tela
        self.screen.fill(self.BLACK)
        
        # Desenhar cabeçalho
        self.draw_header()
        
        # Desenhar layout principal
        metrics_rect, ranking_rect = self.draw_layout()
        
        # Desenhar métricas do jogador
        self.metrics.draw(self.screen, metrics_rect)
        
        # Desenhar ranking
        self.ranking.draw(self.screen, ranking_rect)
        
        # Desenhar botões
        self.play_button.draw(self.screen, self.text_font)
        self.logout_button.draw(self.screen, self.text_font)
        self.refresh_button.draw(self.screen, self.text_font)
        
        # Instruções na parte inferior
        instructions = [
            "ESPAÇO: Jogar | ESC: Sair | F5: Atualizar dados"
        ]
        
        y_pos = 660
        for instruction in instructions:
            text = self.text_font.render(instruction, True, self.LIGHT_GRAY)
            text_rect = text.get_rect()
            text_rect.centerx = self.screen.get_width() // 2
            text_rect.y = y_pos
            self.screen.blit(text, text_rect)
            y_pos += 25
        
        # Atualizar tela
        pygame.display.flip()
    
    def run(self):
        """Loop principal do dashboard"""
        while self.running:
            result = self.handle_events()
            if result:
                return result
                
            self.draw()
            self.clock.tick(60)
        
        return "quit"

# Exemplo de uso
if __name__ == "__main__":
    user_data = {"username": "TestUser", "id": 1}
    dashboard = DashboardScreen(user_data)
    result = dashboard.run()
    print(f"Resultado: {result}")
    pygame.quit()