import asyncio
import math
import os
import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy.editor import VideoClip, AudioFileClip, concatenate_audioclips

WIDTH, HEIGHT = 1080, 1920
FPS = 30

ESCENAS = [
    {
        "texto_voz": "Un oso de cuatrocientos kilos corre a cincuenta kilómetros por hora. Si corres, activas su instinto de caza.",
        "titulo": "¡NO CORRAS!",
        "subtitulo": "Alcanzan 50 km/h y activas su instinto de caza",
        "modo": "encuentro",
        "luz": "calida"
    },
    {
        "texto_voz": "Tampoco subas a un árbol: ellos trepan mucho más rápido que tú.",
        "titulo": "NO TREPES ÁRBOLES",
        "subtitulo": "Los osos suben más rápido que cualquier humano",
        "modo": "arbol",
        "luz": "calida"
    },
    {
        "texto_voz": "Retrocede despacio sin darle la espalda y usa spray anti osos a menos de nueve metros.",
        "titulo": "SPRAY ANTI-OSOS",
        "subtitulo": "Retrocede despacio y apunta a menos de 9 metros",
        "modo": "spray",
        "luz": "azul"
    },
    {
        "texto_voz": "Si es un oso pardo con joroba, hazte el muerto boca abajo con tu mochila puesta y las manos en la nuca.",
        "titulo": "OSO PARDO: HAZTE EL MUERTO",
        "subtitulo": "Boca abajo, mochila puesta y manos en la nuca",
        "modo": "pardo",
        "luz": "azul"
    },
    {
        "texto_voz": "Si es un oso negro sin joroba, hazte ver gigante, grita fuerte y pelea. La calma te saca vivo.",
        "titulo": "OSO NEGRO: HAZTE GIGANTE",
        "subtitulo": "Levanta los brazos, grita y no retrocedas",
        "modo": "negro",
        "luz": "azul"
    }
]

async def generar_audios():
    clips_audio = []
    duraciones = []
    for i, esc in enumerate(ESCENAS):
        archivo = f"voz_{i}.mp3"
        comunicar = edge_tts.Communicate(esc["texto_voz"], "es-MX-JorgeNeural", rate="+8%")
        await comunicar.save(archivo)
        clip = AudioFileClip(archivo)
        clips_audio.append(clip)
        duraciones.append(clip.duration + 0.35)
    return clips_audio, duraciones

def cargar_fuente(tamano):
    rutas = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    ]
    for r in rutas:
        if os.path.exists(r):
            return ImageFont.truetype(r, tamano)
    return ImageFont.load_default()

FONT_TITULO = cargar_fuente(76)
FONT_SUB = cargar_fuente(44)

