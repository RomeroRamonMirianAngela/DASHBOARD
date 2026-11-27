"""Exporta los datos de las 9 figuras, tablas, archivos y codigos a assets/data.js.

Usa las funciones del propio 04_analisis.py (sin escribir en salidas/ ni en el log).
"""
import csv
import importlib.util
import json
import math
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.nonparametric.smoothers_lowess import lowess

RAIZ_SITIO = Path(sys.argv[1])                     # FINAL FINANZAS
UNIDAD = RAIZ_SITIO / "ROMERO RAMÓN MIRIAN ANGELA UNIDAD II"
BASE = UNIDAD / "BASE DE DATOS Y CÓDIGOS_ROMERO RAMON MIRIAN ANGELA_U2"
SALIDA = RAIZ_SITIO / "assets" / "data.js"

spec = importlib.util.spec_from_file_location("analisis", BASE / "codigo" / "04_analisis.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
A.avisar = lambda texto: None                      # no tocar log_ejecucion.txt

Y = A.Y


def r(v, d=4):
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return v
    return None if not math.isfinite(f) else round(f, d)


def lista(a, d=4):
    return [r(v, d) for v in np.asarray(a, dtype=float)]


df = A.cargar_base()
res = A.estimar_costo(df)
roe = A.estimar_roe(df)
fechas = sorted(df["fecha"].unique())
etiq_fecha = [pd.Timestamp(f).strftime("%Y-%m") for f in fechas]
out = {}

# ---------------- KPIs
out["kpi"] = {
    "filas": int(len(pd.read_csv(A.DATOS, encoding="utf-8-sig"))),
    "bancos": int(pd.read_csv(A.DATOS, encoding="utf-8-sig")["banco_id"].nunique()),
    "meses": int(df["fecha"].nunique()),
}

# ---------------- Figura 1
g = df.groupby("fecha")[["depositos", "adeudados", "deuda_subordinada"]].sum()
s = 100 * g.div(g.sum(axis=1), axis=0)
b = df.groupby("banco_id")[["part_depositos", "part_adeudados", "part_subordinada"]].mean().sort_values("part_depositos")
out["f1"] = {
    "fechas": [pd.Timestamp(f).strftime("%Y-%m") for f in s.index],
    "dep": lista(s["depositos"], 4), "ade": lista(s["adeudados"], 4), "sub": lista(s["deuda_subordinada"], 4),
    "bancos": [{"b": i, "dep": r(f.part_depositos, 2), "ade": r(f.part_adeudados, 2), "sub": r(f.part_subordinada, 2)}
               for i, f in b.iloc[::-1].iterrows()],
}

# ---------------- Figura 2
g = df.groupby("fecha").agg(media=(Y, "mean"), p25=(Y, lambda x: x.quantile(.25)),
                            p75=(Y, lambda x: x.quantile(.75)), tipmn=("tipmn_ma12", "first"),
                            tipmex=("tipmex_ma12", "first"), tipmn_m=("tipmn_bcrp", "first"))
pico = g["media"].idxmax()
valle = g.loc["2020":"2023", "media"].idxmin()
out["f2"] = {
    "fechas": [pd.Timestamp(f).strftime("%Y-%m") for f in g.index],
    "media": lista(g["media"], 5), "p25": lista(g["p25"], 4), "p75": lista(g["p75"], 4),
    "tipmn": lista(g["tipmn"], 5), "tipmex": lista(g["tipmex"], 5), "tipmn_m": lista(g["tipmn_m"], 4),
    "pico": [pd.Timestamp(pico).strftime("%Y-%m"), r(g.loc[pico, "media"], 2)],
    "valle": [pd.Timestamp(valle).strftime("%Y-%m"), r(g.loc[valle, "media"], 2)],
    "corr": r(g[["media", "tipmn"]].dropna().corr().iloc[0, 1], 5),
    "tramos": [["2020-03", "2021-07", "Pandemia: tasa de referencia en mínimo histórico"],
               ["2021-08", "2023-01", "Subidas de la tasa de referencia"],
               ["2023-09", "2025-12", "Recortes de la tasa de referencia"]],
}

# ---------------- Figura 3 (cajas por banco)
orden = df.groupby("banco_id")[Y].median().sort_values(ascending=False).index
cajas = []
for bk in orden:
    x = df.loc[df["banco_id"] == bk, Y].dropna().to_numpy()
    q1, med, q3 = np.percentile(x, [25, 50, 75])
    iqr = q3 - q1
    lo = x[x >= q1 - 1.5 * iqr].min()
    hi = x[x <= q3 + 1.5 * iqr].max()
    cajas.append({"b": bk, "grande": bk in A.BANCOS_GRANDES, "q1": r(q1, 5), "med": r(med, 5), "q3": r(q3, 5),
                  "lo": r(lo, 3), "hi": r(hi, 3), "v": lista(x, 2)})
out["f3"] = {"cajas": cajas, "mediana": r(df[Y].median(), 5)}

# ---------------- Figura 4 (mapa de calor)
t = df.pivot_table(index="banco_id", columns="anio", values=Y, aggfunc="mean")
t = t.loc[t.mean(axis=1).sort_values().index]
prom = df.groupby("anio")[Y].mean()
out["f4"] = {"anios": [int(c) for c in t.columns], "bancos": list(t.index),
             "v": [[r(v, 4) for v in fila] for fila in t.values],
             "prom": [r(prom[c], 5) for c in t.columns]}

# ---------------- Figura 5 (correlaciones)
v = [Y, "roe"] + A.X
d = df[v].dropna()
c = d.corr()
celdas = []
for i in range(len(v)):
    for j in range(i + 1):
        p = 0.0 if i == j else stats.pearsonr(d[v[i]], d[v[j]])[1]
        celdas.append([i, j, r(c.iloc[i, j], 5), "" if i == j else A.estrellas(p)])
out["f5"] = {"vars": [A.CORTAS[x] for x in v], "celdas": celdas, "n": int(len(d))}

# ---------------- Figura 6 (regresion parcial, modelo 3)
r3 = res["m3"]
dd = r3["datos"]
tcrit = stats.t.ppf(.975, r3["gl"])
paneles = []
for var in r3["xs"]:
    otras = [z for z in r3["xs"] if z != var]
    Z = sm.add_constant(dd[otras])
    ey = sm.OLS(dd["d_" + Y], Z).fit().resid
    ex = sm.OLS(dd[var], Z).fit().resid
    paneles.append({"t": "Δ " + A.CORTAS[var[2:]], "x": lista(ex, 4), "y": lista(ey, 4),
                    "b": r(r3["modelo"].params[var], 4), "ee": r(r3["ee"][var], 4), "p": r(r3["p"][var], 4),
                    "est": A.estrellas(r3["p"][var])})
out["f6"] = {"paneles": paneles, "anios": [int(a) for a in dd["anio"]], "t": r(tcrit, 4),
             "bancos": list(dd["banco_id"])}

# ---------------- Figura 7 (comparacion de modelos)
comp = []
for k in ("m1", "m2", "m3"):
    rr = res[k]
    nombres = [("d_" + x) if k == "m3" else x for x in A.X]
    tc = stats.t.ppf(.975, rr["gl"])
    filas = []
    for nm in nombres:
        bb, ee, pp = rr["modelo"].params[nm], rr["ee"][nm], rr["p"][nm]
        filas.append([r(bb, 4), r(bb - tc * ee, 4), r(bb + tc * ee, 4), r(pp, 4)])
    comp.append({"k": k, "nombre": A.MODELOS[k], "f": filas})
out["f7"] = {"vars": [A.etiqueta(x) for x in A.X], "modelos": comp}

# ---------------- Figura 8 (costo y ROE)
a = roe["datos"]
controles = " + ".join([cc for cc in A.X_ROE if cc != Y] + ["C(banco_id)"])
xd = smf.ols(f"{Y} ~ {controles}", data=a).fit().resid
yd = smf.ols(f"roe ~ {controles}", data=a).fit().resid
lim = np.percentile(yd, [1, 99])
margen = (lim[1] - lim[0]) * .15
g = df.groupby("fecha").agg(costo=(Y, "mean"), roe=("roe", "median"))
out["f8"] = {
    "x": lista(xd, 4), "y": lista(yd, 4), "grande": [bool(z) for z in a["banco_id"].isin(A.BANCOS_GRANDES)],
    "b": r(roe["modelo"].params[Y], 5), "ee": r(roe["ee"][Y], 5), "p": r(roe["p"][Y], 4),
    "t": r(stats.t.ppf(.975, roe["gl"]), 4), "ylim": [r(lim[0] - margen, 2), r(lim[1] + margen, 2)],
    "fechas": [pd.Timestamp(f).strftime("%Y-%m") for f in g.index],
    "costo": lista(g["costo"], 5), "roe": lista(g["roe"], 4),
}

# ---------------- Figura 9 (residuos)
e = np.asarray(r3["modelo"].resid)
aj = np.asarray(r3["modelo"].fittedvalues)
q = r3["prueba"]
dens, bordes = np.histogram(e, bins=18, density=True)
xs = np.linspace(e.min() * 1.1, e.max() * 1.1, 160)
(osm, osr), (pend, inter, _) = stats.probplot(e, dist="norm")
n = len(e)
pr = (np.arange(1, n + 1) - .5) / n
se = pend * np.sqrt(pr * (1 - pr) / n) / stats.norm.pdf(stats.norm.ppf(pr))
linea = pend * np.asarray(osm) + inter
suave = lowess(e, aj, frac=.6)
rho, _, _, _, z = A.ar1_residuos(dd, e, "banco_id", "anio")
out["f9"] = {
    "hist": {"d": lista(dens, 4), "bordes": lista(bordes, 4), "xs": lista(xs, 4),
             "normal": lista(stats.norm.pdf(xs, e.mean(), e.std(ddof=1)), 4),
             "kde": lista(stats.gaussian_kde(e)(xs), 4)},
    "qq": {"x": lista(osm, 4), "y": lista(osr, 4), "linea": lista(linea, 4),
           "lo": lista(linea - 1.96 * se, 4), "hi": lista(linea + 1.96 * se, 4)},
    "ra": {"x": lista(aj, 4), "y": lista(e, 4), "sx": lista(suave[:, 0], 4), "sy": lista(suave[:, 1], 4)},
    "ar": {"x": lista(z["e1"], 4), "y": lista(z["e"], 4), "rho": r(rho, 4)},
    "jb": [r(q["Jarque-Bera"], 2), r(q["Jarque-Bera p"], 3)],
    "bp": [r(q["Breusch-Pagan (LM)"], 2), r(q["Breusch-Pagan p"], 3)],
    "ar1": [r(q["AR(1) residuos (rho)"], 3), r(q["AR(1) p"], 3)],
    "cd": [r(q["CD de Pesaran"], 2), r(q["CD p"], 3)],
}

# ---------------- Tablas (CSV de salidas/)
tablas = []
for f in sorted((BASE / "salidas").glob("tabla*.csv"), key=lambda p: int(p.stem.split("_")[0][5:])):
    with f.open(encoding="utf-8-sig", newline="") as fh:
        filas = list(csv.reader(fh))
    tablas.append({"archivo": f.stem, "filas": filas})
out["tablas"] = tablas

# ---------------- Manifiesto de archivos
EXCLUIR = {".venv", ".git", "__pycache__"}
archivos = []
for p in sorted(UNIDAD.rglob("*")):
    rel = p.relative_to(RAIZ_SITIO)
    if p.is_dir() or any(parte in EXCLUIR for parte in rel.parts):
        continue
    archivos.append([rel.as_posix(), p.stat().st_size])
out["archivos"] = archivos

# ---------------- Contenido de los ZIP de Desarrollo
zips = {}
for p in sorted((UNIDAD / "DESARROLLO ROMERO RAMÓN MIRIAN_U2").rglob("*.zip")):
    try:
        with zipfile.ZipFile(p) as zf:
            zips[p.relative_to(RAIZ_SITIO).as_posix()] = [i.filename for i in zf.infolist() if not i.is_dir()][:60]
    except zipfile.BadZipFile:
        zips[p.relative_to(RAIZ_SITIO).as_posix()] = []
out["zips"] = zips

# ---------------- Codigos y documentos de texto
codigos = {}
for nombre in ["codigo/01_extraccion_api.py", "codigo/02_scraping_web.py", "codigo/03_limpieza_datos.py",
               "codigo/04_analisis.py", "README.md", "diccionario_variables.md", "incidencias_fuente.md",
               "requirements.txt"]:
    codigos[nombre] = (BASE / nombre).read_text(encoding="utf-8")
out["codigos"] = codigos

SALIDA.parent.mkdir(parents=True, exist_ok=True)
SALIDA.write_text("window.DATA = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n",
                  encoding="utf-8")
print("OK", SALIDA, round(SALIDA.stat().st_size / 1024), "KB")
print("kpi", out["kpi"], "| archivos", len(archivos), "| zips", len(zips))
print("f3 bancos", len(cajas), "| f6 n", len(dd), "| f8 n", len(xd), "| f9 n", n)
print("hip check: b adeudados", out["f6"]["paneles"][1]["b"], "roe b", out["f8"]["b"])
