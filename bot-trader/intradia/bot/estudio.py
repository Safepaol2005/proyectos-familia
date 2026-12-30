"""Experimento 1, parte A: ¿alguna estrategia tiene ventaja con la historia larga?

    python bot/estudio.py --datos /tmp/datos

Sigue bot-trader/experimentos/01-protocolo.md. Solo lee precios. Las fórmulas
están escritas aquí, sin librerías de estadística, para que se puedan revisar.
"""

from __future__ import annotations

import argparse
import itertools
import math
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

from main import BAR_LOOKBACK, build_universe, create_alpaca_client, normalize_bars_df
from strategies import MeanReversionStrategy, MomentumBreakoutStrategy, TrendFollowingStrategy

N = NormalDist()
CORTE = "2026-01-01"            # desde aquí ya no es prueba honesta
PARTICION, TOPE, RIESGO, CAPITAL = 0.20, 20_000.0, 0.01, 100_000.0
REZAGOS, REPETICIONES, BLOQUE = 10, 5_000, 10
MINUTO = 60_000_000_000

ACTUALES = {"SPY": (50, 3.0), "QQQ": (50, 3.0), "BTC/USD": (40, 2.0), "GLD": (20, 100),
            "USO": (9, 50)}
# Las mismas combinaciones que se probaron para elegir los parámetros actuales.
REJILLAS = {
    "reversion": list(itertools.product((10, 20, 30, 50), (1.5, 2.0, 2.5, 3.0))),
    "ruptura": list(itertools.product((10, 20, 40, 60), (1.0, 1.5, 2.0))),
    "tendencia": [(f, s) for f, s in itertools.product((9, 20, 50), (50, 100, 200)) if f < s],
}
FAMILIA = {"SPY": "reversion", "QQQ": "reversion", "BTC/USD": "ruptura", "GLD": "tendencia",
           "USO": "tendencia"}


# --- señales: iguales a strategies/*.decide, pero para todas las velas a la vez

def senales(df: pd.DataFrame, familia: str, params: tuple) -> tuple[np.ndarray, np.ndarray]:
    """(comprar si no tengo, vender si tengo) al cierre de cada vela."""
    c = df["close"]
    if familia == "reversion":
        n, k = params
        media, sd = c.rolling(n).mean(), c.rolling(n).std(ddof=0)
        return (c < media - k * sd).to_numpy(), (c >= media).to_numpy()
    if familia == "ruptura":
        n, k = params
        previas = df.shift(1).rolling(n)
        volumen = df["volume"] >= k * previas["volume"].mean()
        return ((volumen & (c > previas["high"].max())).to_numpy(),
                (volumen & (c < previas["low"].min())).to_numpy())
    rapida, lenta = params
    ventana = max(BAR_LOOKBACK, lenta + 50)
    (r1, r0), (l1, l0) = (_ema_en_ventana(c, n, ventana) for n in (rapida, lenta))
    return (r0 <= l0) & (r1 > l1), r1 < l1


def _ema_en_ventana(c: pd.Series, n: int, ventana: int) -> tuple[np.ndarray, np.ndarray]:
    """EMA de hoy y de ayer, como la calcula el bot: arrancando en cada ventana."""
    b = 1 - 2 / (n + 1)
    total = c.ewm(span=n, adjust=False).mean()
    ajuste = total.shift(ventana - 1) - c.shift(ventana - 1)
    return ((total - b ** (ventana - 1) * ajuste).to_numpy(),
            (total.shift(1) - b ** (ventana - 2) * ajuste).to_numpy())


# --- simulador

