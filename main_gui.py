import pygame
import math
import sys
import random
import time
from motor_juego import MotorTrivia
from jugador import GestorJugador
from generador_ia import generar_preguntas_por_tema

# --- INICIALIZACIÓN ---
pygame.init()
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.mixer.init() 
ANCHO, ALTO = 1080, 720
pantalla = pygame.display.set_mode((ANCHO, ALTO), pygame.RESIZABLE)
pygame.display.set_caption("Ruleta del Saber - Arcade Edition")

# --- ASSETS DE AUDIO ---
try:
    snd_acierto = pygame.mixer.Sound("assets/correct.wav")
    snd_error = pygame.mixer.Sound("assets/error.wav")
    pygame.mixer.music.load("assets/musica_fondo.mp3")
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)
except Exception:
    snd_acierto = snd_error = None

# --- ASSETS DE ICONOS ---
img_vida_orig = img_puntos_orig = None
try:
    img_vida_orig = pygame.image.load("assets/corazon.png").convert_alpha()
    img_puntos_orig = pygame.image.load("assets/moneda.png").convert_alpha()
except: pass

def actualizar_iconos():
    global img_vida, img_puntos
    escala = min(ANCHO, ALTO) / 600.0
    tam_icono = max(10, int(25 * escala))
    img_vida = pygame.transform.scale(img_vida_orig, (tam_icono, tam_icono)) if img_vida_orig else None
    img_puntos = pygame.transform.scale(img_puntos_orig, (tam_icono, tam_icono)) if img_puntos_orig else None

actualizar_iconos()

# --- COLORES Y FUENTES ---
BLANCO, NEGRO, ROJO = (255, 255, 255), (0, 0, 0), (220, 20, 60)
AMARILLO = (255, 215, 0)
AZUL_FONDO = (30, 30, 50)
GRIS_OSCURO = (50, 50, 50)

# Bases para la ruleta dinámica
COLORES_BASE = [(255,99,71), (135,206,235), (46,139,87), (255,215,0), (138,43,226), (255,165,0), (255,105,180)]
CATEGORIAS_BASE = ["Historia", "Ciencia", "Tecnología", "Arte", "Geografía", "Entretenimiento", "Comodín"]

# Variables activas
categorias_actuales = CATEGORIAS_BASE.copy()
colores_actuales = COLORES_BASE.copy()

def actualizar_fuentes():
    global fuente_p, fuente_stats, fuente_go, fuente_expl, fuente_input
    escala = min(ANCHO, ALTO) / 600.0
    fuente_p = pygame.font.SysFont("Consolas", max(12, int(24 * escala)), bold=True)
    fuente_stats = pygame.font.SysFont("Consolas", max(10, int(18 * escala)), bold=True)
    fuente_go = pygame.font.SysFont("Impact", max(20, int(80 * escala)))
    fuente_expl = pygame.font.SysFont("Consolas", max(10, int(18 * escala)), italic=True)
    fuente_input = pygame.font.SysFont("Consolas", max(12, int(22 * escala)))

actualizar_fuentes()

# --- OBJETOS Y ESTADO ---
archivo_actual = "preguntas.json" # Variable para recordar el archivo en uso
motor = MotorTrivia(archivo_actual)
jugador = GestorJugador()
estado = "INICIO"
modo_juego = "SOLO"          
tipo_ruleta = "Normal" # "Normal" o "Master"
tema_personalizado = ""

lista_jugadores = []         
indice_jugador_actual = 0    
cant_jugadores = 2           
angulo_ruleta = velocidad_giro = 0
girando = False
pregunta_actual = None
feedback_msg = ""
explicacion_actual = ""
color_fondo = AZUL_FONDO
estado_anterior = None

# Variables para el efecto visual
categoria_seleccionada = ""
tiempo_inicio_transicion = 0

# --- CRONÓMETRO Y CLIC ---
tiempo_limite = 15 
tiempo_inicio_pregunta = tiempo_pausa_total = inicio_pausa_actual = ultimo_clic_tiempo = 0

