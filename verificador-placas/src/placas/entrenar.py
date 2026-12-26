"""Entrena el lector con placas inventadas y lo guarda en ONNX.

    python -m placas.entrenar --ejemplos 40000 --vueltas 14

Mide con tipos de letra que el modelo nunca vio. Aun así son imágenes
inventadas: el dato que importa es el de fotos reales (ver tareas/edicson.md).
"""

from __future__ import annotations

import argparse
import json
import math
import random
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import torch
from torch import nn

from placas.formato import ALTO, ANCHO, POSICIONES
from placas.sintetico import buscar_fuentes, deformar, dibujar, placa_al_azar

PRUEBA = ("FiraSans-SemiBold", "LiberationSansNarrow-Bold", "texgyreheroscn-bold")


class Lector(nn.Module):
    """Extrae rasgos de la imagen y tiene una salida por cada posición de la placa."""

    def __init__(self) -> None:
        super().__init__()

        def bloque(a: int, b: int) -> list[nn.Module]:
            return [nn.Conv2d(a, b, 3, padding=1, bias=False), nn.BatchNorm2d(b), nn.ReLU()]

        self.rasgos = nn.Sequential(
            # Reduce la imagen desde el inicio: así entrena en un computador sin GPU.
            nn.Conv2d(1, 24, 5, stride=2, padding=2, bias=False), nn.BatchNorm2d(24), nn.ReLU(),
            *bloque(24, 32), nn.MaxPool2d(2),
            *bloque(32, 64), *bloque(64, 64), nn.MaxPool2d(2),
            *bloque(64, 96), nn.MaxPool2d((1, 2)),
            *bloque(96, 32), nn.Flatten(), nn.Dropout(0.25),
            nn.Linear(32 * (ALTO // 8) * (ANCHO // 16), 256), nn.ReLU(), nn.Dropout(0.25),
        )
        self.salidas = nn.ModuleList(nn.Linear(256, len(p)) for p in POSICIONES)

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, ...]:
        r = self.rasgos(x)
        return tuple(s(r) for s in self.salidas)


def _generar(args: tuple[int, int, list[str]]) -> tuple[np.ndarray, np.ndarray]:
    semilla, n, fuentes = args
    azar = random.Random(semilla)
    x = np.empty((n, ALTO, ANCHO), np.uint8)
    y = np.empty((n, 6), np.int64)
    for i in range(n):
        placa = placa_al_azar(azar, moto=azar.random() < 0.35)
        x[i] = deformar(dibujar(placa, azar.choice(fuentes), azar), azar)
        y[i] = [p.index(c) for p, c in zip(POSICIONES, placa)]
    return x, y


def generar(n: int, fuentes: list[str], semilla: int, procesos: int):
    trozos = [(semilla * 10_000 + i, min(2000, n - k), fuentes)
              for i, k in enumerate(range(0, n, 2000))]
    with ProcessPoolExecutor(procesos) as ex:
        xs, ys = zip(*ex.map(_generar, trozos))
    return torch.from_numpy(np.concatenate(xs)), torch.from_numpy(np.concatenate(ys))


def preparar(x: torch.Tensor) -> torch.Tensor:
    """Misma normalización que usa lector.py: media 0 y desviación 1 por imagen."""
    x = x.float().unsqueeze(1).contiguous(memory_format=torch.channels_last)
    return (x - x.mean((2, 3), keepdim=True)) / (x.std((2, 3), keepdim=True, correction=0) + 1)


@torch.no_grad()
def medir(modelo: Lector, x: torch.Tensor, y: torch.Tensor) -> tuple[float, float]:
    """Devuelve (caracteres correctos, placas completas correctas)."""
    modelo.eval()
    bien = torch.cat([
        torch.stack([s.argmax(1) for s in modelo(preparar(x[i:i + 512]))], 1) == y[i:i + 512]
        for i in range(0, len(x), 512)
    ])
    return bien.float().mean().item(), bien.all(1).float().mean().item()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ejemplos", type=int, default=40_000)
    p.add_argument("--vueltas", type=int, default=14)
    p.add_argument("--fuentes", help="carpeta con tipos de letra .ttf u .otf")
    p.add_argument("--procesos", type=int, default=2)
    p.add_argument("--salida", default="modelos/lector_v1.onnx")
    a = p.parse_args()

    torch.manual_seed(0)
    fuentes = buscar_fuentes(a.fuentes)
    prueba = [f for f in fuentes if Path(f).stem in PRUEBA] or fuentes[-1:]
    ensenar = [f for f in fuentes if f not in prueba]
    if not ensenar:
        raise SystemExit("Se necesitan al menos dos tipos de letra.")
    x, y = generar(a.ejemplos, ensenar, 1, a.procesos)
    xp, yp = generar(3000, prueba, 2, a.procesos)
    print(f"{len(x)} para entrenar, {len(xp)} para medir", flush=True)

    modelo, lote = Lector().to(memory_format=torch.channels_last), 128
    pasos = a.vueltas * math.ceil(len(x) / lote)
    opt = torch.optim.AdamW(modelo.parameters(), lr=2e-3, weight_decay=1e-2)
    ritmo = torch.optim.lr_scheduler.OneCycleLR(opt, 4e-3, total_steps=pasos, pct_start=0.2)
    perdida = nn.CrossEntropyLoss(label_smoothing=0.02)
    for v in range(a.vueltas):
        modelo.train()
        t, total = time.time(), 0.0
        for i in torch.randperm(len(x)).split(lote):
            costo = sum(perdida(s, y[i, k]) for k, s in enumerate(modelo(preparar(x[i]))))
            opt.zero_grad()
            costo.backward()
            opt.step()
            ritmo.step()
            total += costo.item() * len(i)
        c, pl = medir(modelo, xp, yp)
        print(f"vuelta {v + 1}: pérdida {total / len(x):.3f}  caracteres {c:.2%}"
              f"  placas {pl:.2%}  ({time.time() - t:.0f} s)", flush=True)

    modelo.eval()
    Path(a.salida).parent.mkdir(parents=True, exist_ok=True)
    torch.onnx.export(
        modelo, (torch.zeros(2, 1, ALTO, ANCHO),), a.salida, input_names=["imagen"],
        output_names=[f"p{i}" for i in range(6)], dynamo=False,
        dynamic_axes={"imagen": {0: "n"}} | {f"p{i}": {0: "n"} for i in range(6)},
    )
    Path(a.salida).with_suffix(".json").write_text(json.dumps({
        "datos": "placas inventadas (sintetico.py), sin fotos reales",
        "ejemplos": a.ejemplos, "vueltas": a.vueltas,
        "tipos_de_letra": [Path(f).stem for f in ensenar],
        "medido_con": [Path(f).stem for f in prueba],
        "caracteres_correctos": round(c, 4), "placas_correctas": round(pl, 4),
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
