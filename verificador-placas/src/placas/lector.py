"""Lee la placa de una foto con el modelo entrenado."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

from placas.deteccion import candidatas, recortar
from placas.formato import ALTO, ANCHO, POSICIONES

MODELO = Path(__file__).resolve().parents[2] / "modelos" / "lector_v1.onnx"


# Por debajo de esto casi siempre se leyó algo que no era una placa.
CONFIANZA_MINIMA = 0.5


class SinPlaca(ValueError):
    pass


@dataclass(frozen=True)
class Lectura:
    placa: str
    confianza: float  # la del carácter más dudoso, de 0 a 1
    dudosos: tuple[int, ...]  # posiciones que conviene revisar


class LectorPlacas:
    def __init__(self, modelo: str | Path = MODELO, umbral: float = 0.85) -> None:
        self._sesion = ort.InferenceSession(str(modelo), providers=["CPUExecutionProvider"])
        self._umbral = umbral

    def leer_recorte(self, gris: np.ndarray) -> Lectura:
        """`gris` contiene solo la placa."""
        x = cv2.resize(gris, (ANCHO, ALTO), interpolation=cv2.INTER_AREA).astype(np.float32)
        x = (x - x.mean()) / (x.std() + 1)
        placa, probabilidades = "", []
        for alfabeto, salida in zip(POSICIONES, self._sesion.run(None, {"imagen": x[None, None]})):
            p = np.exp(salida[0] - salida[0].max())
            p /= p.sum()
            placa += alfabeto[int(p.argmax())]
            probabilidades.append(float(p.max()))
        dudosos = tuple(i for i, p in enumerate(probabilidades) if p < self._umbral)
        return Lectura(placa, min(probabilidades), dudosos)

    def leer(self, foto: np.ndarray) -> Lectura:
        """Busca la placa en la foto (BGR) y lee la zona más confiable."""
        lecturas = [self.leer_recorte(recortar(foto, e)) for e in candidatas(foto)[:5]]
        mejor = max(lecturas, key=lambda x: x.confianza, default=None)
        if mejor is None or mejor.confianza < CONFIANZA_MINIMA:
            raise SinPlaca("No encontré la placa. Acerca la cámara o recorta la foto.")
        return mejor


def abrir(ruta: str | Path) -> np.ndarray:
    # imdecode y no imread: imread falla en Windows si la ruta tiene tildes.
    im = cv2.imdecode(np.fromfile(ruta, np.uint8), cv2.IMREAD_COLOR)
    if im is None:
        raise ValueError(f"No pude abrir {ruta} como imagen.")
    return im
