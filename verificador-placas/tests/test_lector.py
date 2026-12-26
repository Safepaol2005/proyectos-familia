import random
from pathlib import Path

import cv2
import numpy as np
import pytest

from placas.cli import main
from placas.lector import MODELO, LectorPlacas, SinPlaca

pytest.importorskip("PIL")
from placas.sintetico import buscar_fuentes, deformar, dibujar, escena, placa_al_azar  # noqa: E402

pytestmark = pytest.mark.skipif(not MODELO.exists(), reason="falta entrenar el modelo")


@pytest.fixture(scope="module")
def lector():
    return LectorPlacas()


@pytest.fixture(scope="module")
def fuente():
    try:
        rutas = buscar_fuentes()
    except RuntimeError as e:
        pytest.skip(str(e))
    return next((r for r in rutas if Path(r).stem == "DejaVuSans-Bold"), rutas[0])


def test_lee_recortes(lector, fuente):
    azar = random.Random(99)
    bien = 0
    for i in range(100):
        placa = placa_al_azar(azar, moto=i % 3 == 0)
        gris = deformar(dibujar(placa, fuente, azar), azar, fuerza=0.5)
        bien += lector.leer_recorte(gris).placa == placa
    assert bien >= 85


def test_encuentra_y_lee_en_una_escena(lector, fuente, tmp_path, capsys):
    azar = random.Random(5)
    bien = 0
    for i in range(40):
        placa = placa_al_azar(azar, moto=i % 3 == 0)
        foto, _ = escena(dibujar(placa, fuente, azar), azar)
        try:
            bien += lector.leer(foto).placa == placa
        except SinPlaca:
            pass
    assert bien >= 24
    ruta = tmp_path / "año.png"
    cv2.imencode(".png", foto)[1].tofile(ruta)
    assert main(["leer", str(ruta)]) in (0, 1)


def test_dice_cuando_no_hay_placa(lector):
    with pytest.raises(SinPlaca):
        lector.leer(np.full((400, 600, 3), 90, np.uint8))


def test_archivo_que_no_es_imagen(tmp_path, capsys):
    malo = tmp_path / "x.jpg"
    malo.write_text("hola")
    assert main(["leer", str(malo)]) == 1
