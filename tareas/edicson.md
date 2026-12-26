# Tareas de Edicson: el lector de placas y las copias de seguridad

**Meta:** tomar una foto de un auto con el celular, confirmar la placa y saber qué documento revisar. Y que la familia nunca pierda sus datos.

## Lo que ya existe

- Un modelo que lee los seis caracteres. Se entrenó con placas dibujadas por computador y acierta 99 % **en esas**. Nadie lo ha medido con fotos reales.
- Un buscador de placas por color y forma. Falla en autos amarillos y blancos.
- Reglas que dicen si SOAT, técnico-mecánica y multas están al día con los datos que la persona escribe.
- Un servidor de finanzas en Docker que te sirve de ejemplo.

## Tareas

- [ ] **1. 🟢 Prueba el lector.** Sigue `verificador-placas/README.md` y léelo con 3 fotos de placas propias o con permiso.
  *Lista cuando:* cuentas en un *issue* qué acertó y qué no, sin escribir las placas ni subir las fotos.
- [ ] **2. 🟢 Entiende los contenedores.** Instala Docker Desktop, copia `.env.example` como `.env`, pon una clave y corre `docker compose up --build`.
  *Lista cuando:* explicas línea por línea `finanzas/Dockerfile` en el mismo *issue*.
- [ ] **3. 🟡 Decisión I-1** (abajo). Va primero porque la familia no puede registrar gastos reales sin esto.
- [ ] **4. 🟡 Construye las copias de seguridad.**
  *Lista cuando:* borras la base en tu computador, la recuperas desde una copia y dejas los pasos en `despliegue/README.md`.
- [ ] **5. 🟡 Mide con fotos reales.** Reúne 30 fotos propias o con permiso. No se suben al repositorio.
  *Lista cuando:* hay una tabla con el porcentaje leído bien y los errores más comunes.
- [ ] **6. 🔴 Decisión P-1** con esos resultados.
- [ ] **7. 🟡 Mete el lector en Docker.** Crea `verificador-placas/Dockerfile` y una ruta que reciba una foto y devuelva la placa, la confianza y los caracteres dudosos. La foto no se guarda.
  *Lista cuando:* `docker compose up` también enciende el lector.
- [ ] **8. 🟡 Decisión P-3** y construir la pantalla.
- [ ] **9. 🟡 Decisión P-2.**

## Decisiones

**I-1. ¿Cómo se respaldan los datos?** Con un programa que los exporta (`pg_dump`), con copias del servidor completo o ambas.
- Averigua: cuánto cuestan las copias de DigitalOcean, cada cuánto se hacen y dónde quedan si se daña el servidor.
- Cuidado con: una copia que nunca se ha probado recuperar. Tampoco sirve si vive en el mismo servidor.

**P-1. ¿Cómo se encuentra la placa en la foto?** Mejorar la búsqueda por color, entrenar un detector, usar uno ya entrenado o pedirle a la persona que encuadre la placa.
- Averigua: la **licencia** de cada modelo y conjunto de fotos. Algunas obligan a publicar todo tu código. Mira también cuánta memoria pide, porque corre en nuestro servidor.
- Cuidado con: resolver con IA algo que quizá resuelve un recuadro en la pantalla.

**P-2. ¿De dónde sale la información oficial?** El RUNT pide placa y documento del propietario, y usa captcha. No lo vamos a evadir.
- Averigua: si existe un proveedor autorizado, qué cobra, qué exige la Ley 1581 de 2012 sobre datos personales y desde qué año un vehículo debe hacer la revisión técnico-mecánica.
- Cuidado con: páginas que imitan al RUNT o al SIMIT y cobran por algo gratuito.

**P-3. ¿Qué se le dice a la persona cuando la lectura es dudosa?**
- Averigua: cómo muestran las dudas otras apps que leen documentos.
- Cuidado con: mostrar "95 %" y que se entienda como "el auto está en regla". Son cosas distintas.
