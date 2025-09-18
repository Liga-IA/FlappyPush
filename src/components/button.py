import pygame

class Button:
    """
    Componente reutilizável para botões interativos.
    
    Este componente pode ser usado em qualquer tela que precise de botões,
    como menus, formulários, diálogos, etc.
    """
    
    def __init__(self, rect=None, text="", background_color=(100, 100, 100), text_color=(255, 255, 255), 
                 x=None, y=None, width=None, height=None, font_size=None, colors=None):
        """
        Inicializa o botão.
        
        Args:
            rect (pygame.Rect): Retângulo do botão (alternativa aos parâmetros x,y,width,height)
            text (str): Texto do botão
            background_color (tuple): Cor de fundo do botão
            text_color (tuple): Cor do texto
            x (int): Posição X (alternativa ao rect)
            y (int): Posição Y (alternativa ao rect)
            width (int): Largura (alternativa ao rect)
            height (int): Altura (alternativa ao rect)
            font_size (int): Tamanho da fonte (não usado atualmente)
            colors (dict): Dicionário de cores personalizadas
        """
        # Se x, y, width, height foram fornecidos, criar rect
        if x is not None and y is not None and width is not None and height is not None:
            self.rect = pygame.Rect(x, y, width, height)
        elif rect is not None:
            self.rect = rect
        else:
            # Valores padrão se nenhum parâmetro de posição for fornecido
            self.rect = pygame.Rect(0, 0, 100, 50)
            
        self.text = text
        self.is_hovered = False
        self.is_pressed = False
        self.enabled = True
        
        # Cores padrão (podem ser customizadas)
        if colors and isinstance(colors, dict):
            # Se um dicionário de cores foi fornecido, usar essas cores
            self.colors = {
                'background': colors.get('normal', background_color),
                'background_hover': colors.get('hover', self._lighten_color(colors.get('normal', background_color), 30)),
                'background_pressed': colors.get('pressed', self._darken_color(colors.get('normal', background_color), 30)),
                'background_disabled': (80, 80, 80),
                'text': colors.get('text', text_color),
                'text_disabled': (120, 120, 120),
                'border': colors.get('border', (255, 255, 255)),
                'border_disabled': (100, 100, 100)
            }
        else:
            # Usar cores padrão
            self.colors = {
                'background': background_color,
                'background_hover': self._lighten_color(background_color, 30),
                'background_pressed': self._darken_color(background_color, 30),
                'background_disabled': (80, 80, 80),
                'text': text_color,
                'text_disabled': (120, 120, 120),
                'border': (255, 255, 255),
                'border_disabled': (100, 100, 100)
            }
    
    def _lighten_color(self, color, amount):
        """
        Clareia uma cor adicionando um valor a cada componente RGB.
        
        Args:
            color (tuple): Cor RGB original
            amount (int): Quantidade a ser adicionada
        
        Returns:
            tuple: Nova cor RGB
        """
        return tuple(min(255, c + amount) for c in color)
    
    def _darken_color(self, color, amount):
        """
        Escurece uma cor subtraindo um valor de cada componente RGB.
        
        Args:
            color (tuple): Cor RGB original
            amount (int): Quantidade a ser subtraída
        
        Returns:
            tuple: Nova cor RGB
        """
        return tuple(max(0, c - amount) for c in color)
    
    def set_colors(self, **colors):
        """
        Permite customizar as cores do componente.
        
        Args:
            **colors: Dicionário com as cores a serem alteradas
                     (background, background_hover, background_pressed, 
                      background_disabled, text, text_disabled, border, border_disabled)
        """
        self.colors.update(colors)
    
    def set_text(self, text):
        """
        Define o texto do botão.
        
        Args:
            text (str): Novo texto do botão
        """
        self.text = text
    
    def set_enabled(self, enabled):
        """
        Define se o botão está habilitado.
        
        Args:
            enabled (bool): True se o botão deve estar habilitado
        """
        self.enabled = enabled
        if not enabled:
            self.is_hovered = False
            self.is_pressed = False
    
    def contains_point(self, pos):
        """
        Verifica se um ponto está dentro do botão.
        
        Args:
            pos (tuple): Posição (x, y) a ser verificada
        
        Returns:
            bool: True se o ponto está dentro do botão
        """
        return self.rect.collidepoint(pos) and self.enabled
    
    def handle_mouse_motion(self, pos):
        """
        Atualiza o estado de hover baseado na posição do mouse.
        
        Args:
            pos (tuple): Posição atual do mouse
        
        Returns:
            bool: True se o estado de hover mudou
        """
        old_hovered = self.is_hovered
        self.is_hovered = self.contains_point(pos)
        return old_hovered != self.is_hovered
    
    def handle_mouse_down(self, pos):
        """
        Processa o evento de mouse pressionado.
        
        Args:
            pos (tuple): Posição onde o mouse foi pressionado
        
        Returns:
            bool: True se o botão foi pressionado
        """
        if self.contains_point(pos):
            self.is_pressed = True
            return True
        return False
    
    def handle_mouse_up(self, pos):
        """
        Processa o evento de mouse solto.
        
        Args:
            pos (tuple): Posição onde o mouse foi solto
        
        Returns:
            bool: True se o botão foi clicado (pressionado e solto no mesmo botão)
        """
        if self.is_pressed:
            self.is_pressed = False
            if self.contains_point(pos):
                return True
        return False
    
    def handle_event(self, event):
        """
        Processa eventos pygame de forma unificada.
        
        Args:
            event (pygame.event.Event): Evento a ser processado
        
        Returns:
            bool: True se o botão foi clicado
        """
        if event.type == pygame.MOUSEMOTION:
            self.handle_mouse_motion(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Botão esquerdo
                self.handle_mouse_down(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:  # Botão esquerdo
                return self.handle_mouse_up(event.pos)
        return False
    
    def get_current_background_color(self):
        """
        Retorna a cor de fundo atual baseada no estado do botão.
        
        Returns:
            tuple: Cor RGB atual
        """
        if not self.enabled:
            return self.colors['background_disabled']
        elif self.is_pressed:
            return self.colors['background_pressed']
        elif self.is_hovered:
            return self.colors['background_hover']
        else:
            return self.colors['background']
    
    def get_current_text_color(self):
        """
        Retorna a cor do texto atual baseada no estado do botão.
        
        Returns:
            tuple: Cor RGB atual
        """
        return self.colors['text_disabled'] if not self.enabled else self.colors['text']
    
    def get_current_border_color(self):
        """
        Retorna a cor da borda atual baseada no estado do botão.
        
        Returns:
            tuple: Cor RGB atual
        """
        return self.colors['border_disabled'] if not self.enabled else self.colors['border']
    
    def draw(self, screen, font):
        """
        Desenha o botão na tela.
        
        Args:
            screen (pygame.Surface): Superfície onde desenhar
            font (pygame.font.Font): Fonte para o texto
        """
        # Obter cores atuais baseadas no estado
        bg_color = self.get_current_background_color()
        text_color = self.get_current_text_color()
        border_color = self.get_current_border_color()
        
        # Desenhar fundo do botão
        pygame.draw.rect(screen, bg_color, self.rect)
        
        # Desenhar borda
        pygame.draw.rect(screen, border_color, self.rect, 2)
        
        # Desenhar texto centralizado
        text_surface = font.render(self.text, True, text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
    
    def reset_state(self):
        """
        Reseta o estado do botão (remove hover e pressed).
        """
        self.is_hovered = False
        self.is_pressed = False