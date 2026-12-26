"""Dibuja placas inventadas para entrenar.

Así el modelo aprende sin usar placas de personas reales. Lo que no aparece
aquí (reflejos, barro, placas dobladas) el modelo no lo conoce.
"""

from __future__ import annotations

import random
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from placas.formato import ALTO, ANCHO, POSICIONES

CIUDADES = ("BOGOTA D.C.", "MEDELLIN", "CALI", "MADRID", "CARTAGENA", "TUNJA", "FUNZA",
            "CHIA", "PASTO", "IBAGUE", "NEIVA", "MOSQUERA")


def placa_al_azar(azar: random.Random, moto: bool) -> str:
    ultimo = POSICIONES[0] if moto else POSICIONES[3]
    return "".join(azar.choice(p) for p in (*POSICIONES[:5], ultimo))


def _texto(d: ImageDraw.ImageDraw, texto: str, ruta: str, tamano: int, caja, color) -> None:
    """Escribe `texto` repartido en la caja (x0, y0, x1, y1), sin que se monten."""
    x0, y0, x1, y1 = caja
    paso = (x1 - x0) / len(texto)
    fuente = _fuente(ruta, tamano)
    ancho = max(fuente.getlength(c) for c in texto)
    if ancho > paso:
        fuente = _fuente(ruta, int(tamano * paso / ancho))
    for i, c in enumerate(texto):
        d.text((x0 + paso * (i + 0.5), (y0 + y1) / 2), c, font=fuente, fill=color, anchor="mm")


def dibujar(placa: str, ruta_fuente: str, azar: random.Random) -> np.ndarray:
    """Placa de frente y limpia, en BGR."""
    moto = placa[-1].isalpha()
    w, h = (264, 190) if moto else (330, 165)
    fondo = azar.choice([(azar.randint(215, 255), azar.randint(165, 215), azar.randint(0, 60))] * 3
                        + [(azar.randint(215, 250),) * 3])
    tinta = (azar.randint(0, 45),) * 3
    im = Image.new("RGB", (w, h), fondo)
    d = ImageDraw.Draw(im)
    if azar.random() < 0.8:
        d.rounded_rectangle((4, 4, w - 5, h - 5), 10, outline=tinta, width=azar.randint(2, 5))

    if moto:
        tamano = azar.randint(66, 84)
        m = azar.randint(16, 40)
        _texto(d, placa[:3], ruta_fuente, tamano, (m, 12, w - m, 88), tinta)
        _texto(d, placa[3:], ruta_fuente, tamano, (m, 84, w - m, 160), tinta)
    else:
        tamano = azar.randint(78, 102)
        hueco, m, y = azar.randint(8, 34), azar.randint(12, 24), azar.randint(-6, 6)
        medio = w / 2
        _texto(d, placa[:3], ruta_fuente, tamano,
               (m, 18 + y, medio - hueco / 2, 128 + y), tinta)
        _texto(d, placa[3:], ruta_fuente, tamano,
               (medio + hueco / 2, 18 + y, w - m, 128 + y), tinta)
        if azar.random() < 0.5:
            d.ellipse((medio - 4, 70 + y, medio + 4, 78 + y), fill=tinta)
    ciudad = _fuente(ruta_fuente, azar.randint(15, 21))
    d.text((w / 2, h - 18), azar.choice(CIUDADES), font=ciudad, fill=tinta, anchor="mm")
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)


_cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _fuente(ruta: str, tamano: int) -> ImageFont.FreeTypeFont:
    if (ruta, tamano) not in _cache:
        _cache[ruta, tamano] = ImageFont.truetype(ruta, tamano)
    return _cache[ruta, tamano]


