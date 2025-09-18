import pygame
import os
import sys

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from home.home_screen import HomeScreen
from home.navigation import NavigationManager

class FlappyPushApp:
    """Aplicação principal do FlappyPush que gerencia todo o fluxo do jogo"""
    
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("FlappyPush - Jogo de Flexões")
        
        self.running = True
        self.navigation = NavigationManager()
        
        # Configurações globais
        self.setup_global_settings()
    
    def setup_global_settings(self):
        """Configura as configurações globais do pygame"""
        # Configurar mixer para sons (se necessário no futuro)
        try:
            pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
            pygame.mixer.init()
        except pygame.error:
            print("Aviso: Sistema de áudio não disponível")
        
        # Configurar ícone da janela (se existir)
        try:
            icon_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
                                   "bird_sprite.png")
            if os.path.exists(icon_path):
                icon = pygame.image.load(icon_path)
                pygame.display.set_icon(icon)
        except:
            pass  # Ignorar se não conseguir carregar o ícone
    
    def run_home_screen(self):
        """Executa a tela inicial"""
        try:
            home_screen = HomeScreen()
            return home_screen.run()
        except Exception as e:
            print(f"Erro na tela inicial: {e}")
            return "quit"
    
    def show_error_screen(self, error_message):
        """Mostra uma tela de erro simples"""
        screen = pygame.display.set_mode((600, 400))
        font = pygame.font.Font(None, 36)
        small_font = pygame.font.Font(None, 24)
        clock = pygame.time.Clock()
        
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                        return "home"
            
            screen.fill((50, 50, 50))
            
            # Título do erro
            error_title = font.render("Erro na Aplicação", True, (255, 100, 100))
            error_rect = error_title.get_rect()
            error_rect.centerx = screen.get_width() // 2
            error_rect.y = 100
            screen.blit(error_title, error_rect)
            
            # Mensagem do erro
            error_text = small_font.render(error_message, True, (255, 255, 255))
            text_rect = error_text.get_rect()
            text_rect.centerx = screen.get_width() // 2
            text_rect.y = 180
            screen.blit(error_text, text_rect)
            
            # Instruções
            instruction = small_font.render("Pressione ENTER ou ESC para voltar ao início", True, (200, 200, 200))
            inst_rect = instruction.get_rect()
            inst_rect.centerx = screen.get_width() // 2
            inst_rect.y = 250
            screen.blit(instruction, inst_rect)
            
            pygame.display.flip()
            clock.tick(60)
    
    def run(self):
        """Loop principal da aplicação"""
        print("🎮 Iniciando FlappyPush...")
        print("📱 Jogo de flexões com detecção por webcam")
        print("🏠 Carregando tela inicial...")
        
        current_screen = "home"
        
        try:
            while self.running:
                if current_screen == "home":
                    print("🏠 Executando tela inicial")
                    result = self.run_home_screen()
                    
                elif current_screen == "login":
                    print("🔐 Navegando para login")
                    result = self.navigation.navigate_to_login()
                    
                elif current_screen == "register":
                    print("📝 Navegando para cadastro")
                    result = self.navigation.navigate_to_register()
                    
                elif current_screen == "dashboard":
                    print("📊 Navegando para dashboard")
                    result = self.navigation.navigate_to_dashboard()
                    
                elif current_screen == "game":
                    print("🎮 Iniciando jogo")
                    result = self.navigation.navigate_to_game()
                    
                elif current_screen == "quit":
                    print("👋 Encerrando aplicação")
                    self.running = False
                    break
                    
                else:
                    print(f"⚠️ Tela desconhecida: {current_screen}")
                    result = "home"
                
                # Processar resultado da navegação
                if result == "quit":
                    print("👋 Usuário solicitou saída")
                    self.running = False
                elif result in ["home", "login", "register", "dashboard", "game"]:
                    current_screen = result
                    print(f"🔄 Mudando para tela: {current_screen}")
                else:
                    print(f"⚠️ Resultado inesperado: {result}, voltando para home")
                    current_screen = "home"
        
        except KeyboardInterrupt:
            print("\n⚠️ Interrompido pelo usuário (Ctrl+C)")
        
        except Exception as e:
            print(f"❌ Erro crítico na aplicação: {e}")
            error_result = self.show_error_screen(f"Erro: {str(e)}")
            if error_result == "home":
                # Tentar reiniciar
                return self.run()
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Limpa recursos e encerra a aplicação"""
        print("🧹 Limpando recursos...")
        try:
            pygame.mixer.quit()
        except:
            pass
        
        try:
            pygame.quit()
        except:
            pass
        
        print("✅ Aplicação encerrada com sucesso")

def main():
    """Função principal para executar a aplicação"""
    try:
        app = FlappyPushApp()
        app.run()
    except Exception as e:
        print(f"❌ Erro fatal ao iniciar aplicação: {e}")
        input("Pressione Enter para sair...")

if __name__ == "__main__":
    main()