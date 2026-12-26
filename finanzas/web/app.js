// La página solo muestra: los totales los calcula el servidor (Python).

const formato = new Intl.NumberFormat("es-CO", {
  style: "currency", currency: "COP", maximumFractionDigits: 0,
});
const $ = (id) => document.getElementById(id);

async function pedir(ruta) {
  const respuesta = await fetch(ruta);
  if (!respuesta.ok) throw new Error(`El servidor respondió ${respuesta.status}`);
  return respuesta.json();
}

// "2026-12-21" menos 7 días -> "2026-12-14"
function restarDias(fecha, dias) {
  const d = new Date(`${fecha}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() - dias);
  return d.toISOString().slice(0, 10);
}

// Usa textContent para que una nota nunca se interprete como HTML.
function fila(titulo, detalle, valor) {
  const li = document.createElement("li");
  const texto = document.createElement("span");
  texto.textContent = titulo;
  if (detalle) {
    const small = document.createElement("small");
    small.textContent = detalle;
    texto.append(small);
  }
  const monto = document.createElement("strong");
  monto.textContent = valor;
  li.append(texto, monto);
  return li;
}

let pedido = 0;

async function cargar() {
  const actual = ++pedido;
  $("contenido").hidden = true;
  $("rango").textContent = "";
  $("aviso").textContent = "Cargando…";
  try {
    // Sin fechas, el servidor responde con la semana actual.
    let resumen = await pedir("/api/resumen");
    const atras = Number($("semana").value);
    if (atras) {
      const desde = restarDias(resumen.desde, 7 * atras);
      resumen = await pedir(`/api/resumen?desde=${desde}`);
    }
    const lista = await pedir(`/api/movimientos?desde=${resumen.desde}&hasta=${resumen.hasta}`);
    if (actual !== pedido) return; // ya se eligió otra semana

    $("rango").textContent = `Del ${resumen.desde} al ${resumen.hasta}`;
    $("saldo").textContent = formato.format(resumen.balance);
    $("ingresos").textContent = formato.format(resumen.ingresos);
    $("gastos").textContent = formato.format(resumen.gastos);

    $("categorias").replaceChildren(
      ...Object.entries(resumen.gastos_por_categoria).map(([nombre, valor]) =>
        fila(nombre, `${Math.round((valor / resumen.gastos) * 100)} %`, formato.format(valor))));

    $("movimientos").replaceChildren(
      ...lista.reverse().map((m) =>
        fila(m.nota || m.categoria, `${m.fecha} · ${m.categoria} · ${m.persona}`,
          (m.tipo === "gasto" ? "−" : "+") + formato.format(m.valor))));

    $("aviso").textContent = lista.length ? "" : "No hay movimientos en esta semana.";
    $("contenido").hidden = false;
  } catch (error) {
    if (actual !== pedido) return;
    $("aviso").textContent = `No se pudieron cargar los datos. ${error.message}`;
  }
}

$("semana").addEventListener("change", cargar);
cargar();