def simular(velas: pd.DataFrame, minutos: int, edad: int, cuartos: pd.DataFrame, comprar, vender,
            costo: float, limite: bool = True) -> tuple[pd.Series, list[dict]]:
    """Recorre los cuartos de hora en que se puede operar. Devuelve capital por día y operaciones."""
    fin = velas.index.as_unit("ns").asi8 + minutos * MINUTO
    t = cuartos.index.as_unit("ns").asi8
    ultima = np.searchsorted(fin, t, side="right") - 1
    # Mismo dimensionamiento por ATR que el bot.
    previo = velas["close"].shift(1)
    rango = pd.concat([velas["high"] - velas["low"], (velas["high"] - previo).abs(),
                       (velas["low"] - previo).abs()], axis=1).max(axis=1)
    atr = rango.rolling(14).mean().to_numpy()
    cierre = velas["close"].to_numpy()
    apertura, final = cuartos["open"].to_numpy(), cuartos["close"].to_numpy()
    dias = cuartos.index.normalize()
    codigo = dias.as_unit("ns").asi8
    fin_de_dia = np.r_[codigo[1:] != codigo[:-1], True]

    efectivo, q, entrada, evaluada, vetado = CAPITAL, 0.0, 0.0, -1, None
    curva, ops = [], []
    for j in range(len(t)):
        p, i = apertura[j], ultima[j]
        if q and limite and (p - entrada) * q <= -RIESGO * (efectivo + q * p):
            efectivo += q * p * (1 - costo)
            ops[-1] |= {"venta": t[j], "resultado": (p * (1 - costo) - entrada) * q, "limite": True}
            q, vetado = 0.0, codigo[j]
        # El bot decide un minuto después de cerrar la vela, y esa demora cuenta.
        if i >= 0 and i != evaluada and t[j] + MINUTO - fin[i] <= edad * MINUTO:
            evaluada = i
            if q and vender[i]:
                efectivo += q * p * (1 - costo)
                ops[-1] |= {"venta": t[j], "resultado": (p * (1 - costo) - entrada) * q}
                q = 0.0
            elif not q and comprar[i] and vetado != codigo[j] and atr[i] > 0:
                q = min(RIESGO * efectivo / atr[i], min(PARTICION * efectivo, TOPE) / cierre[i])
                entrada = p * (1 + costo)
                efectivo -= q * entrada
                ops.append({"compra": t[j]})
        if fin_de_dia[j]:
            curva.append(efectivo + q * final[j])
    return pd.Series(curva, index=dias[fin_de_dia]), ops


# --- estadística

def alfa(r: np.ndarray, x: np.ndarray) -> dict:
    """Regresión r = a + b·x con errores Newey-West. p de una cola para a > 0."""
    X = np.column_stack([np.ones_like(x), x])
    inv = np.linalg.inv(X.T @ X)
    a, b = inv @ X.T @ r
    e = r - a - b * x
    u = X * e[:, None]
    S = u.T @ u
    for k in range(1, REZAGOS + 1):
        g = u[k:].T @ u[:-k]
        S += (1 - k / (REZAGOS + 1)) * (g + g.T)
    ee = math.sqrt((inv @ S @ inv)[0, 0])
    z = a / ee if ee > 0 else 0.0
    return {"a": a, "b": b, "z": z, "p": 1 - N.cdf(z), "resto": r - b * x}


def holm(p: dict[str, float]) -> dict[str, float]:
    orden, previo, salida = sorted(p, key=p.get), 0.0, {}
    for i, k in enumerate(orden):
        previo = max(previo, min(1.0, (len(p) - i) * p[k]))
        salida[k] = previo
    return salida


def intervalo(r: np.ndarray, x: np.ndarray, semilla: int = 0) -> tuple[float, float]:
    """IC de 95 % del alfa diario. Bootstrap estacionario: bloques de largo aleatorio."""
    azar, n = np.random.default_rng(semilla), len(r)
    valores = np.empty(REPETICIONES)
    for k in range(REPETICIONES):
        nuevo = azar.random(n) < 1 / BLOQUE
        nuevo[0] = True
        arranque = azar.integers(0, n, n)
        grupo = np.maximum.accumulate(np.where(nuevo, np.arange(n), 0))
        i = (arranque[grupo] + np.arange(n) - grupo) % n
        ri, xi = r[i], x[i]
        b = np.cov(ri, xi)[0, 1] / xi.var(ddof=1)
        valores[k] = ri.mean() - b * xi.mean()
    return tuple(np.quantile(valores, (0.025, 0.975)))


def sharpe(r: np.ndarray) -> float:
    return r.mean() / r.std(ddof=1) if r.std() > 0 else 0.0


def dsr(r: np.ndarray, sharpes: list[float]) -> float:
    """Deflated Sharpe Ratio (Bailey y López de Prado, 2014)."""
    if r.std() == 0:
        return 0.0
    n, g = len(sharpes), 0.5772156649
    azar = np.std(sharpes, ddof=1) * ((1 - g) * N.inv_cdf(1 - 1 / n)
                                      + g * N.inv_cdf(1 - 1 / (n * math.e)))
    s, z = sharpe(r), (r - r.mean()) / r.std()
    asimetria, curtosis = (z ** 3).mean(), (z ** 4).mean()
    varianza = 1 - asimetria * s + (curtosis - 1) / 4 * s ** 2
    return N.cdf((s - azar) * math.sqrt(len(r) - 1) / math.sqrt(varianza))


