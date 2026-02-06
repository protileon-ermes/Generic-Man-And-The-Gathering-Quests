from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import sys
import math
import random
import time
import json
import os
from PIL import Image

textures = {}

azimuth = 0
elevation = 30    
distance = 0
incidence = 45
distance = 30
twist = 0
mouse_down = False
last_mouse_x = 0
last_mouse_y = 0
player_pos = [0, 0] 
walking_angle = 0  
last_direction = 'forward' 
tempo_do_dia = 0.0  
velocidade_dia = 0.2
mostrar_menu = True

GRID_SIZE = 50

ITEMS = []
ITEM_TYPES = ["graveto", "pedra", "arvore", "animal"]
ITEM_COLORS = {
    "graveto": (0.55, 0.27, 0.07),
    "pedra": (0.5, 0.5, 0.5),
    "arvore": (0.0, 0.6, 0.0),
    "animal": (1.0, 1.0, 0.0),
}
NOME_VISUAL = {
    "graveto": "Graveto",
    "pedra": "Pedra",
    "arvore": "Madeira",
    "animal": "Animal",
    "fruta": "Fruta",
}
objetivo = None
objetivo_desc = ""
vitoria = False
inventario = {
    "graveto": 0,
    "pedra": 0,
    "arvore": 0,
    "animal": 0,
    "fruta": 0 
}
RANKING_FILE = "ranking.json"
ranking = []
start_time = None
tempo_final = None

def draw_menu():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 800, 0, 600) 

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, textures["menu"])
    glColor3f(1, 1, 1)

    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(0, 0)
    glTexCoord2f(1, 0); glVertex2f(800, 0)
    glTexCoord2f(1, 1); glVertex2f(800, 600)
    glTexCoord2f(0, 1); glVertex2f(0, 600)
    glEnd()

    glDisable(GL_TEXTURE_2D)

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

    glutSwapBuffers()

def carregar_ranking():
    global ranking
    if os.path.exists(RANKING_FILE):
        with open(RANKING_FILE, "r") as f:
            ranking = json.load(f)

def salvar_ranking():
    with open(RANKING_FILE, "w") as f:
        json.dump(ranking, f)

def atualizar_ranking(novo_tempo):
    global ranking
    ranking.append(novo_tempo)
    ranking = sorted(ranking)[:5]
    salvar_ranking()

def carregar_textura(nome, caminho):
    img = Image.open(caminho).convert("RGBA")
    img = img.transpose(Image.FLIP_TOP_BOTTOM)
    img_data = img.tobytes()
    largura, altura = img.size

    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, largura, altura, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    if nome == "grama":
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    else:
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)

    textures[nome] = tex_id

def draw_chao_com_textura():
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, textures["grama"])
    tamanho = GRID_SIZE // 2
    glColor3f(1, 1, 1)

    repeat = GRID_SIZE

    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex3f(-tamanho, 0, -tamanho)
    glTexCoord2f(repeat, 0); glVertex3f(tamanho, 0, -tamanho)
    glTexCoord2f(repeat, repeat); glVertex3f(tamanho, 0, tamanho)
    glTexCoord2f(0, repeat); glVertex3f(-tamanho, 0, tamanho)
    glEnd()

    glDisable(GL_TEXTURE_2D)

def draw_faixa_floresta():
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, textures["floresta"])
    glColor4f(1, 1, 1, 1)

    r = GRID_SIZE // 2
    altura = 8
    base = 0

    # Frente (Z+)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex3f(-r, base, r + 0.01)
    glTexCoord2f(1, 0); glVertex3f(r, base, r + 0.01)
    glTexCoord2f(1, 1); glVertex3f(r, base + altura, r + 0.01)
    glTexCoord2f(0, 1); glVertex3f(-r, base + altura, r + 0.01)
    glEnd()

    # Trás (Z-)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex3f(r, base, -r - 0.01)
    glTexCoord2f(1, 0); glVertex3f(-r, base, -r - 0.01)
    glTexCoord2f(1, 1); glVertex3f(-r, base + altura, -r - 0.01)
    glTexCoord2f(0, 1); glVertex3f(r, base + altura, -r - 0.01)
    glEnd()

    # Direita (X+)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex3f(r + 0.01, base, -r)
    glTexCoord2f(1, 0); glVertex3f(r + 0.01, base, r)
    glTexCoord2f(1, 1); glVertex3f(r + 0.01, base + altura, r)
    glTexCoord2f(0, 1); glVertex3f(r + 0.01, base + altura, -r)
    glEnd()

    # Esquerda (X-)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex3f(-r - 0.01, base, r)
    glTexCoord2f(1, 0); glVertex3f(-r - 0.01, base, -r)
    glTexCoord2f(1, 1); glVertex3f(-r - 0.01, base + altura, -r)
    glTexCoord2f(0, 1); glVertex3f(-r - 0.01, base + altura, r)
    glEnd()

    glDisable(GL_TEXTURE_2D)

