# Exportando desde Rayforge

## Exportar archivos RD de Ruida

Selecciona una máquina Ruida RPA y después **Archivo → Export Ruida RD (Experimental)...**. El
archivo utiliza la configuración de la máquina seleccionada; no se conecta al controlador ni envía
el archivo.

La exportación es experimental y no se ha verificado con un controlador. Comprueba el trabajo y la
configuración de la máquina y sigue las instrucciones de seguridad del fabricante. La exportación no
soluciona el error «XY Frame over size».

## Subir archivos RD de Ruida (experimental)

Conecta una máquina Ruida RPA mediante UDP directo y desconecta las demás máquinas Ruida. Elige
**Machine → Upload Ruida RD (Experimental)...**, selecciona un archivo `.rd` local e introduce un
nombre de controlador no utilizado de 1 a 9 caracteres ASCII imprimibles. Comprueba la máquina y la
dirección IP, que el controlador esté inactivo y que existan las protecciones indicadas por el
fabricante para movimiento y emisión.

Para desconectar cada otra máquina, selecciónala y elige **Machine → Disconnect Ruida...** solo
cuando esté inactiva. Para volver a conectarla, selecciónala y elige **Machine → Reconnect Ruida**.

La función no se ha verificado en un controlador. Aunque no envía una orden de inicio, la máquina
podría arrancar inesperadamente o sobrescribir un archivo. Una subida iniciada no puede cancelarse
de forma segura y no corrige errores de tamaño del marco. Revisa el controlador antes del inicio
manual.

Tras una subida interrumpida o incierta, Rayforge bloquea las conexiones Ruida. Asegura el láser y
revisa el controlador, los trabajos en cola y los archivos. Solo cuando esté seguro e inactivo,
elige **Machine → Recover Ruida Upload...** y confirma. Si no puede desconectarse una sesión,
reinicia Rayforge. El bloqueo solo afecta a procesos Rayforge con el mismo directorio de
configuración, no a otros programas.

Este entorno de desarrollo requiere la copia modificada de `ruida-pa` instalada en Rayforge. Las
versiones empaquetadas aún no incluyen la implementación de subida.

Rayforge soporta varias opciones de exportación para diferentes propósitos:

- **Código G** - Salida de control de máquina para ejecutar trabajos
- **HPGL** - Salida vectorial para trazadores de pluma y cortadoras de arrastre
- **Exportar Objeto** - Exportar piezas individuales a formatos vectoriales
- **Exportar Documento** - Exportar todas las piezas como un solo archivo

---

## Exportando Objetos

Puedes exportar cualquier pieza a formatos vectoriales para usar en software de diseño, aplicaciones
CAD, o para archivar.

### Cómo Exportar

1. **Selecciona una pieza** en el lienzo
2. **Elige Objeto → Exportar Objeto...** (o clic derecho → Exportar Objeto...)
3. **Selecciona formato** y ubicación de guardado

### Formatos Disponibles

| Formato | Extensión | Descripción                                                                                                                  |
| ------- | --------- | ---------------------------------------------------------------------------------------------------------------------------- |
| **RFS** | `.rfs`    | Formato de bosquejo paramétrico nativo de Rayforge. Preserva todas las restricciones y puede reimportarse para edición.      |
| **SVG** | `.svg`    | Gráficos Vectoriales Escalables. Ampliamente compatible con software de diseño como Inkscape, Illustrator y navegadores web. |
| **DXF** | `.dxf`    | Formato de Intercambio de Dibujos. Compatible con la mayoría de aplicaciones CAD como AutoCAD, FreeCAD y LibreCAD.           |
| **CDR** | `.cdr`    | Dibujo de CorelDRAW. Se abre en CorelDRAW y otros editores vectoriales.                                                      |

### Notas de Exportación

- **SVG, DXF y CDR** exportan la geometría resuelta (no restricciones paramétricas)
- Las exportaciones usan **unidades de milímetros**
- La geometría se escala a dimensiones reales (espacio del mundo)
- Múltiples subtrayectorias (formas desconectadas) se preservan como elementos separados

### Casos de Uso

**Compartiendo diseños:**

- Exporta a SVG para compartir con usuarios de Inkscape
- Exporta a DXF para usuarios de software CAD

**Edición posterior:**

- Exporta a SVG/DXF/CDR, edita en software externo, reimporta

**Archivando:**

- Usa RFS para diseños basados en bosquejo para preservar editabilidad
- Usa SVG/DXF/CDR para almacenamiento a largo plazo o usuarios sin Rayforge

