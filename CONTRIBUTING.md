# Cómo trabajamos

1. Actualiza tu copia: `git switch main && git pull`
2. Crea una rama por tarea: `git switch -c finanzas/registrar-gasto`
3. Haz commits pequeños que digan qué cambió: `finanzas: agrega categoría a los gastos`
4. Sube la rama: `git push -u origin finanzas/registrar-gasto`
5. Abre un Pull Request. Otra persona lo revisa antes de unirlo a `main`.

Nadie sube cambios directo a `main`.

## Lo que nunca se sube

- Claves o contraseñas. Van en variables de entorno o en un archivo `.env`, que Git ignora.
- Movimientos financieros reales. Para pruebas se usan datos inventados.
- Fotos de placas ni cédulas de personas reales.

Si una clave se sube por error, hay que revocarla y generar otra. Borrar el archivo no basta, porque queda en el historial.
