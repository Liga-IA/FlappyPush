import pygame
import os
import sys

# Adicionar o diretório pai ao path para importar componentes
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from components import Button

class HomeScreen:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((800, 600))
        pygame.display.set_caption("FlappyPush - Tela Inicial")
        self.clock = pygame.time.Clock()
        self.running = True
        self.next_screen = None
        
        # Cores
        self.BLACK = (0, 0, 0)
        self.WHITE = (255, 255, 255)
        self.BLUE = (0, 100, 200)
        self.GREEN = (0, 200, 0)
        
        # Fontes
        self.title_font = pygame.font.Font(None, 72)
        self.desc_font = pygame.font.Font(None, 32)
        self.small_font = pygame.font.Font(None, 24)
        
        # Carregar e configurar GIF (usando primeira frame como imagem estática)
        self.load_gif()
        
        # Criar botão "Iniciar Jogo" - posicionado mais abaixo para evitar sobreposição
        button_width = 200
        button_height = 50
        button_x = (800 - button_width) // 2
        button_y = 500  # Movido para baixo para dar mais espaço
        
        button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
        self.start_button = Button(
            rect=button_rect,
            text="Iniciar Jogo",
            background_color=(0, 150, 0),
            text_color=(255, 255, 255)
        )
        
    def load_gif(self):
        """Carrega o GIF animado (usando primeira frame)"""
        try:
            gif_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 
                                  "flappy_bird_resize_article_hero_1.gif")
            # Para simplificar, vamos usar uma imagem estática por enquanto
            # Em uma implementação completa, seria necessário usar uma biblioteca como Pillow para GIFs animados
            self.gif_image = pygame.image.load(gif_path)
            # Redimensionar se necessário
            self.gif_image = pygame.transform.scale(self.gif_image, (200, 150))
        except:
            # Se não conseguir carregar o GIF, criar um retângulo colorido como placeholder
            self.gif_image = pygame.Surface((200, 150))
            self.gif_image.fill(self.BLUE)
            
    def handle_events(self):
        """Gerencia eventos da tela inicial"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return "quit"
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                    return "quit"
                elif event.key == pygame.K_RETURN:
                    return "login"
            
            # Processar eventos do botão
            if event.type == pygame.MOUSEMOTION:
                self.start_button.handle_mouse_motion(event.pos)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Botão esquerdo
                    self.start_button.handle_mouse_down(event.pos)
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:  # Botão esquerdo
                    if self.start_button.handle_mouse_up(event.pos):
                        return "login"
                
        return None
    
    def draw(self):
        """Desenha todos os elementos da tela inicial"""
        # Limpar tela
        self.screen.fill(self.BLACK)
        
        # Desenhar GIF/imagem animada (centralizada no topo)
        gif_rect = self.gif_image.get_rect()
        gif_rect.centerx = self.screen.get_width() // 2
        gif_rect.y = 50
        self.screen.blit(self.gif_image, gif_rect)
        
        # Título "FlappyPush" centralizado
        title_text = self.title_font.render("FlappyPush", True, self.WHITE)
        title_rect = title_text.get_rect()
        title_rect.centerx = self.screen.get_width() // 2
        title_rect.y = gif_rect.bottom + 30
        self.screen.blit(title_text, title_rect)
        
        # Descrição do jogo
        desc_lines = [
            "Um jogo desafiador onde você controla um pássaro",
            "através de obstáculos usando flexões!",
            "",
            "Use sua webcam para fazer flexões e manter",
            "o pássaro voando. Quanto mais flexões,",
            "maior sua pontuação!"
        ]
        
        y_offset = title_rect.bottom + 30
        for line in desc_lines:
            if line:  # Pular linhas vazias
                desc_text = self.desc_font.render(line, True, self.WHITE)
                desc_rect = desc_text.get_rect()
                desc_rect.centerx = self.screen.get_width() // 2
                desc_rect.y = y_offset
                self.screen.blit(desc_text, desc_rect)
            y_offset += 30  # Espaçamento reduzido para compactar o texto
        
        # Desenhar botão
        self.start_button.draw(self.screen, self.desc_font)
        
        # Instruções na parte inferior
        instruction_text = self.small_font.render("Pressione ENTER ou clique no botão para começar | ESC para sair", True, self.WHITE)
        instruction_rect = instruction_text.get_rect()
        instruction_rect.centerx = self.screen.get_width() // 2
        instruction_rect.y = self.screen.get_height() - 30
        self.screen.blit(instruction_text, instruction_rect)
        
        # Atualizar tela
        pygame.display.flip()
    
    def run(self):
        """Loop principal da tela inicial"""
        while self.running:
            result = self.handle_events()
            if result:
                return result
                
            self.draw()
            self.clock.tick(60)
        
        return "quit"

# Exemplo de uso
if __name__ == "__main__":
    home = HomeScreen()
    result = home.run()
    print(f"Resultado: {result}")
    pygame.quit()