def draw_ciclo_dia_noite():
    global tempo_do_dia
    tempo_do_dia = (tempo_do_dia + velocidade_dia) % 360

    raio = 26
    ang_rad = math.radians(tempo_do_dia)

    sol_x = raio * math.cos(ang_rad)
    sol_y = raio * math.sin(ang_rad)
    lua_x = -sol_x
    lua_y = -sol_y

    intensidade = max(0, math.sin(ang_rad))
    if intensidade > 0.05:
        glEnable(GL_LIGHT0)
        luz_dia = [1.0 * intensidade, 1.0 * intensidade, 0.8 * intensidade, 1.0]
        pos_sol = [sol_x, sol_y, 0.0, 1.0]
        glLightfv(GL_LIGHT0, GL_POSITION, pos_sol)
        glLightfv(GL_LIGHT0, GL_DIFFUSE, luz_dia)
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.2, 0.2, 0.2, 1.0])
    else:
        glEnable(GL_LIGHT0)
        luz_noite = [0.2, 0.2, 0.4, 1.0] 
        pos_lua = [lua_x, lua_y, 0.0, 1.0]
        glLightfv(GL_LIGHT0, GL_POSITION, pos_lua)
        glLightfv(GL_LIGHT0, GL_DIFFUSE, luz_noite)
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.1, 0.1, 0.2, 1.0])
        
    if intensidade > 0.1:
        glClearColor(0.2 + 0.5 * intensidade, 0.4 + 0.5 * intensidade, 1.0, 1.0)
    else:
        glClearColor(0.0, 0.0, 0.0, 1.0)

        random.seed(42)
        glDisable(GL_LIGHTING)
        glColor3f(1, 1, 1)
        glPointSize(2)
        glBegin(GL_POINTS)
        for _ in range(100):
            x = random.uniform(-GRID_SIZE, GRID_SIZE)
            y = random.uniform(5, 30)
            z = random.uniform(-GRID_SIZE, GRID_SIZE)
            glVertex3f(x, y, z)
        glEnd()
        glEnable(GL_LIGHTING)

    glPushMatrix()
    glTranslatef(sol_x, sol_y, 0)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, textures["sol"])
    quad = gluNewQuadric()
    gluQuadricTexture(quad, True)
    gluSphere(quad, 1.5, 20, 20)
    glDisable(GL_TEXTURE_2D)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(lua_x, lua_y, 0)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, textures["lua"])
    quad = gluNewQuadric()
    gluQuadricTexture(quad, True)
    gluSphere(quad, 1.2, 20, 20)
    glDisable(GL_TEXTURE_2D)
    glPopMatrix()
    
def camera_terceira_pessoa():
    px, pz = player_pos
    ey = 2

    rad_azim = math.radians(azimuth)
    rad_elev = math.radians(elevation)

    cam_x = px + distance * math.sin(rad_azim) * math.cos(rad_elev)
    cam_y = ey + distance * math.sin(rad_elev)
    cam_z = pz + distance * math.cos(rad_azim) * math.cos(rad_elev)

    gluLookAt(cam_x, cam_y, cam_z, px, ey, pz, 0, 1, 0)

