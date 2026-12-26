"""Encuentra la placa dentro de la foto completa y la endereza.

Usa color y forma, sin IA. Sirve para fotos cercanas y con buena luz. Es la
parte más débil del proyecto (ver decisión P-1 en tareas/edicson.md).
"""

from __future__ import annotations

import cv2
import numpy as np

from placas.formato import ALTO, ANCHO

_NUCLEO = np.ones((5, 5), np.uint8)


def _ordenar(puntos: np.ndarray) -> np.ndarray:
    """Arriba-izquierda, arriba-derecha, abajo-derecha, abajo-izquierda."""
    centro = puntos.mean(0)
    p = puntos[np.argsort(np.arctan2(puntos[:, 1] - centro[1], puntos[:, 0] - centro[0]))]
    return np.roll(p, -int(np.argmin(p.sum(1))), axis=0).astype(np.float32)


def _mascaras(im: np.ndarray):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    yield cv2.inRange(hsv, (14, 90, 70), (36, 255, 255))   # amarilla: particular
    yield cv2.inRange(hsv, (0, 0, 150), (180, 50, 255))    # blanca: servicio público


def candidatas(im: np.ndarray) -> list[np.ndarray]:
    """Esquinas de las zonas que podrían ser una placa, de la mejor a la peor."""
    total, halladas = im.shape[0] * im.shape[1], []
    for mascara in _mascaras(im):
        mascara = cv2.morphologyEx(mascara, cv2.MORPH_CLOSE, _NUCLEO)
        contornos, _ = cv2.findContours(mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in contornos:
            contorno = cv2.convexHull(c)
            area = cv2.contourArea(contorno)
            if not 0.002 * total < area < 0.9 * total:
                continue
            aprox = cv2.approxPolyDP(contorno, 0.04 * cv2.arcLength(contorno, True), True)
            esquinas = (aprox.reshape(-1, 2) if len(aprox) == 4
                        else cv2.boxPoints(cv2.minAreaRect(contorno)))
            esquinas = _ordenar(esquinas.astype(np.float32))
            ancho = np.linalg.norm(esquinas[1] - esquinas[0])
            alto = np.linalg.norm(esquinas[3] - esquinas[0])
            caja = cv2.contourArea(esquinas)
            if alto < 12 or caja == 0 or not 1.0 < ancho / alto < 3.2:
                continue
            # Una placa llena su recuadro y tiene tinta oscura adentro.
            gris = recortar(im, esquinas)
            tinta = float((gris < 0.6 * np.percentile(gris, 90)).mean())
            if not 0.08 < tinta < 0.6:
                continue
            halladas.append((min(area / caja, 1.0) - abs(tinta - 0.25), esquinas))
    return [e for _, e in sorted(halladas, key=lambda t: -t[0])]


def recortar(im: np.ndarray, esquinas: np.ndarray) -> np.ndarray:
    """Placa enderezada y en gris, del tamaño que recibe el modelo."""
    destino = np.float32([[0, 0], [ANCHO, 0], [ANCHO, ALTO], [0, ALTO]])
    m = cv2.getPerspectiveTransform(esquinas, destino)
    # Se reduce antes de enderezar para no perder trazos finos en fotos grandes.
    ancho = max(np.linalg.norm(esquinas[1] - esquinas[0]), 1)
    if ancho > 2 * ANCHO:
        e = 2 * ANCHO / ancho
        im = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_AREA)
        m = cv2.getPerspectiveTransform((esquinas * e).astype(np.float32), destino)
    return cv2.cvtColor(cv2.warpPerspective(im, m, (ANCHO, ALTO)), cv2.COLOR_BGR2GRAY)
