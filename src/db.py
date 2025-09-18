import sqlite3
import hashlib
from datetime import datetime
import os

class GameDatabase:
    def __init__(self, db_path=None):
        """
        Inicializa a conexão com o banco de dados e cria as tabelas se não existirem.
        """
        if db_path is None:
            # Caminho absoluto para o banco de dados
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            self.db_path = os.path.join(project_root, "DB", "flappy.db")
        else:
            self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """
        Cria as tabelas de usuários e métricas se não existirem.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabela de usuários
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT UNIQUE NOT NULL,
                senha TEXT NOT NULL,
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabela de métricas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS metricas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER NOT NULL,
                score_maximo INTEGER DEFAULT 0,
                tempo_total REAL DEFAULT 0.0,
                data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        print("Banco de dados inicializado com sucesso!")
    
    def hash_password(self, password):
        """
        Cria um hash da senha para armazenamento seguro.
        """
        return hashlib.sha256(password.encode()).hexdigest()
    
    def registrar_usuario(self, nome, senha):
        """
        Registra um novo usuário no sistema.
        Retorna True se bem-sucedido, False se o usuário já existe.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            senha_hash = self.hash_password(senha)
            cursor.execute(
                "INSERT INTO usuarios (nome, senha) VALUES (?, ?)",
                (nome, senha_hash)
            )
            usuario_id = cursor.lastrowid
            
            # Criar registro inicial de métricas para o usuário
            cursor.execute(
                "INSERT INTO metricas (usuario_id) VALUES (?)",
                (usuario_id,)
            )
            
            conn.commit()
            print(f"Usuário '{nome}' registrado com sucesso!")
            return True
            
        except sqlite3.IntegrityError:
            print(f"Erro: Usuário '{nome}' já existe!")
            return False
        finally:
            conn.close()
    
    def login_usuario(self, nome, senha):
        """
        Verifica as credenciais do usuário.
        Retorna o ID do usuário se bem-sucedido, None caso contrário.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        senha_hash = self.hash_password(senha)
        cursor.execute(
            "SELECT id FROM usuarios WHERE nome = ? AND senha = ?",
            (nome, senha_hash)
        )
        
        resultado = cursor.fetchone()
        conn.close()
        
        if resultado:
            print(f"Login bem-sucedido para '{nome}'!")
            return resultado[0]  # Retorna o ID do usuário
        else:
            print("Credenciais inválidas!")
            return None
    
    def atualizar_score_maximo(self, usuario_id, novo_score):
        """
        Atualiza o score máximo apenas se o novo score for maior que o anterior.
        Retorna True se o score foi atualizado, False caso contrário.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Buscar o score máximo atual
        cursor.execute(
            "SELECT score_maximo FROM metricas WHERE usuario_id = ?",
            (usuario_id,)
        )
        
        resultado = cursor.fetchone()
        if not resultado:
            conn.close()
            return False
        
        score_atual = resultado[0]
        
        # Atualizar apenas se o novo score for maior
        if novo_score > score_atual:
            cursor.execute(
                "UPDATE metricas SET score_maximo = ?, data_atualizacao = CURRENT_TIMESTAMP WHERE usuario_id = ?",
                (novo_score, usuario_id)
            )
            conn.commit()
            conn.close()
            print(f"Novo recorde! Score máximo atualizado para {novo_score}")
            return True
        else:
            conn.close()
            print(f"Score {novo_score} não supera o recorde atual de {score_atual}")
            return False
    
    def acumular_tempo(self, usuario_id, tempo_sessao):
        """
        Acumula o tempo de jogo à métrica de tempo total do usuário.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE metricas SET tempo_total = tempo_total + ?, data_atualizacao = CURRENT_TIMESTAMP WHERE usuario_id = ?",
            (tempo_sessao, usuario_id)
        )
        
        conn.commit()
        conn.close()
        print(f"Tempo de {tempo_sessao:.2f} segundos adicionado ao total")
    
    def consultar_metricas(self, usuario_id):
        """
        Consulta as métricas de um usuário específico.
        Retorna um dicionário com as métricas ou None se não encontrado.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            """SELECT u.nome, m.score_maximo, m.tempo_total, m.data_atualizacao 
               FROM usuarios u 
               JOIN metricas m ON u.id = m.usuario_id 
               WHERE u.id = ?""",
            (usuario_id,)
        )
        
        resultado = cursor.fetchone()
        conn.close()
        
        if resultado:
            return {
                'nome': resultado[0],
                'score_maximo': resultado[1],
                'tempo_total': resultado[2],
                'data_atualizacao': resultado[3]
            }
        return None
    
    def listar_ranking(self, limite=10):
        """
        Lista o ranking dos melhores jogadores por score máximo.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            """SELECT u.nome, m.score_maximo, m.tempo_total 
               FROM usuarios u 
               JOIN metricas m ON u.id = m.usuario_id 
               ORDER BY m.score_maximo DESC 
               LIMIT ?""",
            (limite,)
        )
        
        resultados = cursor.fetchall()
        conn.close()
        
        return resultados