def init():
    glClearColor(0.5, 0.8, 1.0, 1.0)  
    glEnable(GL_DEPTH_TEST)
    glShadeModel(GL_SMOOTH)
    glEnable(GL_COLOR_MATERIAL)
    glEnable(GL_TEXTURE_2D)
    carregar_textura("grama", "C:/Users/ermin/Documents/comp grafica/trabalho 2/grama1.jpg")
    carregar_textura("floresta", "C:/Users/ermin/Documents/comp grafica/trabalho 2/floresta.png")
    carregar_textura("horizonte", "C:/Users/ermin/Documents/comp grafica/trabalho 2/horizon.jpg")
    carregar_textura("graveto", "C:/Users/ermin/Documents/comp grafica/trabalho 2/graveto.jpg")
    carregar_textura("pedra", "C:/Users/ermin/Documents/comp grafica/trabalho 2/pedra.jpg")
    carregar_textura("tronco", "C:/Users/ermin/Documents/comp grafica/trabalho 2/tronco.jpg")
    carregar_textura("folha", "C:/Users/ermin/Documents/comp grafica/trabalho 2/folha.jpg")
    carregar_textura("animal", "C:/Users/ermin/Documents/comp grafica/trabalho 2/pena.jpg")
    carregar_textura("sol", "C:/Users/ermin/Documents/comp grafica/trabalho 2/sol.jpg")
    carregar_textura("lua", "C:/Users/ermin/Documents/comp grafica/trabalho 2/lua.jpg")
    carregar_textura("calca", "C:/Users/ermin/Documents/comp grafica/trabalho 2/calca.jpg")
    carregar_textura("camisa", "C:/Users/ermin/Documents/comp grafica/trabalho 2/camisa.jpg")
    carregar_textura("menu", "C:/Users/ermin/Documents/comp grafica/trabalho 2/menu.png")
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glLightfv(GL_LIGHT0, GL_POSITION, [50, 50, 100, 1.0])
    glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 1.0, 1.0, 1.0])
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

