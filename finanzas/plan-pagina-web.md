# Plan de Desarrollo: Página Web de Gastos e Ingresos Semanales del Hogar

Este documento contiene la guía completa para diseñar y programar una página web sencilla, moderna y funcional que permita registrar y controlar cuánto entra y cuánto se gasta en la casa por semana y por categoría.

---

## 1. Objetivo del Proyecto
Crear una aplicación web que funcione directamente en el navegador (computador o celular) para:
* Registrar cada movimiento del hogar, gasto o ingreso (tipo, descripción, monto, categoría y fecha).
* **Agregar, corregir y borrar** movimientos.
* Ver en la semana el **total de ingresos**, el **total de gastos** y el **saldo** (ingresos menos gastos).
* Visualizar cuánto se gastó en cada categoría (ej. *Mercado*, *Servicios*, *Transporte*, *Aseo*, *Otros*).
* Guardar la información en el servidor, para que todos vean los mismos datos.

---

## 2. Tecnologías Recomendadas (Nivel Inicial / Intermedio)

Para empezar rápido y sin configuraciones complejas, la mejor combinación es:

| Tecnología | Función en el proyecto |
| :--- | :--- |
| **HTML5** | Estructura de la página (formulario, botones, tabla y tarjetas de resumen). |
| **CSS3** (o **Tailwind CSS**) | Diseño visual, colores, tipografía y adaptación a pantallas de celular (*responsive*). |
| **JavaScript (ES6+)** | Lógica para agregar, corregir y borrar movimientos, calcular totales por semana/categoría y actualizar la pantalla. |
| **API del proyecto** (`fetch`) | El servidor en Python valida, calcula y guarda en Postgres, compartido por todos. |

> **Nota:** La página vive en `finanzas/web/`. No guarda movimientos en el navegador ni repite las reglas de negocio (ver la decisión F-2).

---

## 3. Estructura de la Interfaz (Secciones de la Página)

1. **Encabezado (Header):**
   * Título de la app (ej. *Finanzas de la Casa*).
   * Selector de semana o filtro rápido (*Esta semana*, *Semana pasada*, *Todas*).
2. **Resumen Principal (Tarjetas / KPIs):**
   * **Saldo de la semana:** Número grande y claro (ingresos menos gastos).
   * **Total de ingresos** y **total de gastos** de la semana.
   * **Categoría con mayor gasto:** Ej. *Mercado ($180.000)*.
   * **Cantidad de registros:** Número de movimientos de la semana.
3. **Formulario de Registro:**
   * Selector de tipo: *Gasto* o *Ingreso*.
   * Campo de texto: *Descripción* (ej. "Verduras y frutas").
   * Campo numérico: *Monto* (ej. `45000`).
   * Lista desplegable: *Categoría* (las opciones cambian según el tipo).
   * Selector de fecha: *Fecha del movimiento* (por defecto, la fecha de hoy).
   * Botón: **Agregar movimiento** (al corregir cambia a **Guardar cambios**, con opción de *Cancelar*).
4. **Resumen por Categorías:**
   * Lista o barras de progreso mostrando cuánto se ha gastado en cada categoría y qué porcentaje representa del total de gastos de la semana.
5. **Tabla / Historial de Movimientos:**
   * Columnas: *Fecha*, *Tipo*, *Descripción*, *Categoría*, *Monto*, *Acciones (Corregir y Borrar)*.

---

## 4. Estructura de Datos (Objetos en JavaScript)

Cada movimiento se representará como un **objeto** dentro de un arreglo (`lista de movimientos`):

```javascript
// Ejemplo de un movimiento como objeto (datos inventados)
const movimiento = {
  id: 1703563080000,          // Identificador único (puedes usar Date.now())
  tipo: "gasto",              // "gasto" o "ingreso"
  descripcion: "Compra de mercado",
  monto: 120000,              // En COP, siempre positivo
  categoria: "Mercado",
  fecha: "2026-12-25"         // Formato YYYY-MM-DD
};

// Lista de todos los movimientos
let movimientos = [movimiento];
```

### Categorías sugeridas para gastos
* `Mercado` (comida, bebidas, despensa)
* `Servicios` (luz, agua, gas, internet)
* `Transporte` (pasajes, gasolina, apps)
* `Aseo` (productos de limpieza, cuidado del hogar)
* `Otros` (salidas, imprevistos, antojos)

### Categorías sugeridas para ingresos
* `Salario`
* `Ventas`
* `Otros ingresos`

---

## 5. Flujo de Funcionamiento (Lógica)

| Acción | Ruta |
| :--- | :--- |
| Ver la lista de la semana | `GET /api/movimientos?desde=…&hasta=…` |
| Ver totales, saldo y categorías | `GET /api/resumen?desde=…&hasta=…` |
| Agregar desde el formulario | `POST /api/movimientos` |
| Agregar con una frase | `POST /api/frases` |
| Corregir | `PUT /api/movimientos/{id}` |
| Borrar (pidiendo confirmación) | `DELETE /api/movimientos/{id}` |

La semana va de lunes a domingo. Después de agregar, corregir o borrar, la página vuelve a pedir los datos. Si algo está mal, muestra el mensaje del servidor.

---

## 6. Hoja de Ruta (Paso a Paso)

- [ ] **Paso 1:** Crear el archivo `index.html` con el formulario y la tabla básica.
- [ ] **Paso 2:** Aplicar estilos con CSS para que se vea limpio en computador y celular.
- [ ] **Paso 3:** Programar en JavaScript la captura de datos del formulario y mostrarlos en la tabla.
- [ ] **Paso 4:** Mostrar por semana los **ingresos**, los **gastos**, el **saldo** y el total por categoría que calcula el servidor.
- [ ] **Paso 5:** Conectar la página con las rutas del servidor.
- [ ] **Paso 6:** Agregar los botones de *Corregir* y *Borrar*, y un filtro por categoría o semana.
- [ ] **Paso 7 (Opcional):** Agregar un botón para **exportar a CSV** (para abrir en Excel) o una gráfica con *Chart.js*.