def dibujar_oso(draw, cx, cy, escala, es_negro=False, levantado=False):
    color_cuerpo = (28, 30, 36) if es_negro else (115, 68, 38)
    color_sombra = (15, 16, 20) if es_negro else (78, 44, 22)
    color_hocico = (140, 110, 85) if es_negro else (185, 140, 100)
    borde = (10, 10, 12)
    grosor = max(4, int(7 * escala))

    # Sombra 3D en el suelo
    draw.ellipse([cx - 210*escala, cy + 110*escala, cx + 210*escala, cy + 165*escala], fill=(0, 0, 0, 110))

    if levantado:
        # Oso erguido en dos patas
        draw.ellipse([cx - 110*escala, cy - 260*escala, cx + 110*escala, cy + 120*escala], fill=color_cuerpo, outline=borde, width=grosor)
        draw.ellipse([cx - 70*escala, cy - 350*escala, cx + 70*escala, cy - 210*escala], fill=color_cuerpo, outline=borde, width=grosor)
        # Orejas
        draw.ellipse([cx - 75*escala, cy - 370*escala, cx - 35*escala, cy - 330*escala], fill=color_cuerpo, outline=borde, width=grosor)
        draw.ellipse([cx + 35*escala, cy - 370*escala, cx + 75*escala, cy - 330*escala], fill=color_cuerpo, outline=borde, width=grosor)
        # Hocico y ojos
        draw.ellipse([cx - 35*escala, cy - 295*escala, cx + 35*escala, cy - 240*escala], fill=color_hocico, outline=borde, width=max(2, grosor-2))
        draw.ellipse([cx - 12*escala, cy - 290*escala, cx + 12*escala, cy - 272*escala], fill=borde)
        draw.ellipse([cx - 35*escala, cy - 315*escala, cx - 22*escala, cy - 302*escala], fill=(255, 60, 60))
        draw.ellipse([cx + 22*escala, cy - 315*escala, cx + 35*escala, cy - 302*escala], fill=(255, 60, 60))
    else:
        # Patas traseras y delanteras
        draw.rounded_rectangle([cx - 160*escala, cy + 10*escala, cx - 95*escala, cy + 140*escala], radius=20, fill=color_sombra, outline=borde, width=grosor)
        draw.rounded_rectangle([cx + 75*escala, cy + 10*escala, cx + 140*escala, cy + 140*escala], radius=20, fill=color_sombra, outline=borde, width=grosor)
        # Cuerpo
        draw.ellipse([cx - 190*escala, cy - 95*escala, cx + 165*escala, cy + 85*escala], fill=color_cuerpo, outline=borde, width=grosor)
        # Joroba característica del Grizzly (solo si NO es oso negro)
        if not es_negro:
            draw.ellipse([cx + 35*escala, cy - 135*escala, cx + 150*escala, cy - 30*escala], fill=color_cuerpo, outline=borde, width=grosor)
        # Cabeza
        draw.ellipse([cx + 115*escala, cy - 95*escala, cx + 245*escala, cy + 25*escala], fill=color_cuerpo, outline=borde, width=grosor)
        # Orejas
        draw.ellipse([cx + 125*escala, cy - 115*escala, cx + 165*escala, cy - 75*escala], fill=color_cuerpo, outline=borde, width=grosor)
        # Hocico
        draw.ellipse([cx + 210*escala, cy - 55*escala, cx + 275*escala, cy + 5*escala], fill=color_hocico, outline=borde, width=max(2, grosor-2))
        draw.ellipse([cx + 255*escala, cy - 52*escala, cx + 278*escala, cy - 32*escala], fill=borde)
        # Ojo
        draw.ellipse([cx + 190*escala, cy - 62*escala, cx + 205*escala, cy - 47*escala], fill=(255, 220, 80))

