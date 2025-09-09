import sys, time, random, pygame
from collections import deque
import cv2 as cv, mediapipe as mp

# ──--- CONFIGURAÇÕES BÁSICAS ---─────────────────────────────────────────────────
pygame.init()
FONT_BIG   = pygame.font.SysFont(None, 64)
FONT_SMALL = pygame.font.SysFont(None, 50)
BG_COLOR   = (0, 0, 0)
TXT_COLOR  = (99, 245, 255)
COUNTDOWN  = 3                       # segundos por fase de calibração
PREVIEW_WIN = "MediaPipe FaceMesh Preview"

mp_drawing = mp.solutions.drawing_utils
mp_face_mesh = mp.solutions.face_mesh

# ──--- PARÂMETROS DE TELA E FILTRO ---────────────────────────────────────────────
WINDOW_SCALE = 2  # escala da janela (0.5 a 1.0)
SMOOTH_ALPHA = 0.2   # suavização exponencial
MOV_THRESH   = 0.02  # limiar para ignorar pequenos movimentos

# ──--- FUNÇÕES utilitárias ---───────────────────────────────────────────────────

def load_assets():
    orig_bird = pygame.image.load("bird_sprite.png").convert_alpha()
    w, h = orig_bird.get_size()
    new_w = max(1, int(w * 0.1))  # pássaro menor (10% do original)
    new_h = max(1, int(h * 0.1))
    bird_img = pygame.transform.scale(orig_bird, (new_w, new_h))
    pipe_img = pygame.image.load("pipe_sprite_single.png").convert_alpha()
    return bird_img, pipe_img


