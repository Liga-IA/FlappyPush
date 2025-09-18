import pygame
import os
import sys

# Adicionar o diretório pai ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from db import GameDatabase
    from session_manager import SessionManager
except ImportError:
    GameDatabase = None
    SessionManager = None

class PlayerMetrics:
    """Componente para exibir métricas e estatísticas do jogador"""
    
    def __init__(self, user_data):
        self.user_data = user_data
        self.font = pygame.font.Font(None, 24)
        self.title_font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 20)
        
        # Inicializar gerenciadores
        self.db = GameDatabase() if GameDatabase else None
        self.session = SessionManager() if SessionManager else None
        
        # Cores
        self.WHITE = (255, 255, 255)
        self.GREEN = (0, 200, 0)
        self.BLUE = (100, 150, 255)
        self.YELLOW = (255, 255, 0)
        self.LIGHT_GRAY = (200, 200, 200)
        self.GRAY = (128, 128, 128)
        
        # Dados das métricas (apenas dados reais disponíveis)
        self.metrics_data = {
            'best_score': 0,
            'total_time_played': 0.0  # em segundos
        }
        
        # Carregar dados reais se possível
        self.load_metrics_data()
    
    def load_metrics_data(self):
        """Carrega os dados reais das métricas do banco de dados"""
        if not self.db or not self.session:
            # Usar dados padrão se não houver banco ou sessão
            self.metrics_data.update({
                'best_score': 0,
                'total_time_played': 0.0
            })
            return
        
        try:
            # Obter usuário atual da sessão
            current_user = self.session.get_current_user()
            
            if current_user:
                user_id = current_user.get('id')
                
                # Buscar métricas usando a função consultar_metricas
                user_metrics = self.db.consultar_metricas(user_id)
                
                if user_metrics:
                    # Mapear dados do banco para o formato esperado
                    self.metrics_data.update({
                        'best_score': user_metrics['score_maximo'],
                        'total_time_played': user_metrics['tempo_total']  # já em segundos
                    })
                else:
                    # Dados padrão para usuário sem estatísticas
                    self.metrics_data.update({
                        'best_score': 0,
                        'total_time_played': 0.0
                    })
            else:
                # Usuário não logado - dados zerados
                self.metrics_data.update({
                    'best_score': 0,
                    'total_time_played': 0.0
                })
                
        except Exception as e:
            print(f"Erro ao carregar métricas: {e}")
            # Em caso de erro, usar dados padrão
            self.metrics_data.update({
                'best_score': 0,
                'total_time_played': 0.0
            })
    
    def refresh_data(self):
        """Atualiza os dados das métricas"""
        self.load_metrics_data()
    
    def format_time(self, seconds):
        """Formata tempo em segundos para horas, minutos e segundos"""
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes}min {secs}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f"{hours}h {minutes}min"
    
    def draw_metric_item(self, surface, x, y, label, value, color=None):
        """Desenha um item de métrica individual"""
        if color is None:
            color = self.WHITE
        
        # Label
        label_text = self.small_font.render(f"{label}:", True, self.LIGHT_GRAY)
        surface.blit(label_text, (x, y))
        
        # Valor
        value_text = self.font.render(str(value), True, color)
        value_rect = value_text.get_rect()
        value_rect.right = x + 400
        value_rect.y = y
        surface.blit(value_text, value_rect)
        
        return y + 30
    
    def draw_progress_bar(self, surface, x, y, width, progress, color):
        """Desenha uma barra de progresso"""
        # Fundo da barra
        bg_rect = pygame.Rect(x, y, width, 20)
        pygame.draw.rect(surface, self.GRAY, bg_rect)
        
        # Progresso
        if progress > 0:
            progress_width = int(width * progress)
            progress_rect = pygame.Rect(x, y, progress_width, 20)
            pygame.draw.rect(surface, color, progress_rect)
        
        # Borda
        pygame.draw.rect(surface, self.WHITE, bg_rect, 2)
    
    def draw(self, surface, rect):
        """Desenha todas as métricas do jogador"""
        x = rect.x + 20
        y = rect.y + 40
        
        # Seção: Estatísticas Gerais
        section_title = self.title_font.render("📊 Estatísticas Gerais", True, self.BLUE)
        surface.blit(section_title, (x, y))
        y += 40
        
        # Métricas disponíveis no banco de dados
        y = self.draw_metric_item(surface, x, y, "Melhor Pontuação", self.metrics_data['best_score'], self.GREEN)
        
        y += 20
        
        # Seção: Tempo Jogado
        section_title = self.title_font.render("⏱️ Tempo & Conquistas", True, self.BLUE)
        surface.blit(section_title, (x, y))
        y += 40
        
        # Tempo jogado formatado
        time_played = self.format_time(self.metrics_data['total_time_played'])
        y = self.draw_metric_item(surface, x, y, "Tempo Jogado", time_played, self.WHITE)
        
        y += 20
        
        # Dica motivacional
        if y < rect.bottom - 60:
            tip_text = "💡 Melhore sua pontuação para subir no ranking!"
            tip_surface = self.small_font.render(tip_text, True, self.LIGHT_GRAY)
            tip_rect = tip_surface.get_rect()
            tip_rect.centerx = rect.centerx
            tip_rect.y = rect.bottom - 40
            surface.blit(tip_surface, tip_rect)

# Exemplo de uso
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((500, 600))
    clock = pygame.time.Clock()
    
    user_data = {"username": "TestUser", "id": 1}
    metrics = PlayerMetrics(user_data)
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        screen.fill((0, 0, 0))
        rect = pygame.Rect(10, 10, 480, 580)
        pygame.draw.rect(screen, (64, 64, 64), rect)
        
        metrics.draw(screen, rect)
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()