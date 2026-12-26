# Verificador de placas

Lee la placa en la foto de un auto y ayuda a verificar si sus documentos están en regla.

## Restricción principal

La consulta ciudadana del RUNT pide la placa **y el documento del propietario**. La foto sola no alcanza, y el portal usa captcha, que no se debe evadir.

## Primera versión

1. Leer la placa desde la foto y pedir confirmación a la persona
2. Validar el formato: `ABC123` en carros, `ABC12D` en motos
3. Pedir los datos que faltan y llevar a la persona al portal oficial para que ella haga la consulta

## Por decidir

- ¿Para quién es: vehículos propios o compra de usados?
- ¿Hay un proveedor autorizado con API para automatizar la consulta?
- ¿Cómo se cumple la Ley 1581 de 2012 de protección de datos personales?