def reset_game_state(win_size):
    bird_frame = bird_img.get_rect()
    bird_frame.center = (win_size[0] // 6, win_size[1] // 2)
    return dict(
        bird=bird_frame,
        pipes=deque(),  # cada pipe: {'top': rect, 'bot': rect, 'scored': False}
        spawn_timer=0,
        time_between=40,
        dist_between=500,
        vel=lambda: 500/40,
        stage=1,
        score=0,
        start_time=time.time(),
        level_time=time.time(),
        space=int(win_size[1] * 0.30),
        running=True,
        prev_t=0.0,
        t=0.0
    )


def calibrate_range(face_mesh, cam, screen, win_size):
    sw, sh = win_size
    phases = ["Posição ALTA: braços estendidos", "Posição BAIXA: braços dobrados"]
    results_vals = []
    for instr in phases:
        detected = False; timer_start = None
        while True:
            for e in pygame.event.get():
                if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_q):
                    cam.release(); cv.destroyAllWindows(); pygame.quit(); sys.exit()
            ok, frame = cam.read();
            if not ok: continue
            rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
            res = face_mesh.process(rgb)
            if res.multi_face_landmarks:
                if not detected:
                    detected = True; timer_start = time.time()
                secs = max(0, COUNTDOWN - int(time.time() - timer_start))
                if secs == 0:
                    y_val = res.multi_face_landmarks[0].landmark[94].y
                    results_vals.append(y_val); break
                msg = f"{instr}: {secs}s"
            else:
                detected = False; msg = f"Aguardando rosto para {instr}"
            disp = cv.flip(rgb, 1)
            disp = cv.resize(disp, (sw, sh))
            screen.blit(pygame.surfarray.make_surface(disp.swapaxes(0,1)), (0,0))
            txt = FONT_BIG.render(msg, True, TXT_COLOR)
            screen.blit(txt, txt.get_rect(center=(sw//2, sh//2)))
            pygame.display.flip()
        time.sleep(0.5)
    return results_vals[0], results_vals[1]

# ──--- INITIALIZAÇÃO CAMERA & JANELA ---──────────────────────────────────────────
VID_CAP = cv.VideoCapture("/dev/video1", cv.CAP_V4L2)
cam_w = int(VID_CAP.get(cv.CAP_PROP_FRAME_WIDTH)); cam_h = int(VID_CAP.get(cv.CAP_PROP_FRAME_HEIGHT))
width = int(cam_w * WINDOW_SCALE); height = int(cam_h * WINDOW_SCALE)
screen = pygame.display.set_mode((width, height), 0)

bird_img, pipe_img = load_assets()
pipe_img = pygame.transform.scale(pipe_img, (pipe_img.get_width(), height))
pipe_template = pipe_img.get_rect()
cv.namedWindow(PREVIEW_WIN, cv.WINDOW_AUTOSIZE)

# ──--- LOOP PRINCIPAL ---────────────────────────────────────────────────────────
with mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True,
                           min_detection_confidence=0.5,
                           min_tracking_confidence=0.5) as face_mesh:

    y_top, y_bot = calibrate_range(face_mesh, VID_CAP, screen, (width, height))
    state = reset_game_state((width, height))

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_q):
                VID_CAP.release(); cv.destroyAllWindows(); pygame.quit(); sys.exit()

        if not state["running"]:
            txt = FONT_BIG.render("Game Over!", True, TXT_COLOR)
            screen.fill(BG_COLOR)
            screen.blit(txt, txt.get_rect(center=(width//2, height//2)))
            pygame.display.flip(); pygame.time.wait(1500)
            y_top, y_bot = calibrate_range(face_mesh, VID_CAP, screen, (width, height))
            state = reset_game_state((width, height)); continue

        ok, frame = VID_CAP.read();
        if not ok: continue
        rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB); res = face_mesh.process(rgb)

        # preview separado
        df = frame.copy()
        if res.multi_face_landmarks:
            mp_drawing.draw_landmarks(df, res.multi_face_landmarks[0], mp_face_mesh.FACEMESH_TESSELATION)
        cv.imshow(PREVIEW_WIN, df); cv.waitKey(1)

        # background do jogo
        disp = cv.flip(rgb, 1); disp = cv.resize(disp, (width, height))
        screen.blit(pygame.surfarray.make_surface(disp.swapaxes(0,1)), (0,0))

        # controle do pássaro pela flexão
        if res.multi_face_landmarks:
            raw_t = (res.multi_face_landmarks[0].landmark[94].y - y_top) / (y_bot - y_top)
            raw_t = max(0.0, min(1.0, raw_t))
            if abs(raw_t - state['prev_t']) < MOV_THRESH:
                raw_t = state['prev_t']
            state['prev_t'] = raw_t
            state['t'] = SMOOTH_ALPHA * raw_t + (1 - SMOOTH_ALPHA) * state['t']
            state['bird'].centery = state['t'] * (height - bird_img.get_height())

        # movimentação, score e dificuldade
        # loop invertido para evitar skipping
        for pipe in state['pipes']:
            pipe['top'].x -= state['vel'](); pipe['bot'].x -= state['vel']()
            if not pipe['scored'] and pipe['top'].right < state['bird'].x:
                state['score'] += state['stage']
                pipe['scored'] = True
        # remove pipes fora da tela
        if state['pipes'] and state['pipes'][0]['top'].right < 0:
            state['pipes'].popleft()

        # colisão e game over
        if any(state['bird'].colliderect(pipe['top']) or state['bird'].colliderect(pipe['bot']) for pipe in state['pipes']):
            state['running'] = False

        # spawn de novos pipes
        if state['spawn_timer'] == 0:
            ph = pipe_template.height; miny=120-ph; maxy=height-state['space']-ph-120
            ty = random.randint(miny, maxy)
            top_rect = pipe_template.copy(); top_rect.x=width; top_rect.y=ty
            bot_rect = pipe_template.copy(); bot_rect.x=width; bot_rect.y=ty+ph+state['space']
            state['pipes'].append({'top': top_rect,'bot': bot_rect,'scored': False})
        state['spawn_timer'] += 1
        if state['spawn_timer'] >= state['time_between']:
            state['spawn_timer'] = 0

        # dificuldade progressiva
        if time.time() - state['level_time'] > 15 and state['stage'] < 100:
            state['level_time'] = time.time(); state['stage'] += 1
            state['dist_between'] = max(300, state['dist_between'] * 9 // 10)
            state['time_between'] = max(20, state['time_between'] * 9 // 10)

        # render final e HUD
        screen.blit(bird_img, state['bird'])
        for pipe in state['pipes']:
            screen.blit(pygame.transform.flip(pipe_img,0,1), pipe['top'])
            screen.blit(pipe_img, pipe['bot'])
        hud = FONT_SMALL.render(f"Score: {state['score']}  Stage: {state['stage']}", True, TXT_COLOR)
        screen.blit(hud, (20,20))
        pygame.display.flip()