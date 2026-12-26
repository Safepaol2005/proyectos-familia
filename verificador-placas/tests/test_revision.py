from datetime import date

import pytest

from placas.cli import main
from placas.formato import normalizar, tipo
from placas.revision import Datos, en_regla, revisar

HOY = date(2026, 6, 1)
BIEN = date(2027, 1, 1)


def test_formato():
    assert normalizar("abc-123") == "ABC123"
    assert normalizar(" abc 12d ") == "ABC12D"
    assert (tipo("ABC123"), tipo("ABC12D")) == ("carro", "moto")
    for malo in ("AB1234", "ABC12", "ABC1234", "", "ABCD12"):
        with pytest.raises(ValueError):
            normalizar(malo)


@pytest.mark.parametrize(
    ("datos", "esperado"),
    [
        (Datos(BIEN, BIEN, multas_pendientes=0), True),
        (Datos(BIEN, rtm_no_aplica=True, multas_pendientes=0), True),
        (Datos(HOY, BIEN, multas_pendientes=0), True),               # vence hoy: aún sirve
        (Datos(date(2026, 5, 31), BIEN, multas_pendientes=0), False),
        (Datos(BIEN, BIEN, multas_pendientes=2), False),
        (Datos(BIEN, BIEN), None),                                   # nadie miró las multas
        (Datos(), None),
        (Datos(date(2026, 5, 31)), False),                           # un problema ya basta
    ],
)
def test_en_regla(datos, esperado):
    assert en_regla(revisar(datos, HOY)) is esperado


def test_avisa_antes_de_vencer():
    assert revisar(Datos(soat_vence=date(2026, 6, 20)), HOY)[0].estado == "por vencer"


def test_terminal(capsys):
    assert main(["revisar", "abc123", "--multas", "0"]) == 0
    assert "faltan datos" in capsys.readouterr().out
    assert main(["revisar", "xx"]) == 1