def keyboard(key, x, y):
    global mostrar_menu, start_time, walking_angle, last_direction
    if mostrar_menu:
        if key == b'\r':  
            mostrar_menu = False
            start_time = time.time()
        return
    moved = False
    speed = 1

    rad = math.radians(azimuth)
    dx = round(math.sin(rad))
    dz = round(math.cos(rad))

    if key == b's':
        player_pos[0] += dx * speed
        player_pos[1] += dz * speed
        last_direction = 'forward'
        moved = True
    elif key == b'w':
        player_pos[0] -= dx * speed
        player_pos[1] -= dz * speed
        last_direction = 'back'
        moved = True
    elif key == b'd':
        player_pos[0] += dz * speed
        player_pos[1] -= dx * speed
        last_direction = 'left'
        moved = True
    elif key == b'a':
        player_pos[0] -= dz * speed
        player_pos[1] += dx * speed
        last_direction = 'right'
        moved = True
    elif key == b'e':
        tentar_coletar()
    elif key == b'r' and vitoria:
        reiniciar_jogo()

    player_pos[0] = max(-GRID_SIZE // 2, min(GRID_SIZE // 2, player_pos[0]))
    player_pos[1] = max(-GRID_SIZE // 2, min(GRID_SIZE // 2, player_pos[1]))

    if moved:
        walking_angle = (walking_angle + 30) % 360

    glutPostRedisplay()

def mouse(button, state, x, y):
    global mouse_down, last_mouse_x, last_mouse_y
    if button == GLUT_LEFT_BUTTON:
        if state == GLUT_DOWN:
            mouse_down = True
            last_mouse_x = x
            last_mouse_y = y
        elif state == GLUT_UP:
            mouse_down = False

def motion(x, y):
    global last_mouse_x, last_mouse_y, azimuth, elevation

    if mouse_down:
        dx = x - last_mouse_x
        dy = y - last_mouse_y

        azimuth += dx * 0.3
        elevation -= dy * 0.3

        elevation = max(5, min(85, elevation))

        last_mouse_x = x
        last_mouse_y = y

        glutPostRedisplay()

def gerar_itens():
    total_quadros = GRID_SIZE * GRID_SIZE
    tipos_qtd = {
        "graveto": int(0.2 * total_quadros),
        "pedra": int(0.1 * total_quadros),
        "arvore": int(0.1 * total_quadros),
        "animal": int(0.05 * total_quadros),
    }

    ocupados = set()

    for tipo, qtd in tipos_qtd.items():
        while qtd > 0:
            x = random.randint(-GRID_SIZE//2, GRID_SIZE//2)
            z = random.randint(-GRID_SIZE//2, GRID_SIZE//2)
            if (x, z) not in ocupados and (x, z) != (0, 0):
                item = {"tipo": tipo, "pos": (x, z)}
                if tipo == "graveto":
                    item["angle"] = random.choice([0, 45, 90, 135])
                ITEMS.append(item)
                ocupados.add((x, z))
                qtd -= 1

def sortear_objetivo():
    global objetivo, objetivo_desc
    opcoes = [
        {"nome": "Luz e calor", "graveto": 4, "pedra": 2},
        {"nome": "Comida", "fruta": 1, "animal": 1},
        {"nome": "Construção", "pedra": 8, "arvore": 4},
    ]
    objetivo = random.choice(opcoes)
    objetivo_desc = objetivo["nome"]

def draw_grid():
    glColor3f(0.3, 0.3, 0.3) 
    glBegin(GL_LINES)
    for i in range(-GRID_SIZE//2, GRID_SIZE//2 + 1):
        glVertex3f(i, 0, -GRID_SIZE//2)
        glVertex3f(i, 0, GRID_SIZE//2)
        glVertex3f(-GRID_SIZE//2, 0, i)
        glVertex3f(GRID_SIZE//2, 0, i)
    glEnd()

def draw_player():
    global walking_angle, last_direction

    glPushMatrix()
    glTranslatef(player_pos[0], 0, player_pos[1])

    if last_direction == 'left':
        glRotatef(90, 0, 1, 0)
    elif last_direction == 'right':
        glRotatef(-90, 0, 1, 0)
    elif last_direction == 'back':
        glRotatef(180, 0, 1, 0)

    # === PERNAS ===
    # Perna esquerda
    glPushMatrix()
    glTranslatef(-0.15, 0.78, 0)
    glRotatef(math.sin(math.radians(walking_angle)) * 30, 1, 0, 0)
    glTranslatef(0, -0.25, 0)
    glScalef(0.2, 0.5, 0.2)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, textures["calca"])
    draw_textured_cube()
    glDisable(GL_TEXTURE_2D)
    glPopMatrix()

    # Perna direita
    glPushMatrix()
    glTranslatef(0.15, 0.78, 0)
    glRotatef(-math.sin(math.radians(walking_angle)) * 30, 1, 0, 0)
    glTranslatef(0, -0.25, 0)
    glScalef(0.2, 0.5, 0.2)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, textures["calca"])
    draw_textured_cube()
    glDisable(GL_TEXTURE_2D)
    glPopMatrix()

    # === TRONCO ===
    glPushMatrix()
    glTranslatef(0, 1.2, 0)
    glScalef(0.6, 0.8, 0.3)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, textures["camisa"])
    draw_textured_cube()
    glDisable(GL_TEXTURE_2D)
    glPopMatrix()

    # === BRAÇOS ===
    glColor3f(0.9, 0.7, 0.5)

    # Braço esquerdo
    glPushMatrix()
    glTranslatef(-0.45, 1.6, 0)
    glRotatef(-math.sin(math.radians(walking_angle)) * 30, 1, 0, 0)
    glTranslatef(0, -0.35, 0)
    glScalef(0.15, 0.7, 0.15)
    glutSolidCube(1)
    glPopMatrix()

    # Braço direito
    glPushMatrix()
    glTranslatef(0.45, 1.6, 0)
    glRotatef(math.sin(math.radians(walking_angle)) * 30, 1, 0, 0)
    glTranslatef(0, -0.35, 0)
    glScalef(0.15, 0.7, 0.15)
    glutSolidCube(1)
    glPopMatrix()

    # === CABEÇA ===
    glColor3f(1.0, 0.8, 0.6)
    glPushMatrix()
    glTranslatef(0, 1.8, 0)
    glutSolidSphere(0.25, 10, 10)
    glPopMatrix()

    glPopMatrix()

def draw_hud():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 800, 0, 600)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    # Objetivo detalhado
    glColor3f(1, 0, 0)
    glRasterPos2f(10, 580)
    texto_obj = f"Objetivo: {objetivo_desc} - "
    partes = []
    for tipo, qtd in objetivo.items():
        if tipo != "nome":
            nome = NOME_VISUAL.get(tipo, tipo)
            partes.append(f"{qtd} {nome}")
    texto_obj += ", ".join(partes)
    for c in texto_obj:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))

    # Inventário
    y = 550
    for tipo, qtd in inventario.items():
        nome = NOME_VISUAL.get(tipo, tipo)
        glRasterPos2f(10, y)
        for c in f"{nome}: {qtd}":
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))
        y -= 20

    # Tempo atual ou final
    glColor3f(1, 0, 0)
    glRasterPos2f(10, 80)
    if not vitoria:
        tempo_jogo = round(time.time() - start_time, 2)
        texto = f"Tempo: {tempo_jogo:.2f}s"
    else:
        texto = f"Tempo final: {tempo_final:.2f}s"
    for c in texto:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))

    # Ranking
    glColor3f(1, 0, 0)
    glRasterPos2f(10, 60)
    for c in "Melhores tempos:":
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))
    y = 40
    for i, t in enumerate(ranking):
        glRasterPos2f(10, y)
        for c in f"{i+1}º: {t:.2f}s":
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))
        y -= 20

    # Coleta ou vitória
    if vitoria:
        glColor3f(1, 0, 0)
        glRasterPos2f(300, 300)
        for c in "🎉 Objetivo concluído! 🎉":
            glutBitmapCharacter(GLUT_BITMAP_TIMES_ROMAN_24, ord(c))
        glColor3f(1, 0, 0)
        glRasterPos2f(290, 270)
        for c in "Pressione 'r' para reiniciar":
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))
    else:
        for item in ITEMS:
            if item["pos"] == tuple(player_pos):
                glColor3f(1, 0, 0)
                glRasterPos2f(10, 100)
                for c in f"Pressione 'E' para coletar {item['tipo']}":
                    glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))
                break

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_textured_cube():
    glBegin(GL_QUADS)
    # Frente
    glTexCoord2f(0, 0); glVertex3f(-0.5, -0.5,  0.5)
    glTexCoord2f(1, 0); glVertex3f( 0.5, -0.5,  0.5)
    glTexCoord2f(1, 1); glVertex3f( 0.5,  0.5,  0.5)
    glTexCoord2f(0, 1); glVertex3f(-0.5,  0.5,  0.5)

    # Trás
    glTexCoord2f(0, 0); glVertex3f( 0.5, -0.5, -0.5)
    glTexCoord2f(1, 0); glVertex3f(-0.5, -0.5, -0.5)
    glTexCoord2f(1, 1); glVertex3f(-0.5,  0.5, -0.5)
    glTexCoord2f(0, 1); glVertex3f( 0.5,  0.5, -0.5)

    # Direita
    glTexCoord2f(0, 0); glVertex3f( 0.5, -0.5,  0.5)
    glTexCoord2f(1, 0); glVertex3f( 0.5, -0.5, -0.5)
    glTexCoord2f(1, 1); glVertex3f( 0.5,  0.5, -0.5)
    glTexCoord2f(0, 1); glVertex3f( 0.5,  0.5,  0.5)

    # Esquerda
    glTexCoord2f(0, 0); glVertex3f(-0.5, -0.5, -0.5)
    glTexCoord2f(1, 0); glVertex3f(-0.5, -0.5,  0.5)
    glTexCoord2f(1, 1); glVertex3f(-0.5,  0.5,  0.5)
    glTexCoord2f(0, 1); glVertex3f(-0.5,  0.5, -0.5)

    # Topo
    glTexCoord2f(0, 0); glVertex3f(-0.5,  0.5,  0.5)
    glTexCoord2f(1, 0); glVertex3f( 0.5,  0.5,  0.5)
    glTexCoord2f(1, 1); glVertex3f( 0.5,  0.5, -0.5)
    glTexCoord2f(0, 1); glVertex3f(-0.5,  0.5, -0.5)

    # Fundo
    glTexCoord2f(0, 0); glVertex3f(-0.5, -0.5, -0.5)
    glTexCoord2f(1, 0); glVertex3f( 0.5, -0.5, -0.5)
    glTexCoord2f(1, 1); glVertex3f( 0.5, -0.5,  0.5)
    glTexCoord2f(0, 1); glVertex3f(-0.5, -0.5,  0.5)
    glEnd()