def deformar(im: np.ndarray, azar: random.Random, fuerza: float = 1.0) -> np.ndarray:
    """Imita una foto recortada: ángulo, sombra, desenfoque, ruido y compresión.

    Devuelve la imagen gris de ALTO x ANCHO que recibe el modelo.
    """
    h, w = im.shape[:2]
    j = 0.09 * fuerza
    origen = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    # Desplaza las esquinas hacia adentro o afuera: recorte ajustado o con borde.
    destino = np.float32([[x * ANCHO / w + azar.uniform(-j, j) * ANCHO,
                           y * ALTO / h + azar.uniform(-j, j) * ALTO] for x, y in origen])
    m = cv2.getPerspectiveTransform(origen, destino)
    borde = tuple(azar.randint(0, 200) for _ in range(3))
    out = cv2.warpPerspective(im, m, (ANCHO, ALTO), flags=cv2.INTER_AREA, borderValue=borde)
    out = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY)

    if azar.random() < 0.4:  # sombra de borde suave
        x0, x1 = azar.uniform(0, ANCHO), azar.uniform(0, ANCHO)
        poligono = np.int32([[x0, 0], [x1, ALTO], [ANCHO, ALTO], [ANCHO, 0]])
        luz = np.full((ALTO, ANCHO), 255, np.uint8)
        cv2.fillPoly(luz, [poligono], azar.randint(90, 200))
        out = cv2.multiply(out, cv2.blur(luz, (7, 7)), scale=1 / 255)
    if azar.random() < 0.5 * fuerza:  # foto lejana
        e = azar.uniform(0.35, 0.9)
        chica = cv2.resize(out, None, fx=e, fy=e, interpolation=cv2.INTER_AREA)
        out = cv2.resize(chica, (ANCHO, ALTO), interpolation=cv2.INTER_LINEAR)
    if azar.random() < 0.35 * fuerza:  # cámara movida
        n = azar.choice([3, 5, 7])
        k = np.zeros((n, n), np.float32)
        k[n // 2] = 1 / n
        giro = cv2.getRotationMatrix2D((n // 2, n // 2), azar.uniform(0, 180), 1)
        k = cv2.warpAffine(k, giro, (n, n))
        out = cv2.filter2D(out, -1, k / k.sum())
    out = cv2.convertScaleAbs(out, alpha=azar.uniform(0.45, 1.15), beta=azar.uniform(-10, 45))
    ruido = np.random.default_rng(azar.getrandbits(32)).normal(
        0, azar.uniform(0, 12) * fuerza, out.shape)
    out = np.clip(out + ruido, 0, 255).astype(np.uint8)
    if azar.random() < 0.5:
        ok, buf = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, azar.randint(30, 90)])
        out = cv2.imdecode(buf, cv2.IMREAD_GRAYSCALE)
    return out


def escena(im: np.ndarray, azar: random.Random) -> tuple[np.ndarray, np.ndarray]:
    """Pega la placa sobre un 'carro' de color. Devuelve la foto y las 4 esquinas."""
    W, H = 960, 640
    base = np.full((H, W, 3), [azar.randint(20, 170) for _ in range(3)], np.uint8)
    carro = [azar.randint(0, 230) for _ in range(3)]
    cv2.rectangle(base, (120, 120), (840, 560), carro, -1)
    cv2.rectangle(base, (200, 150), (760, 280), (60, 50, 40), -1)
    for x in (150, 710):
        cv2.rectangle(base, (x, 330), (x + 100, 390), (40, 40, 190), -1)
    h, w = im.shape[:2]
    esc = azar.uniform(0.45, 0.95)
    a = np.deg2rad(azar.uniform(-12, 12))
    cx, cy = azar.randint(360, 600), azar.randint(400, 470)
    esquinas = []
    for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        x, y = x * esc * azar.uniform(0.94, 1.06), y * esc * azar.uniform(0.94, 1.06)
        esquinas.append([cx + x * np.cos(a) - y * np.sin(a), cy + x * np.sin(a) + y * np.cos(a)])
    esquinas = np.float32(esquinas)
    m = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), esquinas)
    capa = cv2.warpPerspective(im, m, (W, H))
    mascara = cv2.warpPerspective(np.full((h, w), 255, np.uint8), m, (W, H))
    base[mascara > 127] = capa[mascara > 127]
    base = cv2.GaussianBlur(base, (3, 3), 0)
    ruido = np.random.default_rng(azar.getrandbits(32)).normal(0, 4, base.shape)
    return np.clip(base + ruido, 0, 255).astype(np.uint8), esquinas


_BUSCADAS = ("DejaVuSans-Bold", "DejaVuSansCondensed-Bold", "FreeSansBold", "Inter-Bold",
             "Inter-SemiBold", "InterDisplay-Bold", "GilliusADF-BoldCond", "GilliusADF-Bold",
             "GilliusADFNo2-Cond", "FiraSans-SemiBold", "FiraSans-Black", "Carlito-Bold",
             "Poppins-Bold", "LiberationSans-Bold", "LiberationSansNarrow-Bold",
             "texgyreheroscn-bold", "texgyreheros-bold", "texgyreadventor-bold",
             "Roboto-Bold", "arialbd", "ARIALNB", "bahnschrift", "calibrib", "verdanab",
             "impact", "Impact", "Arial Bold", "Arial Narrow Bold")
_CARPETAS = ("/usr/share/fonts", "/usr/share/texmf/fonts", "/Library/Fonts",
             "/System/Library/Fonts", "C:/Windows/Fonts")


def buscar_fuentes(carpeta: str | None = None) -> list[str]:
    """Todas las de `carpeta`, o las conocidas que tenga este computador."""
    raices = [carpeta] if carpeta else _CARPETAS
    rutas = [r for raiz in raices for r in Path(raiz).rglob("*")
             if r.suffix.lower() in {".ttf", ".otf"}]
    if not carpeta:
        rutas = [r for r in rutas if r.stem in _BUSCADAS]
    unicas = {r.stem: str(r) for r in sorted(rutas)}
    if not unicas:
        raise RuntimeError("No encontré tipos de letra. Usa --fuentes con una carpeta de .ttf.")
    return [unicas[k] for k in sorted(unicas)]
