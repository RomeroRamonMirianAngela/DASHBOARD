# Cómo publicar el sitio en GitHub Pages

El sitio ya funciona en tu computadora: abre `index.html` con doble clic. Si no hay internet, usa las copias locales de las librerías que están en `assets/vendor/`.

Para compartirlo con un link (por ejemplo `https://TU-USUARIO.github.io/finanzas-u2/`), sigue estos pasos una sola vez.

## 1. Crea el repositorio en GitHub

1. Entra a <https://github.com/new>.
2. Nombre: `finanzas-u2` (o el que prefieras). Visibilidad: **Public**.
3. No marques "Add a README". Crea el repositorio.

## 2. Aparta el repositorio interno de la carpeta de códigos

La carpeta `BASE DE DATOS Y CÓDIGOS_…_U2` ya es un repositorio de Git propio (tiene su carpeta oculta `.git`). Si la dejas así, GitHub subirá esa carpeta vacía. Renómbrala temporalmente (no se borra nada):

```powershell
Rename-Item -LiteralPath "C:\Users\Lenovo\Documents\FINAL FINANZAS\ROMERO RAMÓN MIRIAN ANGELA UNIDAD II\BASE DE DATOS Y CÓDIGOS_ROMERO RAMON MIRIAN ANGELA_U2\.git" -NewName ".git_respaldo"
```

`.git_respaldo` ya está en el `.gitignore`, así que no se sube. Para devolverlo a como estaba, cambia `.git_respaldo` por `.git` con el mismo comando.

## 3. Sube los archivos

Abre PowerShell y ejecuta, uno por uno (cambia `TU-USUARIO` por tu usuario de GitHub):

```powershell
cd "C:\Users\Lenovo\Documents\FINAL FINANZAS"
```

```powershell
git init -b main
```

```powershell
git add .
```

```powershell
git commit -m "Sitio de la Unidad II de Finanzas I"
```

```powershell
git remote add origin https://github.com/TU-USUARIO/finanzas-u2.git
```

```powershell
git push -u origin main
```

Se suben unos 130 MB (sin el `.venv`). Puede tardar unos minutos.

## 4. Activa GitHub Pages

1. En el repositorio, ve a **Settings → Pages**.
2. En "Build and deployment", elige **Deploy from a branch**, rama `main`, carpeta `/ (root)`, y pulsa **Save**.
3. En uno o dos minutos aparece el link del sitio en esa misma página.

## Si cambias algo después

```powershell
cd "C:\Users\Lenovo\Documents\FINAL FINANZAS"; git add .; git commit -m "Actualización"; git push
```

## Qué hay en `assets/`

| Archivo | Para qué sirve |
|---|---|
| `data.js` | Datos de las 9 figuras, las 10 tablas, la lista de archivos y los códigos (sacados de tu carpeta y de `04_analisis.py`) |
| `thumbs.js` y `thumbs/` | Miniaturas de los PDF (artículo, beamer, pósters, traducciones y revisiones) |
| `vendor/` | Copias locales de Tailwind, GSAP, D3 y highlight.js para cuando no hay internet |
| `generar/` | Los dos scripts que crean `data.js` y las miniaturas |

## Si cambias los datos o agregas PDF

Vuelve a generar `data.js` con el entorno de tu proyecto (usa las mismas funciones de `04_analisis.py` y no escribe nada en `salidas/` ni en el log):

```powershell
& "C:\Users\Lenovo\Documents\FINAL FINANZAS\ROMERO RAMÓN MIRIAN ANGELA UNIDAD II\BASE DE DATOS Y CÓDIGOS_ROMERO RAMON MIRIAN ANGELA_U2\.venv\Scripts\python.exe" "C:\Users\Lenovo\Documents\FINAL FINANZAS\assets\generar\export_data.py" "C:\Users\Lenovo\Documents\FINAL FINANZAS"
```

Las miniaturas necesitan la librería PyMuPDF (`pip install pymupdf`):

```powershell
python "C:\Users\Lenovo\Documents\FINAL FINANZAS\assets\generar\thumbs.py" "C:\Users\Lenovo\Documents\FINAL FINANZAS"
```

Después sube `?v=2` a `?v=3` en las dos líneas de `index.html` que cargan `assets/data.js` y `assets/thumbs.js`, para que los navegadores no muestren la versión vieja.