def draw_items():
    for item in ITEMS:
        tipo = item["tipo"]
        x, z = item["pos"]
        glPushMatrix()
        glTranslatef(x, 0, z)

        if tipo == "graveto":
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, textures["graveto"])
            glPushMatrix()
            glTranslatef(0, 0.05, 0)
            angle = item.get("angle", 0)
            glRotatef(angle, 0, 1, 0)
            glScalef(1.0, 0.05, 0.1)
            draw_textured_cube()
            glPopMatrix()
            glDisable(GL_TEXTURE_2D)

        elif tipo == "pedra":
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, textures["pedra"])
            glTranslatef(0, 0.3, 0)
            quad = gluNewQuadric()
            gluQuadricTexture(quad, True)
            gluSphere(quad, 0.3, 12, 12)
            glDisable(GL_TEXTURE_2D)

        elif tipo == "arvore":
            # Tronco
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, textures["tronco"])
            glPushMatrix()
            glTranslatef(0, 0.4, 0)
            glScalef(0.2, 0.8, 0.2)
            draw_textured_cube()
            glPopMatrix()
            glDisable(GL_TEXTURE_2D)

            # Folhas
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, textures["folha"])
            glTranslatef(0, 1.0, 0)
            quad = gluNewQuadric()
            gluQuadricTexture(quad, True)
            gluSphere(quad, 0.5, 12, 12)
            glDisable(GL_TEXTURE_2D)

        elif tipo == "animal":
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, textures["animal"])

            # Corpo
            glPushMatrix()
            glTranslatef(0, 0.3, 0)
            glScalef(0.5, 0.4, 0.3)
            draw_textured_cube()
            glPopMatrix()

            # Cabeça
            glPushMatrix()
            glTranslatef(0.3, 0.5, 0)
            glScalef(0.2, 0.2, 0.2)
            draw_textured_cube()
            glPopMatrix()

            glDisable(GL_TEXTURE_2D)

        glPopMatrix()

