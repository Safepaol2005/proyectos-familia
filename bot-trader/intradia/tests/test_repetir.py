import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bot"))
pytest.importorskip("alpaca_trade_api")
import main as bot  # noqa: E402
from repetir import CuentaDeMentira, repetir, universo  # noqa: E402


def preparar(monkeypatch, precio_despues):
    """SPY tranquilo, una caída el martes a las 15:00 UTC y luego `precio_despues`."""
    monkeypatch.setattr(bot, "append_trade_log", lambda **_: None)
    idx = pd.date_range("2026-11-02", "2026-11-11", freq="15min", tz="UTC")
    c = 100 + np.sin(np.arange(len(idx)))
    caida = idx.get_loc(pd.Timestamp("2026-11-10 15:00", tz="UTC"))
    c[caida] = 90
    c[caida + 1:] = precio_despues
    df = pd.DataFrame({"open": np.r_[c[0], c[:-1]], "close": c}, index=idx)
    df["high"], df["low"], df["volume"] = df.max(axis=1) + .5, df.min(axis=1) - .5, 100.0
    uni = {"SPY": universo()["SPY"]}
    api = CuentaDeMentira({("SPY", str(uni["SPY"]["timeframe"])): df}, {"SPY": df},
                          100_000.0, 0.0, 0.0)
    return api, uni, pd.Timestamp("2026-11-09", tz="UTC"), idx[-1]


def test_compra_despues_de_ver_la_caida_y_vende_al_volver(monkeypatch):
    api, *resto = preparar(monkeypatch, 101)
    curva = repetir(api, *resto)
    (op,) = api.operaciones
    # La vela de las 15:00 cierra a las 15:15: antes no se puede saber.
    assert op["compra"] == pd.Timestamp("2026-11-10 15:16:01", tz="UTC")
    assert op["a"] == 90 and op["resultado"] > 0
    assert curva.iloc[-1] == pytest.approx(100_000 + op["resultado"])


def test_corta_la_perdida_y_no_recompra_ese_dia(monkeypatch):
    api, *resto = preparar(monkeypatch, 80)
    repetir(api, *resto)
    (op,) = api.operaciones
    assert op["resultado"] < -1_000 and op["venta"] > op["compra"]


def test_no_mira_el_futuro(monkeypatch):
    curvas = []
    for futuro in (101, 80):
        api, uni, desde, _ = preparar(monkeypatch, futuro)
        curvas.append(repetir(api, uni, desde, pd.Timestamp("2026-11-10 15:00", tz="UTC")))
    assert curvas[0].equals(curvas[1])