def pbo(R: np.ndarray, grupos: int = 16) -> float:
    """Probabilidad de sobreajuste por validación cruzada combinatoria (CSCV).

    En cada mitad posible de la historia elige la mejor combinación y mira si en
    la otra mitad queda por debajo de la mediana.
    """
    R = R[:, R.std(axis=0) > 0]
    partes = np.array_split(R, grupos)
    suma = np.array([p.sum(0) for p in partes])
    cuad = np.array([(p ** 2).sum(0) for p in partes])
    largo = np.array([len(p) for p in partes])

    def sr(idx):
        n = largo[idx].sum()
        m = suma[idx].sum(0) / n
        return m / np.sqrt(np.maximum(cuad[idx].sum(0) / n - m ** 2, 1e-18))

    malas = total = 0
    todos = set(range(grupos))
    for dentro in itertools.combinations(range(grupos), grupos // 2):
        mejor = int(np.argmax(sr(list(dentro))))
        fuera = sr(list(todos - set(dentro)))
        rango = ((fuera < fuera[mejor]).sum() + 0.5 * (fuera == fuera[mejor]).sum()) / len(fuera)
        malas += rango <= 0.5
        total += 1
    return malas / total


# --- datos

def descargar(api, symbol: str, marco, crypto: bool, carpeta: Path, nombre: str) -> pd.DataFrame:
    ruta = carpeta / f"{symbol.replace('/', '')}-{nombre}.csv.gz"
    if ruta.exists():
        return pd.read_csv(ruta, index_col=0, parse_dates=True)
    partes, inicio = [], datetime(2016, 1, 1, tzinfo=timezone.utc)
    ahora = datetime.now(timezone.utc) - timedelta(minutes=20)
    while inicio < ahora:
        hasta = min(inicio + timedelta(days=90), ahora)
        k = {"start": f"{inicio:%Y-%m-%dT%H:%M:%SZ}", "end": f"{hasta:%Y-%m-%dT%H:%M:%SZ}",
             "limit": 10_000}
        bars = (api.get_crypto_bars(symbol, marco, **k) if crypto
                else api.get_bars(symbol, marco, feed="iex", adjustment="split", **k))
        partes.append(normalize_bars_df(bars.df, symbol))
        inicio = hasta
        time.sleep(2 if crypto else 0.5)  # la clave la comparte el bot en vivo
    df = pd.concat([p for p in partes if not p.empty])
    df = df[~df.index.duplicated()].sort_index()
    df.to_csv(ruta)
    return df


def en_sesion(df: pd.DataFrame, crypto: bool) -> pd.DataFrame:
    if crypto:
        return df
    ny = df.index.tz_convert("America/New_York")
    m = ny.hour * 60 + ny.minute
    return df[(m >= 570) & (m < 960)]


# --- estudio

def analizar(symbol: str, config: dict, velas: pd.DataFrame, cuartos: pd.DataFrame) -> dict:
    familia, costo = FAMILIA[symbol], 0.0025 if config["crypto"] else 0.0005
    honesto = cuartos[cuartos.index < pd.Timestamp(CORTE, tz="UTC")]

    def correr(params, costo=costo, limite=True, q=honesto):
        return simular(velas, config["minutes"], config["max_age_minutes"], q,
                       *senales(velas, familia, params), costo, limite)

    curva, ops = correr(ACTUALES[symbol])
    fin_dia = honesto["close"].groupby(honesto.index.normalize()).last()
    x = fin_dia.pct_change().to_numpy()[1:]
    a_r = lambda c: c.pct_change().to_numpy()[1:]  # noqa: E731
    r = a_r(curva)
    A = alfa(r, x)
    rejilla = {p: a_r(correr(p)[0]) for p in REJILLAS[familia]}
    anio = 365 if config["crypto"] else 252
    por_anio = pd.Series(A["resto"], index=curva.index[1:]).groupby(curva.index[1:].year)
    cerradas = [o for o in ops if "venta" in o]
    ir = sharpe(A["resto"])
    return {
        "desde": curva.index[0].date(), "dias": len(r), "ops": len(cerradas),
        "gana": np.mean([o["resultado"] > 0 for o in cerradas]) if cerradas else 0,
        "limites": sum("limite" in o for o in cerradas), "total": curva.iloc[-1] - CAPITAL,
        "caida": (curva / curva.cummax() - 1).min(), "sharpe": sharpe(r) * math.sqrt(anio),
        "beta": A["b"], "alfa": A["a"] * anio, "p": A["p"],
        "ic": [v * anio for v in intervalo(r, x)],
        "dsr": dsr(r, [sharpe(v) for v in rejilla.values()]),
        "pbo": pbo(np.column_stack(list(rejilla.values()))),
        "puesto": 1 + sum(sharpe(v) > sharpe(r) for v in rejilla.values()), "n": len(rejilla),
        "mejor": max(rejilla, key=lambda k: sharpe(rejilla[k])),
        "anios": {int(k): v.sum() for k, v in por_anio},
        "alfa2": alfa(a_r(correr(ACTUALES[symbol], costo * 2)[0]), x)["a"] * anio,
        "alfa0": alfa(a_r(correr(ACTUALES[symbol], 0.0)[0]), x)["a"] * anio,
        "sin_limite": correr(ACTUALES[symbol], limite=False)[0].iloc[-1] - CAPITAL,
        "meses": ((1.645 + 0.842) / ir) ** 2 / (anio / 12) if ir > 0 else math.inf,
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--datos", default="/tmp/datos")
    carpeta = Path(p.parse_args().datos)
    carpeta.mkdir(parents=True, exist_ok=True)
    api = create_alpaca_client()
    uni = build_universe(MeanReversionStrategy(), MomentumBreakoutStrategy(),
                         TrendFollowingStrategy(20, 100), TrendFollowingStrategy(9, 50))
    marco15 = uni["SPY"]["timeframe"]
    R = {}
    print("== Cruce con repetir.py desde 2026-08-12")
    for s, c in uni.items():
        q = descargar(api, s, marco15, c["crypto"], carpeta, "15m")
        v = q if c["minutes"] == 15 else descargar(api, s, c["timeframe"], c["crypto"], carpeta,
                                                   f"{c['minutes']}m")
        q = en_sesion(q, c["crypto"])
        cu, ops = simular(v, c["minutes"], c["max_age_minutes"],
                          q[q.index >= pd.Timestamp("2026-08-12", tz="UTC")],
                          *senales(v, FAMILIA[s], ACTUALES[s]), 0.0025 if c["crypto"] else 0.0005)
        print(f"{s:<8} {sum('venta' in o for o in ops)} ops {cu.iloc[-1] - CAPITAL:+.0f}", flush=True)
        R[s] = analizar(s, c, v, q)
    ajustada = holm({s: r["p"] for s, r in R.items()})
    print("\n== Prueba principal, hasta 2025-12-31")
    for s, r in R.items():
        buenos = sum(v > 0 for v in r["anios"].values()) / len(r["anios"])
        criterios = [ajustada[s] < 0.05, r["dsr"] >= 0.95, r["pbo"] <= 0.20, buenos >= 0.60,
                     r["alfa2"] > 0]
        print(f"{s}: {'PASA' if all(criterios) else 'NO PASA'} ({sum(criterios)}/5) desde {r['desde']}"
              f" | ops {r['ops']} gana {r['gana']:.0%} limites {r['limites']} total {r['total']:+.0f}"
              f" caida {r['caida']:.1%} sharpe {r['sharpe']:.2f}\n"
              f"   alfa {r['alfa']:+.2%}/ano IC95 [{r['ic'][0]:+.2%}, {r['ic'][1]:+.2%}]"
              f" beta {r['beta']:.3f} p {r['p']:.3f} Holm {ajustada[s]:.3f}\n"
              f"   DSR {r['dsr']:.2f} PBO {r['pbo']:.2f} puesto {r['puesto']}/{r['n']}"
              f" mejor {r['mejor']} | anos + {buenos:.0%} "
              + " ".join(f"{k}:{v:+.1%}" for k, v in r["anios"].items())
              + f"\n   alfa sin costo {r['alfa0']:+.2%}, doble costo {r['alfa2']:+.2%} |"
              f" sin limite {r['sin_limite']:+.0f} | meses en vivo {r['meses']:.0f}")


if __name__ == "__main__":
    main()