def tentar_coletar():
    global vitoria
    for item in ITEMS:
        if item["pos"] == tuple(player_pos):
            tipo = item["tipo"]

            if tipo == "arvore":
                inventario["arvore"] += 1     
                inventario["fruta"] += 1      
            else:
                inventario[tipo] += 1

            ITEMS.remove(item)
            checar_objetivo()
            break

def mover_animais():
    direcoes = [(-1,0), (1,0), (0,-1), (0,1)]
    pos_ocupadas = {item["pos"] for item in ITEMS if item["tipo"] == "animal"}

    for item in ITEMS:
        if item["tipo"] != "animal":
            continue

        x, z = item["pos"]
        random.shuffle(direcoes)
        for dx, dz in direcoes:
            novo_x = x + dx
            novo_z = z + dz
            nova_pos = (novo_x, novo_z)

            if (
                -GRID_SIZE // 2 <= novo_x <= GRID_SIZE // 2 and
                -GRID_SIZE // 2 <= novo_z <= GRID_SIZE // 2 and
                nova_pos not in pos_ocupadas
            ):
                pos_ocupadas.remove((x, z))
                pos_ocupadas.add(nova_pos)
                item["pos"] = nova_pos
                break

def checar_objetivo():
    global vitoria, tempo_final
    for tipo, qtd in objetivo.items():
        if tipo == "nome":
            continue
        if inventario.get(tipo, 0) < qtd:
            return
    vitoria = True
    tempo_final = round(time.time() - start_time, 2)
    atualizar_ranking(tempo_final)

def reiniciar_jogo():
    global ITEMS, inventario, player_pos, vitoria, start_time
    ITEMS.clear()
    inventario = {k: 0 for k in inventario}
    player_pos[:] = [0, 0]
    vitoria = False
    start_time = time.time() 
    gerar_itens()
    sortear_objetivo()

def display():
    if mostrar_menu:
        draw_menu()
        return
    global tempo_do_dia

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    camera_terceira_pessoa()

    tempo_do_dia = (tempo_do_dia + velocidade_dia) % 360
    ang_rad = math.radians(tempo_do_dia)
    sol_x = 25 * math.cos(ang_rad)
    sol_y = 25 * math.sin(ang_rad)
    lua_x = -sol_x
    lua_y = -sol_y

    intensidade = max(0, math.sin(ang_rad))

    if intensidade > 0.05:
        luz_dia = [1.0 * intensidade, 1.0 * intensidade, 0.8 * intensidade, 1.0]
        glLightfv(GL_LIGHT0, GL_POSITION, [sol_x, sol_y, 0.0, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, luz_dia)
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.2, 0.2, 0.2, 1.0])
    else:
        glLightfv(GL_LIGHT0, GL_POSITION, [lua_x, lua_y, 0.0, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.2, 0.2, 0.4, 1.0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.1, 0.1, 0.2, 1.0])

    draw_chao_com_textura()
    draw_faixa_floresta()
    draw_ciclo_dia_noite()
    draw_items()
    draw_player()
    draw_hud()

    glutSwapBuffers()

    if not vitoria and time.time() % 1 < 0.05:
        mover_animais()

def reshape(w, h):
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60.0, w / h if h else 1, 1.0, 100.0)
    glMatrixMode(GL_MODELVIEW)

def main():
    global start_time
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(800, 600)
    glutCreateWindow(b"Generic Man And The Gathering Quest")
    init()
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutIdleFunc(display)
    glutMouseFunc(mouse)
    glutMotionFunc(motion)
    glutKeyboardFunc(keyboard)
    gerar_itens()
    sortear_objetivo()
    carregar_ranking()
    start_time = time.time()
    glutMainLoop()

if __name__ == "__main__":
    main()