# --- BOTONES Y RECTÁNGULOS ---
rects_opciones = []
rect_btn_solo = rect_btn_multi = pygame.Rect(0,0,0,0)
rect_btn_reanudar = rect_btn_salir_pausa = rect_btn_menu_pausa = pygame.Rect(0,0,0,0)
rect_go_reiniciar = rect_go_menu = rect_go_salir = pygame.Rect(0,0,0,0)
rect_modo_normal = rect_modo_master = pygame.Rect(0,0,0,0)

# --- FUNCIONES RENDER ---
def dibujar_ruleta(x, y, radio, angulo_offset):
    escala = min(ANCHO, ALTO) / 600.0
    fuente_cat = pygame.font.SysFont("Consolas", max(7, int(12 * escala)), bold=True)
    
    num_secciones = len(categorias_actuales)
    angulo_seccion = 360 / num_secciones
    
    for i in range(num_secciones):
        ang_grados_ini = (i * angulo_seccion) + angulo_offset
        ang_ini, ang_fin = math.radians(ang_grados_ini), math.radians(ang_grados_ini + angulo_seccion)
        puntos = [(x, y)]
        for j in range(16):
            ang = ang_ini + (ang_fin - ang_ini) * (j / 15)
            puntos.append((x + radio * math.cos(ang), y - radio * math.sin(ang)))
        pygame.draw.polygon(pantalla, colores_actuales[i], puntos)
        pygame.draw.polygon(pantalla, NEGRO, puntos, 2)
        
        ang_txt = math.radians(ang_grados_ini + (angulo_seccion / 2))
        tx, ty = x + (radio * 0.7) * math.cos(ang_txt), y - (radio * 0.7) * math.sin(ang_txt)
        txt_surf = fuente_cat.render(categorias_actuales[i], True, NEGRO)
        txt_rot = pygame.transform.rotate(txt_surf, ang_grados_ini + (angulo_seccion / 2))
        pantalla.blit(txt_rot, txt_rot.get_rect(center=(tx, ty)))

def dibujar_puntero(x, y, radio_ruleta):
    punta = (x, y - radio_ruleta - 10)
    base_izq = (x - 20, y - radio_ruleta - 50)
    base_der = (x + 20, y - radio_ruleta - 50)
    pygame.draw.polygon(pantalla, AMARILLO, [punta, base_izq, base_der])
    pygame.draw.polygon(pantalla, NEGRO, [punta, base_izq, base_der], 3)

