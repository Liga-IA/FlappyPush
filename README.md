# FlappyPushUp 🐦💪

Um jogo Flappy Bird controlado por exercícios físicos usando detecção facial e movimentos corporais.

## 🚀 Configuração do Ambiente

### Pré-requisitos
- Python 3.12 (OBRIGATÓRIO - Python 3.13 não é compatível com mediapipe)
- Windows, macOS ou Linux
- Webcam para detecção facial

### Instalação

1. **Clone o repositório**
   ```bash
   git clone <url-do-repositorio>
   cd FlappyPushUp
   ```

2. **Crie um ambiente virtual com Python 3.12**
   ```bash
   # Windows
   py -3.12 -m venv venv_py312
   .\game_venv\bin\Activate.ps1
   
   # Linux/macOS
   python3.12 -m venv venv_py312
   source venv_py312/bin/activate
   ```

3. **Instale as dependências**
   ```bash
   pip install -r requirements.txt
   ```

4. **Execute o jogo**
   ```bash
   python main.py
   ```

## 🎮 Como Jogar

- Use movimentos corporais para controlar o pássaro
- Faça flexões ou movimentos para cima para fazer o pássaro voar
- Evite os obstáculos
- Quanto mais você se exercita, mais pontos ganha!

## 📁 Estrutura do Projeto

```
FlappyPushUp/
├── assets/                 # Recursos visuais e sonoros
│   ├── backgrounds/        # Imagens de fundo
│   ├── sprites/           # Sprites dos personagens
│   ├── effects/           # Efeitos visuais
│   └── ui/               # Interface do usuário
├── config/               # Configurações do jogo
│   └── config.py         # Constantes e configurações
├── src/                  # Código fonte principal
│   ├── assets.py         # Gerenciamento de recursos
│   ├── face_detection.py # Detecção facial
│   ├── game.py          # Lógica principal do jogo
│   └── ui.py            # Interface do usuário
├── DB/                  # Banco de dados
├── main.py             # Arquivo principal
└── requirements.txt    # Dependências do projeto
```

## 🔧 Dependências Principais

- **mediapipe==0.10.21** - Detecção facial e landmarks
- **opencv-contrib-python==4.11.0.86** - Processamento de imagem
- **pygame==2.6.1** - Engine do jogo
- **numpy==1.26.4** - Computação numérica
- **matplotlib==3.10.6** - Visualização de dados

## ⚠️ Problemas Conhecidos

- **Python 3.13**: Não é compatível com mediapipe. Use Python 3.12.
- **Webcam**: Certifique-se de que sua webcam está funcionando e não está sendo usada por outro aplicativo.

## 🤝 Contribuindo

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🎯 Roadmap

- [ ] Adicionar mais tipos de exercícios
- [ ] Sistema de ranking online
- [ ] Modo multiplayer
- [ ] Integração com dispositivos fitness
- [ ] Análise de performance dos exercícios

---

**Divirta-se jogando e se exercitando! 🎮💪**