import pygame

class InputField:
    def __init__(self, rect, label, is_password=False, max_length=25):
        self.rect = rect
        self.label = label
        self.is_password = is_password
        self.max_length = max_length
        self.text = ""
        self.is_active = False
        
        # Cores padrão (podem ser customizadas)
        self.colors = {
            'background': (255, 255, 255),  # WHITE
            'border_active': (0, 100, 200),  # BLUE
            'border_inactive': (128, 128, 128),  # GRAY
            'text': (0, 0, 0),  # BLACK
            'label': (255, 255, 255),  # WHITE
            'cursor': (0, 0, 0)  # BLACK
        }
    
    def set_colors(self, **colors):
        self.colors.update(colors)
    
    def set_text(self, text):
        self.text = text[:self.max_length]
    
    def add_char(self, char):
        if len(self.text) < self.max_length:
            self.text += char
            return True
        return False
    
    def remove_char(self):
        if self.text:
            self.text = self.text[:-1]
            return True
        return False
    
    def clear(self):
        self.text = ""
    
    def set_active(self, active):
        self.is_active = active
    
    def contains_point(self, pos):
        return self.rect.collidepoint(pos)
    
    def draw(self, screen, font_small, font_medium):
        # Cor da borda baseada no estado
        border_color = self.colors['border_active'] if self.is_active else self.colors['border_inactive']
        
        # Desenhar campo
        pygame.draw.rect(screen, self.colors['background'], self.rect)
        pygame.draw.rect(screen, border_color, self.rect, 2)
        
        # Desenhar rótulo
        label_surface = font_small.render(self.label, True, self.colors['label'])
        screen.blit(label_surface, (self.rect.x, self.rect.y - 25))
        
        # Preparar texto para exibição
        display_text = "*" * len(self.text) if self.is_password else self.text
        if len(display_text) > 25:  # Limitar exibição
            display_text = display_text[:25] + "..."
        
        # Desenhar texto
        text_surface = font_medium.render(display_text, True, self.colors['text'])
        text_rect = text_surface.get_rect()
        text_rect.centery = self.rect.centery
        text_rect.x = self.rect.x + 10
        screen.blit(text_surface, text_rect)
        
        # Cursor piscante para campo ativo
        if self.is_active and pygame.time.get_ticks() % 1000 < 500:
            cursor_x = text_rect.right + 2
            cursor_y1 = self.rect.y + 5
            cursor_y2 = self.rect.y + self.rect.height - 5
            pygame.draw.line(screen, self.colors['cursor'], (cursor_x, cursor_y1), (cursor_x, cursor_y2), 2)
    
    def get_text(self):
        return self.text
    
    def is_empty(self):
        return len(self.text.strip()) == 0