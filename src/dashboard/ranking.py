import pygame
import os
import sys

# Adicionar o diretório pai ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from db import GameDatabase
except ImportError:
    GameDatabase = None

try:
    from session_manager import SessionManager
except ImportError:
    SessionManager = None

class PlayerRanking:
    """Componente para exibir o ranking dos jogadores"""
    
    def __init__(self):
        self.font = pygame.font.Font(None, 22)
        self.title_font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 18)
        self.header_font = pygame.font.Font(None, 20)
        
        # Cores
        self.WHITE = (255, 255, 255)
        self.GOLD = (255, 215, 0)
        self.SILVER = (192, 192, 192)
        self.BRONZE = (205, 127, 50)
        self.GREEN = (0, 200, 0)
        self.BLUE = (100, 150, 255)
        self.LIGHT_GRAY = (200, 200, 200)
        self.GRAY = (128, 128, 128)
        self.DARK_GRAY = (64, 64, 64)
        
        # Inicializar sessão se disponível
        self.session = SessionManager() if SessionManager else None
        
        # Dados do ranking (iniciais/mock)
        self.ranking_data = []
        
        # Carregar dados reais se possível
        self.load_ranking_data()
    
    def load_ranking_data(self):
        """Carrega os dados reais do ranking do banco de dados"""
        if not GameDatabase:
            # Usar dados vazios se não houver banco
            self.ranking_data = []
            return
        
        try:
            db = GameDatabase()
            # Buscar ranking real usando a função listar_ranking
            ranking_raw = db.listar_ranking(10)  # Top 10 jogadores
            
            # Converter para formato esperado pela interface
            self.ranking_data = []
            for i, player in enumerate(ranking_raw, 1):
                player_data = {
                    "position": i,
                    "username": player[0],  # nome
                    "best_score": player[1],  # score_maximo
                    "total_time": player[2]  # tempo_total
                }
                self.ranking_data.append(player_data)
                
        except Exception as e:
            print(f"Erro ao carregar ranking: {e}")
            # Fallback para dados vazios em caso de erro
            self.ranking_data = []
    
    def refresh_data(self):
        """Atualiza os dados do ranking"""
        self.load_ranking_data()
    
    def get_position_color(self, position):
        """Retorna a cor baseada na posição no ranking"""
        if position == 1:
            return self.GOLD
        elif position == 2:
            return self.SILVER
        elif position == 3:
            return self.BRONZE
        elif position <= 5:
            return self.GREEN
        else:
            return self.WHITE
    
    def get_position_medal(self, position):
        """Retorna o símbolo da medalha baseado na posição"""
        if position == 1:
            return "1°"  # Primeiro lugar
        elif position == 2:
            return "2°"  # Segundo lugar
        elif position == 3:
            return "3°"  # Terceiro lugar
        else:
            return f"{position}°"
    
    def get_medal(self, position):
        """Retorna o símbolo da medalha para as primeiras posições"""
        medals = {1: "1°", 2: "2°", 3: "3°"}
        return medals.get(position, "")
    
    def format_time(self, seconds):
        """Formata o tempo em segundos para formato legível"""
        try:
            # Garantir que seconds é um número válido
            seconds = float(seconds) if seconds else 0.0
            
            if seconds < 60:
                return f"{seconds:.1f}s"
            elif seconds < 3600:
                minutes = int(seconds // 60)
                secs = seconds % 60
                return f"{minutes}m {secs:.1f}s"
            else:
                hours = int(seconds // 3600)
                minutes = int((seconds % 3600) // 60)
                secs = seconds % 60
                return f"{hours}h {minutes}m {secs:.1f}s"
        except (ValueError, TypeError):
            return "0.0s"
    
    def calculate_level(self, score):
        """Calcula o nível baseado na pontuação"""
        if score >= 200:
            return 8
        elif score >= 150:
            return 6
        elif score >= 100:
            return 5
        elif score >= 75:
            return 4
        elif score >= 50:
            return 3
        elif score >= 25:
            return 2
        else:
            return 1
    
    def draw_header(self, surface, x, y, width):
        """Desenha o cabeçalho da tabela de ranking"""
        # Fundo do cabeçalho
        header_rect = pygame.Rect(x, y, width - 40, 30)
        pygame.draw.rect(surface, self.DARK_GRAY, header_rect)
        pygame.draw.rect(surface, self.WHITE, header_rect, 1)
        
        # Colunas do cabeçalho
        headers = [
            ("Pos", 50),
            ("Jogador", 150),
            ("Pontos", 80),
            ("Tempo", 80)
        ]
        
        current_x = x + 10
        for header, width_col in headers:
            header_text = self.header_font.render(header, True, self.LIGHT_GRAY)
            surface.blit(header_text, (current_x, y + 8))
            current_x += width_col
        
        return y + 35
    
    def draw_player_row(self, surface, x, y, width, player_data, is_highlighted=False):
        """Desenha uma linha do ranking para um jogador"""
        # Fundo da linha
        row_rect = pygame.Rect(x, y, width - 40, 25)
        if is_highlighted:
            pygame.draw.rect(surface, (40, 40, 80), row_rect)  # Destaque para o jogador atual
        elif player_data["position"] % 2 == 0:
            pygame.draw.rect(surface, (32, 32, 32), row_rect)  # Linhas alternadas
        
        pygame.draw.rect(surface, self.GRAY, row_rect, 1)
        
        # Posição com medalha/cor
        position_color = self.get_position_color(player_data["position"])
        position_text = self.get_position_medal(player_data["position"])
        pos_surface = self.font.render(position_text, True, position_color)
        surface.blit(pos_surface, (x + 10, y + 5))
        
        # Nome do jogador
        username = player_data["username"]
        if len(username) > 12:  # Truncar nomes muito longos
            username = username[:12] + "..."
        
        name_color = self.WHITE
        if is_highlighted:
            name_color = self.GOLD
        
        name_surface = self.font.render(username, True, name_color)
        surface.blit(name_surface, (x + 60, y + 5))
        
        # Melhor pontuação
        score_surface = self.font.render(str(player_data["best_score"]), True, self.GREEN)
        score_rect = score_surface.get_rect()
        score_rect.right = x + 280
        score_rect.y = y + 5
        surface.blit(score_surface, score_rect)
        
        # Tempo Total (formatado)
        total_time = player_data.get("total_time", 0)
        time_formatted = self.format_time(total_time)
        time_surface = self.font.render(time_formatted, True, self.BLUE)
        time_rect = time_surface.get_rect()
        time_rect.right = x + 360
        time_rect.y = y + 5
        surface.blit(time_surface, time_rect)
        
        return y + 30
    
    def draw(self, surface, rect):
        """Desenha o ranking completo"""
        x = rect.x + 20
        y = rect.y + 40
        width = rect.width
        
        # Título da seção
        section_title = self.title_font.render("Ranking dos Jogadores", True, self.BLUE)
        surface.blit(section_title, (x, y))
        
        # Subtítulo
        subtitle = self.font.render("Top 10 Jogadores", True, self.BLUE)
        surface.blit(subtitle, (x, y + 25))
        y += 50
        
        # Verificar se há dados
        if not self.ranking_data:
            no_data_text = self.font.render("Nenhum dado de ranking disponível", True, self.GRAY)
            no_data_rect = no_data_text.get_rect()
            no_data_rect.centerx = rect.centerx
            no_data_rect.y = y + 50
            surface.blit(no_data_text, no_data_rect)
            return
        
        # Desenhar cabeçalho da tabela
        y = self.draw_header(surface, x, y, width)
        
        # Desenhar jogadores
        visible_players = self.ranking_data[:10]  # Mostrar apenas top 10
        
        for player in visible_players:
            # Verificar se é o jogador atual
            is_current_player = False
            if self.session:
                current_user = self.session.get_current_user()
                if current_user and player["username"] == current_user.get('nome', ''):
                    is_current_player = True
            
            if y + 30 > rect.bottom - 20:  # Verificar se ainda cabe na tela
                break
                
            y = self.draw_player_row(surface, x, y, width, player, is_current_player)
        
        # Informações adicionais na parte inferior
        if y < rect.bottom - 60:
            # Linha separadora
            pygame.draw.line(surface, self.GRAY, (x, y + 10), (x + width - 60, y + 10), 1)
            
            # Estatísticas gerais
            stats_y = y + 25
            total_players = len(self.ranking_data)
            stats_text = f"Total de jogadores: {total_players}"
            stats_surface = self.small_font.render(stats_text, True, self.LIGHT_GRAY)
            surface.blit(stats_surface, (x, stats_y))
            
            # Dica
            tip_text = "Dica: Melhore sua pontuação para subir no ranking!"
            tip_surface = self.small_font.render(tip_text, True, self.LIGHT_GRAY)
            tip_rect = tip_surface.get_rect()
            tip_rect.centerx = rect.centerx
            tip_rect.y = rect.bottom - 25
            surface.blit(tip_surface, tip_rect)

# Exemplo de uso
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((500, 600))
    clock = pygame.time.Clock()
    
    ranking = PlayerRanking()
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        screen.fill((0, 0, 0))
        rect = pygame.Rect(10, 10, 480, 580)
        pygame.draw.rect(screen, (64, 64, 64), rect)
        
        ranking.draw(screen, rect)
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()