---

## Exportando Documentos

Puedes exportar todas las piezas en un documento a un solo archivo vectorial. Esto es útil para
compartir proyectos completos o crear respaldos en formatos estándar.

### Cómo Exportar

1. **Elige Archivo → Exportar Documento...**
2. **Selecciona formato** (SVG, DXF o CDR)
3. **Elige ubicación de guardado**

### Formatos Disponibles

| Formato | Extensión | Descripción                                                                                                                  |
| ------- | --------- | ---------------------------------------------------------------------------------------------------------------------------- |
| **SVG** | `.svg`    | Gráficos Vectoriales Escalables. Ampliamente compatible con software de diseño como Inkscape, Illustrator y navegadores web. |
| **DXF** | `.dxf`    | Formato de Intercambio de Dibujos. Compatible con la mayoría de aplicaciones CAD como AutoCAD, FreeCAD y LibreCAD.           |
| **CDR** | `.cdr`    | Dibujo de CorelDRAW. Se abre en CorelDRAW y otros editores vectoriales.                                                      |

### Notas de Exportación

- Todas las piezas de todos los flujos de trabajo se combinan en un solo archivo
- Las posiciones de las piezas se preservan
- Las piezas vacías se omiten
- El cuadro delimitador abarca toda la geometría
- **CDR** escribe un dibujo de CorelDRAW (versión 12) con la geometría como curvas en una capa y un
  contorno negro fino

### Casos de Uso

- **Compartir proyecto**: Exporta proyecto completo para colaboración
- **Respaldo**: Crea un archivo visual de tu trabajo
- **Edición posterior**: Lleva todo el diseño a Inkscape o software CAD

---

## Exportando Código G

El código G generado contiene todo exactamente como se enviaría a la máquina. El formato exacto,
comandos, precisión numérica, etc. dependen de los ajustes de la máquina actualmente seleccionada y
su dialecto de código G.

---

### Métodos de Exportación

### Método 1: Menú Archivo

**Archivo Exportar Código G** (Ctrl+E)

- Abre diálogo de guardar archivo
- Elige ubicación y nombre de archivo
- Código G generado y guardado

### Método 2: Línea de Comandos

```bash
# Exportar desde línea de comandos (si es compatible)
rayforge --export output.gcode input.svg
```

---

### Salida de Código G

El código G generado contiene todo exactamente como se enviaría a la máquina. El formato exacto,
comandos, precisión numérica, etc. dependen de los ajustes de la máquina actualmente seleccionada y
su dialecto de código G.

---

## Exportando HPGL

Para trazadores de pluma y cortadoras de arrastre que aceptan HPGL, selecciona un controlador de
máquina **HPGL plotter/cutter**, luego usa **Archivo → Exportar Código G...** (Ctrl+E). El diálogo
de guardado usa `.hpgl` por defecto y también acepta `.plt` y `.hgl`.

Rayforge emite HPGL vectorial con movimientos absolutos `PA`, estado de pluma modal `PU`/`PD`,
selección de herramienta/pluma y comandos opcionales de fuerza/velocidad. La fuerza se configura por
herramienta en los ajustes del driver HPGL. La velocidad de corte de cada paso se asigna a HPGL `VS`
usando la velocidad máxima de corte de la máquina y el ajuste Maximum VS del driver; la velocidad de
desplazamiento no se controla por separado. La calibración predeterminada (velocidad máxima de corte
1000 mm/min, Maximum VS 10) emite `VS5` para un paso de 500 mm/min.

- Herramienta 0: pluma 1, `FS250`
- Herramienta 1: pluma 2, `FS350`

Solo se admiten trabajos vectoriales; las operaciones de rasterizado/scanline se rechazan con un
error. Rayforge no escribe directamente en `/dev/usb/lp0` ni en otros nodos de dispositivo y no
implementa limitación de velocidad. Envía el archivo exportado con el flujo de trabajo normal con
control de flujo de tu cortadora, por ejemplo:

```bash
pv -L 1k job.hpgl | sudo tee /dev/usb/lp0 > /dev/null
```

---

## Páginas Relacionadas

- [Importando Archivos](importing) - Obteniendo diseños en Rayforge
- [Formatos Soportados](formats) - Detalles de formatos de archivo
- [Dialectos de Código G](../reference/gcode-dialects.md) - Diferencias de dialectos
- [Hooks y Macros](../machine/hooks-macros.md) - Personalizando la salida
- [Vista Previa 3D](../ui/3d-preview.md) - Previsualizar antes de exportar
