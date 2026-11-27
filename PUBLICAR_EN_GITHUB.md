# Sitio publicado

**Dirección:** <https://romeroramonmirianangela.github.io/DASHBOARD/>
**Repositorio:** <https://github.com/RomeroRamonMirianAngela/DASHBOARD>

También puedes abrir `index.html` con doble clic en esta carpeta. Si no hay internet, el sitio usa las copias locales de las librerías que están en `assets/vendor/`.

## Cómo está armado

- Esta carpeta (`FINAL FINANZAS`) es el original y aquí haces tus cambios.
- `C:\Users\Lenovo\Documents\DASHBOARD-publicar` es una copia que sí está conectada al repo DASHBOARD. No incluye el `.venv` ni el `.git` de tu repo de códigos, así que ese repo sigue funcionando igual que antes.
- Tu repo de códigos ignora `datos_crudos/`, `datos_procesados/`, `salidas/` y `log_ejecucion.txt`, pero en el sitio sí se publican para que todos los enlaces funcionen.

## Si cambias algo después

Ejecuta este comando en PowerShell. Copia los cambios a `DASHBOARD-publicar`, los sube y GitHub actualiza el sitio en 1-2 minutos:

```powershell
& "C:\Users\Lenovo\Documents\FINAL FINANZAS\publicar.ps1"
```

Necesita tener la sesión de GitHub abierta. Si algún día te pide iniciar sesión de nuevo:

```powershell
& 'C:\Program Files\GitHub CLI\gh.exe' auth login --hostname github.com --git-protocol https --web
```

## Qué hay en `assets/`

| Archivo | Para qué sirve |
|---|---|
| `data.js` | Datos de las 9 figuras, las 10 tablas, la lista de archivos y los códigos (sacados de tu carpeta y de `04_analisis.py`) |
| `thumbs.js` y `thumbs/` | Miniaturas de los PDF (artículo, beamer, pósters, traducciones y revisiones) |
| `vendor/` | Copias locales de Tailwind, GSAP, D3 y highlight.js para cuando no hay internet |
| `generar/` | Los dos scripts que crean `data.js` y las miniaturas |

`.nojekyll` y `.gitattributes` hacen que GitHub publique los archivos tal cual (incluidos los que empiezan con punto). No los borres.

## Si cambias los datos o agregas PDF

Vuelve a generar `data.js` con el entorno de tu proyecto. Usa las mismas funciones de `04_analisis.py` y no escribe nada en `salidas/` ni en el log:

```powershell
& "C:\Users\Lenovo\Documents\FINAL FINANZAS\ROMERO RAMÓN MIRIAN ANGELA UNIDAD II\BASE DE DATOS Y CÓDIGOS_ROMERO RAMON MIRIAN ANGELA_U2\.venv\Scripts\python.exe" "C:\Users\Lenovo\Documents\FINAL FINANZAS\assets\generar\export_data.py" "C:\Users\Lenovo\Documents\FINAL FINANZAS"
```

Las miniaturas necesitan la librería PyMuPDF (`pip install pymupdf`):

```powershell
python "C:\Users\Lenovo\Documents\FINAL FINANZAS\assets\generar\thumbs.py" "C:\Users\Lenovo\Documents\FINAL FINANZAS"
```

Después sube `?v=2` a `?v=3` en las dos líneas de `index.html` que cargan `assets/data.js` y `assets/thumbs.js`, para que los navegadores no muestren la versión vieja, y ejecuta `publicar.ps1`.