def dibujar_humano(draw, cx, cy, escala, postura="pie"):
    borde = (10, 10, 12)
    grosor = max(4, int(6 * escala))
    piel = (235, 185, 145)
    chaqueta = (225, 75, 45)
    pantalon = (45, 75, 120)
    mochila = (40, 145, 85)

    if postura == "suelo":
        # Sombra
        draw.ellipse([cx - 170*escala, cy + 20*escala, cx + 170*escala, cy + 65*escala], fill=(0, 0, 0, 110))
        # Cuerpo boca abajo
        draw.rounded_rectangle([cx - 140*escala, cy - 25*escala, cx + 90*escala, cy + 35*escala], radius=25, fill=chaqueta, outline=borde, width=grosor)
        # Mochila escudo arriba
        draw.rounded_rectangle([cx - 65*escala, cy - 65*escala, cx + 45*escala, cy - 5*escala], radius=22, fill=mochila, outline=borde, width=grosor)
        # Cabeza y manos en la nuca
        draw.ellipse([cx + 80*escala, cy - 30*escala, cx + 145*escala, cy + 35*escala], fill=piel, outline=borde, width=grosor)
        draw.rounded_rectangle([cx + 65*escala, cy - 42*escala, cx + 115*escala, cy - 12*escala], radius=12, fill=chaqueta, outline=borde, width=grosor)
    else:
        # Sombra
        draw.ellipse([cx - 90*escala, cy + 150*escala, cx + 90*escala, cy + 185*escala], fill=(0, 0, 0, 110))
        # Piernas
        draw.rounded_rectangle([cx - 42*escala, cy + 35*escala, cx - 8*escala, cy + 165*escala], radius=14, fill=pantalon, outline=borde, width=grosor)
        draw.rounded_rectangle([cx + 8*escala, cy + 35*escala, cx + 42*escala, cy + 165*escala], radius=14, fill=pantalon, outline=borde, width=grosor)
        # Mochila
        draw.rounded_rectangle([cx - 68*escala, cy - 75*escala, cx - 25*escala, cy + 25*escala], radius=18, fill=mochila, outline=borde, width=grosor)
        # Torso
        draw.rounded_rectangle([cx - 45*escala, cy - 85*escala, cx + 45*escala, cy + 45*escala], radius=22, fill=chaqueta, outline=borde, width=grosor)
        # Cabeza
        draw.ellipse([cx - 38*escala, cy - 165*escala, cx + 38*escala, cy - 88*escala], fill=piel, outline=borde, width=grosor)

        if postura == "gigante":
            # Brazos bien arriba haciéndose gigante
            draw.rounded_rectangle([cx - 95*escala, cy - 210*escala, cx - 45*escala, cy - 65*escala], radius=16, fill=chaqueta, outline=borde, width=grosor)
            draw.rounded_rectangle([cx + 45*escala, cy - 210*escala, cx + 95*escala, cy - 65*escala], radius=16, fill=chaqueta, outline=borde, width=grosor)
        elif postura == "spray":
            # Brazo extendido con lata de spray
            draw.rounded_rectangle([cx + 35*escala, cy - 65*escala, cx + 125*escala, cy - 35*escala], radius=12, fill=chaqueta, outline=borde, width=grosor)
            draw.rectangle([cx + 120*escala, cy - 80*escala, cx + 145*escala, cy - 30*escala], fill=(240, 40, 40), outline=borde, width=4)
        else:
            # Brazos alerta
            draw.rounded_rectangle([cx - 72*escala, cy - 75*escala, cx - 42*escala, cy + 25*escala], radius=14, fill=chaqueta, outline=borde, width=grosor)
            draw.rounded_rectangle([cx + 42*escala, cy - 75*escala, cx + 72*escala, cy + 25*escala], radius=14, fill=chaqueta, outline=borde, width=grosor)

def renderizar_cuadro(t, duraciones):
    acum = 0.0
    idx_escena = len(ESCENAS) - 1
    t_local = 0.0
    for i, d in enumerate(duraciones):
        if t < acum + d:
            idx_escena = i
            t_local = t - acum
            break
        acum += d

    esc = ESCENAS[idx_escena]
    progreso = min(1.0, t_local / max(0.1, duraciones[idx_escena]))

    # Lienzo más grande para movimiento continuo de cámara (90%+ del tiempo)
    pad = 140
    W, H = WIDTH + pad * 2, HEIGHT + pad * 2
    img = Image.new("RGBA", (W, H))
    draw = ImageDraw.Draw(img)

    # Cielo e iluminación narrativa (cálida vs azul dramática)
    if esc["luz"] == "calida":
        cielo_top = (255, 175, 85)
        cielo_bot = (255, 225, 150)
        suelo_col = (68, 105, 52)
        arbol_col = (34, 65, 32)
    else:
        cielo_top = (14, 28, 58)
        cielo_bot = (36, 68, 118)
        suelo_col = (24, 44, 52)
        arbol_col = (14, 30, 42)

    for y in range(0, int(H * 0.65), 8):
        r = y / (H * 0.65)
        c = tuple(int(cielo_top[k] * (1 - r) + cielo_bot[k] * r) for k in range(3))
        draw.rectangle([0, y, W, y + 8], fill=c)

    # Suelo 3D con perspectiva
    draw.rectangle([0, int(H * 0.62), W, H], fill=suelo_col)
    draw.line([0, int(H * 0.62), W, int(H * 0.62)], fill=(10, 15, 12), width=8)

