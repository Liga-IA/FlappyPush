import sys
import os
from datetime import datetime

# Adicionar o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

try:
    from db import GameDatabase
    from session_manager import SessionManager
except ImportError:
    GameDatabase = None
    SessionManager = None

class GameMetrics:
    """Classe para gerenciar métricas do jogo FlappyPush"""
    
    def __init__(self, user_data=None):
        self.user_data = user_data
        self.db = GameDatabase() if GameDatabase else None
        self.session = SessionManager() if SessionManager else None
        
        # Métricas da sessão atual
        self.session_start_time = None
        self.session_score = 0
        self.session_stage = 0
        self.game_active = False
        
    def start_game(self):
        """Inicia uma nova sessão de jogo"""
        self.session_start_time = datetime.now()
        self.session_score = 0
        self.session_stage = 0
        self.game_active = True
        
    def end_game(self, final_score, final_stage):
        """Finaliza a sessão de jogo e salva as métricas"""
        if not self.game_active or not self.session_start_time:
            return
            
        self.session_score = final_score
        self.session_stage = final_stage
        self.game_active = False
        
        # Calcular tempo de jogo
        session_duration = (datetime.now() - self.session_start_time).total_seconds()
        
        # Obter user_id do user_data ou do SessionManager
        user_id = None
        if self.user_data and 'id' in self.user_data:
            user_id = self.user_data['id']
        elif self.session and self.session.is_logged_in():
            user_id = self.session.get_user_id()
        
        # Salvar no banco de dados se disponível
        if self.db and user_id:
            try:
                # Atualizar score máximo se necessário
                self.db.atualizar_score_maximo(user_id, final_score)
                
                # Acumular tempo de jogo
                self.db.acumular_tempo(user_id, session_duration)
                
                print(f"Métricas salvas no banco: Score {final_score}, Tempo {session_duration:.1f}s, User ID {user_id}")
                
            except Exception as e:
                print(f"Erro ao salvar métricas: {e}")
        else:
            print(f"Sessão finalizada: Score {final_score}, Tempo {session_duration:.1f}s (não salvo - usuário não identificado)")
            
    def reset_session(self):
        """Reseta as métricas da sessão atual"""
        self.session_start_time = None
        self.session_score = 0
        self.session_stage = 0
        self.game_active = False
        
    def get_session_summary(self):
        """Retorna um resumo das métricas da sessão atual"""
        summary = {
            'current_score': self.session_score,
            'current_stage': self.session_stage,
            'max_score': 0,
            'total_time': 0.0
        }
        
        # Buscar dados históricos do banco se disponível
        if self.db and self.user_data and 'id' in self.user_data:
            try:
                user_id = self.user_data['id']
                metrics_data = self.db.consultar_metricas(user_id)
                
                if metrics_data:
                    summary['max_score'] = metrics_data.get('score_maximo', 0)
                    summary['total_time'] = metrics_data.get('tempo_total', 0.0)
                    
            except Exception as e:
                print(f"Erro ao buscar métricas históricas: {e}")
                
        return summary
    
    def get_metrics_summary(self):
        """Retorna um resumo das métricas para exibição no game over"""
        if not self.session_start_time:
            return {
                'final_score': 0,
                'max_stage': 0,
                'game_duration': 0.0,
                'max_score': 0
            }
        
        game_duration = (datetime.now() - self.session_start_time).total_seconds()
        
        summary = {
            'final_score': self.session_score,
            'max_stage': self.session_stage,
            'game_duration': game_duration,
            'max_score': 0
        }
        
        # Buscar score máximo do banco se disponível
        if self.db and self.user_data and 'id' in self.user_data:
            try:
                user_id = self.user_data['id']
                metrics_data = self.db.consultar_metricas(user_id)
                
                if metrics_data:
                    summary['max_score'] = metrics_data.get('score_maximo', 0)
                    
            except Exception as e:
                print(f"Erro ao buscar score máximo: {e}")
                
        return summary
    
    def save_to_database(self):
        """Salva as métricas no banco de dados"""
        # Este método é chamado após end_game, então as métricas já foram salvas
        # Mantemos para compatibilidade
        pass