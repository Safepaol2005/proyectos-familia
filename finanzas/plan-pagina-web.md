# Plan de Desarrollo: Página Web de Gastos Semanales del Hogar

Este documento contiene la guía completa para diseñar y programar una página web sencilla, moderna y funcional que permita registrar y controlar cuánto se gasta en la casa por semana y por categoría.

---

## 1. Objetivo del Proyecto
Crear una aplicación web que funcione directamente en el navegador (computador o celular) para:
* Registrar cada gasto del hogar (descripción, monto, categoría y fecha).
* Ver el **total gastado en la semana**.
* Visualizar cuánto se gastó en cada categoría (ej. *Mercado*, *Servicios*, *Transporte*, *Aseo*, *Otros*).
* Guardar la información automáticamente para que no se pierda al cerrar la página.

---

## 2. Tecnologías Recomendadas (Nivel Inicial / Intermedio)

Para empezar rápido y sin configuraciones complejas, la mejor combinación es:

| Tecnología | Función en el proyecto |
| :--- | :--- |
| **HTML5** | Estructura de la página (formulario, botones, tabla y tarjetas de resumen). |
| **CSS3** (o **Tailwind CSS**) | Diseño visual, colores, tipografía y adaptación a pantallas de celular (*responsive*). |
| **JavaScript (ES6+)** | Lógica para agregar gastos, calcular totales por semana/categoría y actualizar la pantalla. |
| **localStorage** | Base de datos local del navegador para guardar los gastos sin necesidad de un servidor. |

> **Nota:** Puedes mantener todo en un solo archivo `index.html` al inicio, o separarlo en `index.html`, `styles.css` y `app.js` cuando el proyecto crezca.

---

## 3. Estructura de la Interfaz (Secciones de la Página)

1. **Encabezado (Header):**
   * Título de la app (ej. *Gastos de la Casa*).
   * Selector de semana o filtro rápido (*Esta semana*, *Semana pasada*, *Todas*).
2. **Resumen Principal (Tarjetas / KPIs):**
   * **Total gastado en la semana:** Número grande y claro.
   * **Categoría con mayor gasto:** Ej. *Mercado ($180.000)*.
   * **Cantidad de registros:** Número de compras realizadas.
3. **Formulario de Registro:**
   * Campo de texto: *Descripción* (ej. "Verduras y frutas").
   * Campo numérico: *Monto* (ej. `45000`).
   * Lista desplegable: *Categoría* (*Mercado*, *Servicios*, *Transporte*, *Aseo*, *Otros*).
   * Selector de fecha: *Fecha del gasto* (por defecto, la fecha de hoy).
   * Botón: **Agregar gasto**.
4. **Resumen por Categorías:**
   * Lista o barras de progreso mostrando cuánto se ha gastado en cada categoría y qué porcentaje representa del total semanal.
5. **Tabla / Historial de Gastos:**
   * Columnas: *Fecha*, *Descripción*, *Categoría*, *Monto*, *Acción (Eliminar)*.

---

## 4. Estructura de Datos (Objetos en JavaScript)

Cada gasto se representará como un **objeto** dentro de un arreglo (`lista de gastos`):

```javascript
// Ejemplo de un gasto como objeto
const gasto = {
  id: 1703563080000,          // Identificador único (puedes usar Date.now())
  descripcion: "Compra de mercado",
  monto: 120000,
  categoria: "Mercado",
  fecha: "2026-12-25"         // Formato YYYY-MM-DD
};

// Lista de todos los gastos
let gastos = [gasto];
```

### Categorías sugeridas
* `Mercado` (comida, bebidas, despensa)
* `Servicios` (luz, agua, gas, internet)
* `Transporte` (pasajes, gasolina, apps)
* `Aseo` (productos de limpieza, cuidado del hogar)
* `Otros` (salidas, imprevistos, antojos)

---

## 5. Flujo de Funcionamiento (Lógica)

1. **Al cargar la página:**
   * Leer los datos guardados en `localStorage`.
   * Si no hay datos, iniciar con un arreglo vacío `[]`.
   * Dibujar las tarjetas, el resumen por categoría y la tabla.
2. **Al enviar el formulario ("Agregar gasto"):**
   * Validar que la descripción no esté vacía y que el monto sea mayor a `0`.
   * Crear un nuevo objeto `gasto` y agregarlo al arreglo `gastos`.
   * Guardar el arreglo actualizado en `localStorage`.
   * Volver a calcular los totales y actualizar la interfaz.
3. **Al eliminar un gasto:**
   * Filtrar el arreglo `gastos` quitando el elemento con ese `id`.
   * Actualizar `localStorage` y refrescar la pantalla.

---

## 6. Hoja de Ruta (Paso a Paso)

- [ ] **Paso 1:** Crear el archivo `index.html` con el formulario y la tabla básica.
- [ ] **Paso 2:** Aplicar estilos con CSS para que se vea limpio en computador y celular.
- [ ] **Paso 3:** Programar en JavaScript la captura de datos del formulario y mostrarlos en la tabla.
- [ ] **Paso 4:** Añadir la función de cálculo del **total semanal** y el **total por categoría**.
- [ ] **Paso 5:** Integrar `localStorage` para que los gastos no se borren al recargar la página.
- [ ] **Paso 6:** Agregar botón de *Eliminar* y un filtro por categoría o semana.
- [ ] **Paso 7 (Opcional):** Agregar un botón para **exportar a CSV** (para abrir en Excel) o una gráfica con *Chart.js*.