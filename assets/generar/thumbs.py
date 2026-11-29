"""Genera miniaturas JPG de la primera pagina (y algunas diapositivas) de los PDF."""
import json
import sys
from pathlib import Path

import fitz

RAIZ = Path(sys.argv[1])
UNIDAD = RAIZ / "ROMERO RAMÓN MIRIAN ANGELA UNIDAD II"
DEST = RAIZ / "assets" / "thumbs"
DEST.mkdir(parents=True, exist_ok=True)
mapa = {}


def render(pdf: Path, pagina: int, nombre: str, ancho: int) -> str:
    with fitz.open(pdf) as doc:
        if pagina >= doc.page_count:
            return ""
        pg = doc[pagina]
        zoom = ancho / pg.rect.width
        pix = pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        destino = DEST / f"{nombre}.jpg"
        pix.save(destino, jpg_quality=78)
        return f"assets/thumbs/{destino.name}"


titulos = {}
pdfs = [p for p in sorted(UNIDAD.rglob("*.pdf")) if not ({"salidas", ".venv", ".git"} & set(p.parts))]
for i, pdf in enumerate(pdfs):
    rel = pdf.relative_to(RAIZ).as_posix()
    ancho = 900 if (pdf.parent.name.startswith("PRODUCTO") and pdf.suffix == ".pdf") else 420
    mapa[rel] = render(pdf, 0, f"t{i:03d}", ancho)
    with fitz.open(pdf) as doc:
        bloques = doc[0].get_text("dict")["blocks"]
    spans = [(s["size"], s["text"].strip()) for b in bloques for l in b.get("lines", []) for s in l["spans"]
             if s["text"].strip()]
    if spans:
        mayor = max(sz for sz, _ in spans)
        titulos[rel] = " ".join(t for sz, t in spans if sz >= mayor - 0.6)[:220]

# Diapositivas extra del beamer y paginas del articulo para el hero/carrusel
beamer = next(p for p in UNIDAD.glob("PRODUCTO*/*.pdf") if "BEAMER" in p.name)
articulo = next(p for p in UNIDAD.glob("PRODUCTO*/*.pdf") if "ARTICULO" in p.name)
extra = {"beamer": [], "articulo": []}
with fitz.open(beamer) as d:
    nb = d.page_count
with fitz.open(articulo) as d:
    na = d.page_count
for k in range(min(nb, 12)):
    extra["beamer"].append(render(beamer, k, f"beamer_{k:02d}", 900))
for k in range(min(na, 6)):
    extra["articulo"].append(render(articulo, k, f"articulo_{k:02d}", 700))

(RAIZ / "assets" / "thumbs.js").write_text(
    "window.THUMBS = " + json.dumps({"pdf": mapa, "titulos": titulos, "extra": extra, "paginas": {"beamer": nb, "articulo": na}},
                                    ensure_ascii=False) + ";\n", encoding="utf-8")
print("pdfs", len(mapa), "beamer pages", nb, "articulo pages", na)