def dibujar_stats():
    if modo_juego == "AMIGOS":
        num_jug = len(lista_jugadores)
        an_t, al_t = int(ANCHO * 0.4), (((num_jug + 1) // 2) * 30) + 10
        px, py = (ANCHO - an_t) // 2, 10
        surf = pygame.Surface((an_t, al_t), pygame.SRCALPHA); surf.fill((0, 0, 0, 150))
        pantalla.blit(surf, (px, py))
        pygame.draw.rect(pantalla, (100, 100, 100), (px, py, an_t, al_t), 1)
        for i, jug in enumerate(lista_jugadores):
            col_idx = i % 2
            row_idx = i // 2
            x_pos = px + 10 + col_idx * (an_t // 2)
            y_pos = py + 5 + row_idx * 30
            col = (255, 215, 0) if i == indice_jugador_actual else BLANCO
            if not jug.esta_vivo(): col = (80, 80, 80)
            txt = fuente_stats.render(f"Jugador {i+1}: {jug.puntos} pts", True, col)
            pantalla.blit(txt, (x_pos, y_pos))
    if modo_juego != "AMIGOS" and img_puntos:
        pantalla.blit(img_puntos, (int(ANCHO * 0.025), int(ALTO * 0.03)))
        pantalla.blit(fuente_stats.render(f"{jugador.puntos}", True, BLANCO), (int(ANCHO * 0.0625), int(ALTO * 0.033)))
    xi = int(ANCHO * 0.1)
    if img_vida:
        for i in range(jugador.vidas): pantalla.blit(img_vida, (xi + (i * int(ANCHO * 0.0375)), int(ALTO * 0.03)))
    pantalla.blit(fuente_stats.render(f"RANGO: {jugador.ranking}", True, BLANCO), (int(ANCHO - ANCHO * 0.25), int(ALTO * 0.033)))

def dividir_texto(texto, fuente, ancho_max):
    palabras = texto.split(' ')
    lineas, linea_act = [], ""
    for p in palabras:
        if fuente.size(linea_act + p + " ")[0] < ancho_max: linea_act += p + " "
        else: lineas.append(linea_act); linea_act = p + " "
    lineas.append(linea_act)
    return lineas

def iniciar_juego():
    global estado, jugador, lista_jugadores, indice_jugador_actual, categorias_actuales, colores_actuales, motor
    
    # IMPORTANTE: Re-instanciar el motor con el último archivo usado (sea el de la IA o el base)
    motor = MotorTrivia(archivo_actual) 
    
    if modo_juego == "SOLO":
        jugador = GestorJugador()
        # Si el motor tiene categorías personalizadas de la IA, las usamos
        nuevas_cats = list(motor.preguntas.keys())
        categorias_actuales = nuevas_cats[:6] + ["Comodín"]
        colores_actuales = COLORES_BASE.copy()
    else:
        lista_jugadores = [GestorJugador() for _ in range(cant_jugadores)]
        indice_jugador_actual = 0; jugador = lista_jugadores[0]
        categorias_actuales = CATEGORIAS_BASE[:6] + ["Pierde Turno"]
        colores_actuales = COLORES_BASE[:6] + [(169,169,169)]
    
    if tipo_ruleta == "Master":
        estado = "CONFIG_TEMA"
    else:
        estado = "RULETA"

# --- BUCLE PRINCIPAL ---
reloj = pygame.time.Clock()

while True:
    pos_mouse = pygame.mouse.get_pos()
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT: pygame.quit(); sys.exit()
        elif evento.type == pygame.VIDEORESIZE:
            ANCHO, ALTO = evento.w, evento.h
            pantalla = pygame.display.set_mode((ANCHO, ALTO), pygame.RESIZABLE)
            actualizar_fuentes(); actualizar_iconos()
        
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            ahora = pygame.time.get_ticks()
            es_doble = (ahora - ultimo_clic_tiempo) < 300
            ultimo_clic_tiempo = ahora

            if estado == "INICIO":
                if rect_modo_normal.collidepoint(pos_mouse): tipo_ruleta = "Normal"
                elif rect_modo_master.collidepoint(pos_mouse): tipo_ruleta = "Master"
                
                if rect_btn_solo.collidepoint(pos_mouse): modo_juego = "SOLO"
                elif rect_btn_multi.collidepoint(pos_mouse): modo_juego = "AMIGOS"
                
                if es_doble: iniciar_juego()

            elif estado == "CONFIG_TEMA":
                # Si hace doble clic fuera o presiona un botón imaginario de 'OK'
                if es_doble and tema_personalizado.strip() != "":
                    estado = "RULETA"

            elif estado == "PREGUNTA":
                for i, r in enumerate(rects_opciones):
                    if r.collidepoint(pos_mouse):
                        t_t = (pygame.time.get_ticks() - tiempo_inicio_pregunta - tiempo_pausa_total) // 1000
                        explicacion_actual = pregunta_actual.get('explicacion', "")
                        if pregunta_actual['opciones'][i] == pregunta_actual['correcta']:
                            jugador.registrar_acierto(t_t); feedback_msg, color_fondo = f"¡SÍ! ({t_t}s)", (39, 174, 96)
                            if snd_acierto: snd_acierto.play()
                        else:
                            jugador.registrar_fallo(); feedback_msg, color_fondo = f"ERROR. ERA: {pregunta_actual['correcta']}", (192, 57, 43)
                            if snd_error: snd_error.play()
                        estado = "RESULTADO"
            elif estado == "PAUSA":
                if rect_btn_reanudar.collidepoint(pos_mouse):
                    tiempo_pausa_total += (pygame.time.get_ticks() - inicio_pausa_actual)
                    pygame.mixer.music.set_volume(0.5)
                    estado = estado_anterior
                elif rect_btn_salir_pausa.collidepoint(pos_mouse): pygame.quit(); sys.exit()
                elif rect_btn_menu_pausa.collidepoint(pos_mouse): estado, color_fondo = "INICIO", AZUL_FONDO
            elif estado == "GAME_OVER":
                if rect_go_reiniciar.collidepoint(pos_mouse):
                    iniciar_juego()
                    color_fondo = AZUL_FONDO
                elif rect_go_menu.collidepoint(pos_mouse): estado, color_fondo = "INICIO", AZUL_FONDO
                elif rect_go_salir.collidepoint(pos_mouse): pygame.quit(); sys.exit()
            elif es_doble:
                if estado == "RULETA" and not girando:
                    girando = True; velocidad_giro = random.uniform(15, 25); color_fondo = AZUL_FONDO
                elif estado == "RESULTADO":
                    if modo_juego == "SOLO": estado = "RULETA" if jugador.esta_vivo() else "GAME_OVER"
                    else:
                        indice_jugador_actual = (indice_jugador_actual + 1) % len(lista_jugadores)
                        jugador = lista_jugadores[indice_jugador_actual]
                        intentos = 0
                        while not jugador.esta_vivo() and intentos < len(lista_jugadores):
                            indice_jugador_actual = (indice_jugador_actual + 1) % len(lista_jugadores)
                            jugador = lista_jugadores[indice_jugador_actual]; intentos += 1
                        estado = "GAME_OVER" if intentos >= len(lista_jugadores) else "RULETA"
                    color_fondo = AZUL_FONDO

        if evento.type == pygame.KEYDOWN:
            if estado == "INICIO":
                if evento.key == pygame.K_1: modo_juego = "SOLO"
                elif evento.key == pygame.K_2: modo_juego = "AMIGOS"
                if modo_juego == "AMIGOS":
                    if evento.key == pygame.K_UP: cant_jugadores = min(4, cant_jugadores + 1)
                    elif evento.key == pygame.K_DOWN: cant_jugadores = max(2, cant_jugadores - 1)
                if evento.key == pygame.K_RETURN: iniciar_juego()
            
            elif estado == "CONFIG_TEMA":
                if evento.key == pygame.K_RETURN and tema_personalizado.strip() != "":
                    # --- PANTALLA DE CARGA ---
                    pantalla.fill((20, 20, 40))
                    txt_loading = fuente_p.render(f"Generando: {tema_personalizado}...", True, AMARILLO)
                    pantalla.blit(txt_loading, (ANCHO//2 - txt_loading.get_width()//2, ALTO//2))
                    pygame.display.flip()
                    
                    # --- LLAMADA A GEMINI ---
                    exito, nuevo_archivo = generar_preguntas_por_tema(tema_personalizado, "AIzaSyCj0HHW7mUxwOvpxJCPy4j4Qwz0MDxpQEE")
                    
                    if exito:
                        archivo_actual = nuevo_archivo # GUARDAMOS LA RUTA
                        motor = MotorTrivia(archivo_actual) 
                        
                        # Ahora extraemos las categorías del nuevo motor
                        nuevas_cats = list(motor.preguntas.keys())
                        categorias_actuales = nuevas_cats[:6]
                        
                        while len(categorias_actuales) < 6:
                            categorias_actuales.append("General")
                        
                        if modo_juego == "SOLO":
                            categorias_actuales.append("Comodín")
                        else:
                            categorias_actuales.append("Pierde Turno")
                            
                        estado = "RULETA"
                    else:
                        # Si la API falla, podrías volver al inicio o mostrar un error
                        estado = "INICIO"

                elif evento.key == pygame.K_BACKSPACE:
                    tema_personalizado = tema_personalizado[:-1]
                else:
                    if evento.unicode.isprintable() and len(tema_personalizado) < 25:
                        tema_personalizado += evento.unicode

            elif estado == "PREGUNTA":
                teclas_opc = [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]
                if evento.key in teclas_opc:
                    idx = teclas_opc.index(evento.key)
                    t_t = (pygame.time.get_ticks() - tiempo_inicio_pregunta - tiempo_pausa_total) // 1000
                    explicacion_actual = pregunta_actual.get('explicacion', "")
                    if pregunta_actual['opciones'][idx] == pregunta_actual['correcta']:
                        jugador.registrar_acierto(t_t); feedback_msg, color_fondo = f"¡SÍ! ({t_t}s)", (39, 174, 96)
                        if snd_acierto: snd_acierto.play()
                    else:
                        jugador.registrar_fallo(); feedback_msg, color_fondo = f"ERROR. ERA: {pregunta_actual['correcta']}", (192, 57, 43)
                        if snd_error: snd_error.play()
                    estado = "RESULTADO"
            elif estado == "RULETA" and evento.key == pygame.K_SPACE and not girando:
                girando = True; velocidad_giro = random.uniform(15, 25); color_fondo = AZUL_FONDO
            elif estado == "RESULTADO" and evento.key == pygame.K_SPACE:
                if modo_juego == "SOLO": estado = "RULETA" if jugador.esta_vivo() else "GAME_OVER"
                else:
                    indice_jugador_actual = (indice_jugador_actual + 1) % len(lista_jugadores)
                    jugador = lista_jugadores[indice_jugador_actual]
                    intentos = 0
                    while not jugador.esta_vivo() and intentos < len(lista_jugadores):
                        indice_jugador_actual = (indice_jugador_actual + 1) % len(lista_jugadores)
                        jugador = lista_jugadores[indice_jugador_actual]; intentos += 1
                    estado = "GAME_OVER" if intentos >= len(lista_jugadores) else "RULETA"
                color_fondo = AZUL_FONDO
            elif estado == "PAUSA":
                if evento.key == pygame.K_r: tiempo_pausa_total += (pygame.time.get_ticks() - inicio_pausa_actual); pygame.mixer.music.set_volume(0.5); estado = estado_anterior
                elif evento.key == pygame.K_e: pygame.quit(); sys.exit()
                elif evento.key == pygame.K_m: estado, color_fondo = "INICIO", AZUL_FONDO
            elif estado == "GAME_OVER":
                if evento.key == pygame.K_r:
                    iniciar_juego()
                    estado, color_fondo = "RULETA", AZUL_FONDO
                elif evento.key == pygame.K_w: estado, color_fondo = "INICIO", AZUL_FONDO
                elif evento.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()
            
            if evento.key == pygame.K_ESCAPE and estado in ["RULETA", "PREGUNTA", "RESULTADO"]:
                estado_anterior, estado = estado, "PAUSA"; inicio_pausa_actual = pygame.time.get_ticks()

    # --- RENDERIZADO ---
    if estado == "INICIO":
        pantalla.fill((20, 20, 40))
        
        # --- Selector de Modo Superior Derecha ---
        txt_modo_label = fuente_stats.render("MODO DE JUEGO:", True, BLANCO)
        pantalla.blit(txt_modo_label, (ANCHO - 350, 25))
        
        col_n = AMARILLO if tipo_ruleta == "Normal" else GRIS_OSCURO
        txt_normal = fuente_stats.render("Normal", True, col_n)
        rect_modo_normal = txt_normal.get_rect(topleft=(ANCHO - 180, 25))
        pygame.draw.rect(pantalla, col_n, rect_modo_normal.inflate(10,5), 2, border_radius=5)
        pantalla.blit(txt_normal, rect_modo_normal)
        
        col_m_m = AMARILLO if tipo_ruleta == "Master" else GRIS_OSCURO
        txt_master = fuente_stats.render("Master", True, col_m_m)
        rect_modo_master = txt_master.get_rect(topleft=(ANCHO - 90, 25))
        pygame.draw.rect(pantalla, col_m_m, rect_modo_master.inflate(10,5), 2, border_radius=5)
        pantalla.blit(txt_master, rect_modo_master)

        # --- Menú Principal ---
        tit = fuente_go.render("RULETA DEL SABER", True, AMARILLO)
        pantalla.blit(tit, (ANCHO//2 - tit.get_width()//2, int(ALTO * 0.15)))
        
        col_s = BLANCO if modo_juego == "SOLO" else (100, 100, 100)
        opc1 = fuente_p.render("1. JUGAR SOLO", True, col_s)
        rect_btn_solo = opc1.get_rect(center=(ANCHO//2, int(ALTO * 0.4)))
        pantalla.blit(opc1, rect_btn_solo)
        
        col_m = BLANCO if modo_juego == "AMIGOS" else (100, 100, 100)
        opc2 = fuente_p.render("2. MULTIJUGADOR", True, col_m)
        rect_btn_multi = opc2.get_rect(center=(ANCHO//2, int(ALTO * 0.5)))
        pantalla.blit(opc2, rect_btn_multi)
        
        if modo_juego == "AMIGOS":
            txt_c = fuente_stats.render(f"Jugadores: {cant_jugadores}", True, (0, 255, 255))
            pantalla.blit(txt_c, (ANCHO//2 - txt_c.get_width()//2, int(ALTO * 0.65)))
            
        inst = fuente_stats.render("ENTER o Doble Clic para comenzar", True, (200, 200, 200))
        pantalla.blit(inst, (ANCHO//2 - inst.get_width()//2, int(ALTO * 0.8)))

    elif estado == "CONFIG_TEMA":
        pantalla.fill(AZUL_FONDO)
        overlay = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA); overlay.fill((0, 0, 0, 150))
        pantalla.blit(overlay, (0, 0))
        
        # Cuadro de diálogo
        an_d, al_d = 500, 250
        rect_d = pygame.Rect(ANCHO//2 - an_d//2, ALTO//2 - al_d//2, an_d, al_d)
        pygame.draw.rect(pantalla, (40, 44, 52), rect_d, border_radius=15)
        pygame.draw.rect(pantalla, AMARILLO, rect_d, 3, border_radius=15)
        
        txt_t = fuente_p.render("ELEGIR TEMA (MODO MASTER)", True, AMARILLO)
        pantalla.blit(txt_t, (ANCHO//2 - txt_t.get_width()//2, rect_d.y + 30))
        
        # Input Box
        rect_in = pygame.Rect(rect_d.x + 50, rect_d.y + 100, 400, 50)
        pygame.draw.rect(pantalla, BLANCO, rect_in, border_radius=5)
        
        txt_val = fuente_input.render(tema_personalizado + ("|" if (time.time() % 1 > 0.5) else ""), True, NEGRO)
        pantalla.blit(txt_val, (rect_in.x + 10, rect_in.y + 10))
        
        inst_t = fuente_stats.render("Escribe el tema y presiona ENTER", True, (180, 180, 180))
        pantalla.blit(inst_t, (ANCHO//2 - inst_t.get_width()//2, rect_d.y + 180))

    elif estado == "RULETA":
        pantalla.fill(color_fondo)
        radio_r = min(ANCHO, ALTO)//3
        angulo_ruleta += velocidad_giro; velocidad_giro *= 0.985
        if girando and velocidad_giro < 0.1:
            velocidad_giro = 0; girando = False
            num_secc = len(categorias_actuales)
            ang_secc = 360 / num_secc
            ind = int(((90 - (angulo_ruleta % 360)) % 360) // ang_secc)
            cat = categorias_actuales[ind]
            
            if cat == "Pierde Turno": 
                jugador.registrar_fallo()
                if snd_error: snd_error.play()
                feedback_msg, explicacion_actual, estado = "PIERDES TURNO (-2 pts)", "La ruleta ha caído en el sector de castigo.", "RESULTADO"
            else:
                categoria_seleccionada = random.choice(CATEGORIAS_BASE[:6]) if cat == "Comodín" else cat
                estado = "TRANSICION_CATEGORIA"
                tiempo_inicio_transicion = pygame.time.get_ticks()
                
        dibujar_ruleta(ANCHO//2, ALTO//2, radio_r, angulo_ruleta)
        dibujar_puntero(ANCHO//2, ALTO//2, radio_r)
        
        if tipo_ruleta == "Master":
            txt_t_m = fuente_stats.render(f"TEMA: {tema_personalizado.upper()}", True, AMARILLO)
            pantalla.blit(txt_t_m, (ANCHO//2 - txt_t_m.get_width()//2, ALTO - 50))
            
        dibujar_stats()

    elif estado == "TRANSICION_CATEGORIA":
        pantalla.fill(color_fondo)
        tiempo_actual = pygame.time.get_ticks()
        progreso = (tiempo_actual - tiempo_inicio_transicion) / 2000.0
        if progreso >= 1.0:
            pregunta_actual = motor.obtener_pregunta(categoria_seleccionada)
            estado, tiempo_inicio_pregunta, tiempo_pausa_total = "PREGUNTA", pygame.time.get_ticks(), 0
        else:
            escala_ef = 1.0 + math.sin(progreso * math.pi) * 1.5
            f_ef = pygame.font.SysFont("Impact", int(45 * escala_ef))
            col_t = AMARILLO if int(progreso * 12) % 2 == 0 else BLANCO
            t_trans = f_ef.render(f"¡{categoria_seleccionada.upper()}!", True, col_t)
            r_t = t_trans.get_rect(center=(ANCHO//2, ALTO//2))
            t_som = f_ef.render(f"¡{categoria_seleccionada.upper()}!", True, NEGRO)
            pantalla.blit(t_som, (r_t.x + 4, r_t.y + 4))
            pantalla.blit(t_trans, r_t)
            dibujar_stats()

    elif estado == "PREGUNTA":
        if pregunta_actual is None:
            estado = "RULETA"
            continue
        t_r = max(0, tiempo_limite - (pygame.time.get_ticks() - tiempo_inicio_pregunta - tiempo_pausa_total) // 1000)
        if t_r <= 0: 
            jugador.registrar_fallo()
            explicacion_actual = pregunta_actual.get('explicacion', "Se acabó el tiempo.")
            feedback_msg, estado, color_fondo = "¡TIEMPO AGOTADO!", "RESULTADO", (192, 57, 43)
        pantalla.fill(color_fondo)
        an_c, al_c = int(ANCHO * 0.75), int(ALTO * 0.8)
        pos_x, pos_y = (ANCHO // 2) - (an_c // 2), (ALTO // 2) - (al_c // 2)
        rect_f = pygame.Rect(pos_x, pos_y, an_c, al_c)
        pygame.draw.rect(pantalla, BLANCO, rect_f, border_radius=20)
        
        f_size = max(10, int(24 * (min(ANCHO, ALTO) / 600.0)))
        f_pregunta = pygame.font.SysFont("Consolas", f_size, bold=True)
        lineas = dividir_texto(pregunta_actual['pregunta'], f_pregunta, int(an_c * 0.9))
        
        if len(lineas) * (f_size + 5) > al_c * 0.4:
            f_size = int(f_size * 0.75)
            f_pregunta = pygame.font.SysFont("Consolas", f_size, bold=True)
            lineas = dividir_texto(pregunta_actual['pregunta'], f_pregunta, int(an_c * 0.9))

        txt_t = fuente_stats.render(f"TIEMPO: {t_r}s", True, ROJO if t_r < 5 else (30,30,30))
        pantalla.blit(txt_t, (pos_x + an_c - txt_t.get_width() - 20, pos_y + 20))
        
        y_txt = pos_y + 60
        for lin in lineas:
            pantalla.blit(f_pregunta.render(lin, True, NEGRO), (pos_x + 30, y_txt))
            y_txt += f_size + 5
        
        y_opc, rects_opciones = y_txt + 20, []
        for i, o in enumerate(pregunta_actual['opciones']):
            txt = fuente_stats.render(f"{i+1}. {o}", True, (44, 62, 80))
            r = txt.get_rect(topleft=(pos_x + 40, y_opc + (i * int(ALTO * 0.07))))
            if r.collidepoint(pos_mouse): pygame.draw.rect(pantalla, (230, 230, 230), r.inflate(20, 10), border_radius=5)
            pantalla.blit(txt, r); rects_opciones.append(r)
        dibujar_stats()

    elif estado == "RESULTADO":
        pantalla.fill(color_fondo)
        f_t = fuente_p.render(feedback_msg, True, BLANCO)
        pantalla.blit(f_t, (ANCHO//2 - f_t.get_width()//2, int(ALTO * 0.25)))
        
        an_e = int(ANCHO * 0.6)
        lineas_e = dividir_texto(explicacion_actual, fuente_expl, an_e)
        y_e = int(ALTO * 0.35)
        
        rect_e = pygame.Rect(ANCHO//2 - (an_e+40)//2, y_e - 10, an_e + 40, (len(lineas_e) * 25) + 20)
        pygame.draw.rect(pantalla, (0, 0, 0, 80), rect_e, border_radius=10)
        
        for lin in lineas_e:
            txt_e = fuente_expl.render(lin, True, (240, 240, 240))
            pantalla.blit(txt_e, (ANCHO//2 - txt_e.get_width()//2, y_e))
            y_e += 25

        c_t = fuente_stats.render("ESPACIO o Doble Clic para continuar", True, BLANCO)
        pantalla.blit(c_t, (ANCHO//2 - c_t.get_width()//2, int(ALTO * 0.85)))
        dibujar_stats()

    elif estado == "GAME_OVER":
        pantalla.fill((10, 10, 20))
        go_t = fuente_go.render("GAME OVER", True, ROJO)
        pantalla.blit(go_t, (ANCHO//2 - go_t.get_width()//2, int(ALTO * 0.2)))
        y_botones = int(ALTO * 0.45)
        for i, (txt, rect_attr, key_hint) in enumerate([("R: REINTENTAR", "rect_go_reiniciar", "R"), ("W: MENÚ PRINCIPAL", "rect_go_menu", "W"), ("ESC: SALIR DEL JUEGO", "rect_go_salir", "ESC")]):
            col = AMARILLO if getattr(sys.modules[__name__], rect_attr, pygame.Rect(0,0,0,0)).collidepoint(pos_mouse) else BLANCO
            surf = fuente_p.render(txt, True, col)
            rect = surf.get_rect(center=(ANCHO//2, y_botones + (i * 70)))
            setattr(sys.modules[__name__], rect_attr, rect)
            pantalla.blit(surf, rect)
        dibujar_stats()

    if estado == "PAUSA":
        pygame.mixer.music.set_volume(0.125)
        overlay = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA); overlay.fill((0, 0, 0, 180))
        pantalla.blit(overlay, (0, 0))
        txt_p = fuente_go.render("PAUSADO", True, BLANCO)
        pantalla.blit(txt_p, (ANCHO//2 - txt_p.get_width()//2, ALTO//2 - 200))
        col_r = AMARILLO if rect_btn_reanudar.collidepoint(pos_mouse) else BLANCO
        txt_r = fuente_p.render("R: Reanudar", True, col_r)
        rect_btn_reanudar = txt_r.get_rect(center=(ANCHO//2, ALTO//2 + 20))
        pantalla.blit(txt_r, rect_btn_reanudar)
        col_e = (255, 100, 100) if rect_btn_salir_pausa.collidepoint(pos_mouse) else (200, 200, 200)
        txt_e = fuente_p.render("E: Salir", True, col_e)
        rect_btn_salir_pausa = txt_e.get_rect(center=(ANCHO//2, ALTO//2 + 80))
        pantalla.blit(txt_e, rect_btn_salir_pausa)
        col_m = AMARILLO if rect_btn_menu_pausa.collidepoint(pos_mouse) else BLANCO
        txt_m = fuente_p.render("M: Menú Principal", True, col_m)
        rect_btn_menu_pausa = txt_m.get_rect(center=(ANCHO//2, ALTO//2 + 140))
        pantalla.blit(txt_m, rect_btn_menu_pausa)

    pygame.display.flip(); reloj.tick(60)