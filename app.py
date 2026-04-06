# =========================================================
# SISTEMA DE PROCESAMIENTO DE MARCACIONES
# =========================================================
# Archivo principal
# Genera: df_diario · df_semanal · df_mensual · df_usuarios
# =========================================================
# ÍNDICE
#   [A] IMPORTS
#   [B] CONFIGURACIÓN DE PÁGINA
#   [C] VISUAL — Fondo, estrellas, galaxias, CSS global
#   [D] CONSTANTES Y FUNCIONES AUXILIARES
#   [E] PROCESAMIENTO DE DATOS  (@st.cache_data)
#   [F] CARGA DE DATOS
#   [G] SIDEBAR — Filtros y descargas
#   [H] APLICAR FILTROS
#   [I] TABS PRINCIPALES
# =========================================================
# =========================================================
# [A] IMPORTS
# =========================================================
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import openpyxl
import holidays
import calendar
import random
import math
import io
import locale
from pathlib import Path
from datetime import datetime
try:
    locale.setlocale(locale.LC_TIME, "Spanish_Spain")
except Exception:
    pass
# =========================================================
# [B] CONFIGURACIÓN DE PÁGINA
# =========================================================
st.set_page_config(
    page_title="Sistema de Marcaciones",
    layout="wide",
    initial_sidebar_state="expanded"
)
# =========================================================
# [C] VISUAL — Fondo, estrellas, galaxias, CSS global
# =========================================================
# --- Generación de galaxias espirales SVG (función pura, sin estado global)
def make_spiral(seed, star_color, core_colors, nebula_color, arm_tilt_deg=0):
    rng  = random.Random(seed)
    dots = []
    for _ in range(60):
        angle = rng.uniform(0, 2 * math.pi)
        r     = abs(rng.gauss(0, 8))
        cx    = 200 + r * math.cos(angle)
        cy    = 200 + r * math.sin(angle)
        rs    = round(rng.uniform(0.6, 2.2), 1)
        alpha = round(rng.uniform(0.8, 1.0), 2)
        dots.append((cx, cy, rs, alpha))
    for arm in range(2):
        arm_offset = arm * math.pi
        for i in range(320):
            t     = i / 320
            angle = arm_offset + t * 5 * math.pi
            r     = 10 + t * 155
            scatter = rng.gauss(0, r * 0.06)
            cx    = 200 + (r + scatter) * math.cos(angle) + rng.gauss(0, 1.2)
            cy    = 200 + (r + scatter) * math.sin(angle) + rng.gauss(0, 1.2)
            rs    = round(rng.uniform(0.4, 1.8), 1)
            alpha = round(rng.uniform(0.5, 1.0) * (1 - t * 0.5), 2)
            dots.append((cx, cy, rs, alpha))
    for _ in range(40):
        angle = rng.uniform(0, 2 * math.pi)
        r     = rng.uniform(8, 55)
        cx    = 200 + r * math.cos(angle)
        cy    = 200 + r * math.sin(angle)
        rs    = round(rng.uniform(0.3, 1.0), 1)
        alpha = round(rng.uniform(0.04, 0.18), 2)
        dots.append((cx, cy, rs, alpha))
    circles = "\n  ".join(
        f'<circle cx="{round(cx,1)}" cy="{round(cy,1)}" r="{rs}" fill="{star_color}" opacity="{alpha}"/>'
        for cx, cy, rs, alpha in dots
    )
    c0, c1, c2, c3 = core_colors
    n_color, n_op  = nebula_color
    uid = seed
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400">
  <defs>
    <radialGradient id="core{uid}" cx="50%" cy="50%" r="50%">
      <stop offset="0%"   stop-color="{c0}" stop-opacity="1"/>
      <stop offset="20%"  stop-color="{c1}" stop-opacity="0.9"/>
      <stop offset="55%"  stop-color="{c2}" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="{c3}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="neb{uid}" cx="50%" cy="50%" r="50%">
      <stop offset="0%"   stop-color="{n_color}" stop-opacity="{n_op}"/>
      <stop offset="60%"  stop-color="{n_color}" stop-opacity="{round(n_op*0.3,2)}"/>
      <stop offset="100%" stop-color="#000010"    stop-opacity="0"/>
    </radialGradient>
    <filter id="glow{uid}" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="1.5" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <ellipse cx="200" cy="200" rx="185" ry="125"
           fill="url(#neb{uid})" transform="rotate({arm_tilt_deg} 200 200)"/>
  <g filter="url(#glow{uid})" transform="rotate({arm_tilt_deg} 200 200)">
    {circles}
  </g>
  <circle cx="200" cy="200" r="28" fill="url(#core{uid})"/>
  <circle cx="200" cy="200" r="5"  fill="white" opacity="1"/>
</svg>"""
# --- CACHEADO: Estrellas + galaxias (se generan 1 sola vez, nunca al cambiar filtros)
@st.cache_data
def generar_fondo_html():
    rng = random.Random(42)
    stars = []
    for i in range(300):
        x        = round(rng.uniform(0, 100), 2)
        y        = round(rng.uniform(0, 100), 2)
        delay    = round(rng.uniform(0, 5), 2)
        duration = round(rng.uniform(1.0, 4.0), 2)
        if i < 140:
            size = round(rng.uniform(1.5, 3.5), 1); shape = "circle"
        elif i < 175:
            size = round(rng.uniform(4.0, 7.0), 1); shape = "star4"
        elif i < 200:
            size = round(rng.uniform(6.0, 8.0), 1); shape = "star8"
        else:
            size = round(rng.uniform(8.0, 10.0), 1); shape = "star8big"
        stars.append((x, y, size, delay, duration, shape))
    divs = []
    for x, y, s, d, dur, shape in stars:
        glow      = int(s * 2)
        css_class = f"star star-{shape}"
        extra     = ""
        if shape == "star8big":
            css_class = "star star-star8 star-big"
            extra = f"box-shadow:0 0 {glow}px {int(s*0.8)}px rgba(180,210,255,0.65);"
        divs.append(
            f'<div class="{css_class}" style="left:{x}%;top:{y}%;width:{s}px;height:{s}px;'
            f'{extra}animation-delay:{d}s;animation-duration:{dur}s;"></div>'
        )
    stars_html  = "\n".join(divs)
    spiral_gold = make_spiral(
        seed=99,
        star_color="#ffe8c0",
        core_colors=("#ffffff", "#ffe8a0", "#dd7700", "#3a1500"),
        nebula_color=("#ffaa33", 0.22),
        arm_tilt_deg=-20
    )
    spiral_cyan = make_spiral(
        seed=55,
        star_color="#b0ffee",
        core_colors=("#ffffff", "#aaffee", "#00ccaa", "#002a22"),
        nebula_color=("#00ffcc", 0.18),
        arm_tilt_deg=15
    )
    return stars_html, spiral_gold, spiral_cyan
stars_html, spiral_gold, spiral_cyan = generar_fondo_html()
# --- CSS global + fondo + estrellas + galaxias
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@600;700&family=Rajdhani:wght@500;600&family=Inter:wght@300;400&display=swap');
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"], .stApp {{
    background: linear-gradient(135deg,#020024 0%,#090979 30%,#1a0050 55%,#3d0066 75%,#000000 100%) !important;
    background-attachment: fixed !important;
}}
[data-testid="stAppViewContainer"] > .main,
section[data-testid="stSidebar"],
.block-container {{ background-color: transparent !important; }}
.stars-container {{
    position:fixed; top:0; left:0;
    width:100%; height:100%;
    pointer-events:none; z-index:0; overflow:hidden;
}}
.star-circle {{ background:white; border-radius:50%; }}
.star-star4  {{ background:white; clip-path:polygon(50% 0%,55% 42%,100% 50%,55% 58%,50% 100%,45% 58%,0% 50%,45% 42%); }}
.star-star8  {{ background:white; clip-path:polygon(50% 0%,54% 35%,79% 21%,65% 46%,100% 50%,65% 54%,79% 79%,54% 65%,50% 100%,46% 65%,21% 79%,35% 54%,0% 50%,35% 46%,21% 21%,46% 35%); }}
.star-big    {{ background:rgba(220,235,255,1); }}
.star        {{ position:absolute; animation:blink linear infinite; }}
@keyframes blink {{
    0%,100% {{ opacity:1;   transform:scale(1)   rotate(0deg);  }}
    50%      {{ opacity:0.1; transform:scale(0.5) rotate(22deg); }}
}}
.galaxy-gold {{
    position:fixed; bottom:5%; right:4%;
    width:160px; height:160px;
    pointer-events:none; z-index:0;
    animation:spin-cw 100s linear infinite; opacity:0.88;
}}
.galaxy-cyan {{
    position:fixed; top:5%; left:4%;
    width:160px; height:160px;
    pointer-events:none; z-index:0;
    animation:spin-ccw 115s linear infinite; opacity:0.85;
}}
@keyframes spin-cw  {{ from {{ transform:rotate(0deg);   }} to {{ transform:rotate(360deg);  }} }}
@keyframes spin-ccw {{ from {{ transform:rotate(0deg);   }} to {{ transform:rotate(-360deg); }} }}
.main, .block-container {{ background-color:transparent !important; position:relative; z-index:1; }}
header {{ background-color:transparent !important; }}
#MainMenu {{ visibility:hidden; }}
footer    {{ visibility:hidden; }}
section[data-testid="stSidebar"] {{
    background-color:#0b1a3b !important;
    width:16rem !important;
    border-right:3px solid rgba(255,255,255,0.85) !important;
}}
section[data-testid="stSidebar"] > div:first-child {{ background-color:transparent !important; }}
section[data-testid="stSidebar"] * {{ color:white !important; }}
section[data-testid="stSidebar"] hr {{
    border-color:rgba(255,255,255,0.22) !important;
    margin:6px 0 !important;
}}
.sidebar-footer {{
    border-top:1px solid rgba(255,255,255,0.18);
    padding-top:8px;
}}
.titulo {{
    font-family:'Orbitron',sans-serif;
    font-size:2.1rem; font-weight:800;
    text-align:center; color:white;
    letter-spacing:3px; text-transform:uppercase;
    text-shadow:0 0 18px rgba(150,180,255,0.6),0 0 40px rgba(100,130,255,0.25);
    margin-bottom:4px;
}}
.subtitulo {{
    font-family:'Rajdhani',sans-serif;
    font-size:1.05rem; font-weight:500;
    text-align:center; color:rgba(255,255,255,0.58);
    letter-spacing:2.5px; text-transform:uppercase;
}}
</style>
<div class="stars-container">{stars_html}</div>
<div class="galaxy-gold">{spiral_gold}</div>
<div class="galaxy-cyan">{spiral_cyan}</div>
""", unsafe_allow_html=True)
# --- Título principal
st.markdown('<div class="titulo">SISTEMA DE GESTION DE ASISTENCIA</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitulo">Dashboard de control de personal</div>', unsafe_allow_html=True)
st.write("")
st.write("")
# =========================================================
# [D] CONSTANTES Y FUNCIONES AUXILIARES
# =========================================================
UMBRAL_SEMANAL = (48 + 23.5) / 2  # 35.75 — midpoint FT/PT
MESES = {
    1:"Enero", 2:"Febrero", 3:"Marzo", 4:"Abril",
    5:"Mayo", 6:"Junio", 7:"Julio", 8:"Agosto",
    9:"Septiembre", 10:"Octubre", 11:"Noviembre", 12:"Diciembre"
}
DIAS_ES = {
    1:"Lunes", 2:"Martes", 3:"Miércoles",
    4:"Jueves", 5:"Viernes", 6:"Sábado", 7:"Domingo"
}
JORNADA_LABELS = {"full_time": "Full Time", "part_time": "Part Time"}
NOMBRES_DF = {
    "df_base":                "Marcaciones Base",
    "df_intermedio":          "Marcaciones Ordenadas",
    "df_marcaciones_limpias": "Marcaciones Limpias",
    "df_diario":              "Datos Diarios",
    "df_semanal":             "Datos Semanales",
    "df_mensual":             "Datos Mensuales",
    "df_usuarios":            "Datos Usuarios",
}
# --- Conversión decimal a HH:MM (única definición)
def decimal_a_hhmm(horas):
    if pd.isna(horas):
        return None
    total_minutos = int(round(horas * 60))
    h = total_minutos // 60
    m = total_minutos % 60
    return f"{h:02d}:{m:02d}"
# --- Limpieza de marcaciones duplicadas cercanas
def limpiar_marcaciones(row):
    marcas = [v for k, v in row.items() if k.startswith("marca_") and pd.notna(v)]
    marcas.sort()
    grupos, grupo = [], []
    for m in marcas:
        if not grupo:
            grupo.append(m)
        else:
            if (m - grupo[-1]).total_seconds() / 60 <= 5:
                grupo.append(m)
            else:
                grupos.append(grupo)
                grupo = [m]
    if grupo:
        grupos.append(grupo)
    resultado = []
    for i, g in enumerate(grupos):
        resultado.append(g[0] if i < 2 else g[-1])
    return pd.Series(resultado[:6])
# --- Estructura de marcaciones por jornada
def procesar_marcaciones(grupo):
    marcas = list(grupo["fecha_hora"].sort_values())
    intermedias = marcas[1:-1]
    return pd.Series({
        "entrada":          marcas[0],
        "salida":           marcas[-1],
        "inicio_descanso_1": intermedias[0] if len(intermedias) >= 1 else None,
        "fin_descanso_1":    intermedias[1] if len(intermedias) >= 2 else None,
        "inicio_descanso_2": intermedias[2] if len(intermedias) >= 3 else None,
        "fin_descanso_2":    intermedias[3] if len(intermedias) >= 4 else None,
    })
# --- Clasificación de incidencia por horas
def clasificar_horas(h):
    if pd.isna(h):        return "sin_datos"
    if h < 2:             return "jornada_muy_corta"
    if h < 6:             return "part_time"
    if h <= 9:            return "normal"
    if h <= 12:           return "extendida"
    return "super_extendida"
# --- Clasificación de incidencia por marcaciones
def clasificar_marcaciones(row):
    n, h = row["total_marcaciones"], row["horas_efectivas"]
    if n == 2:   return "full_time_sin_descanso" if h >= 6 else "part_time"
    if n == 3:   return "descanso_incompleto"
    if n == 4:   return "completo_full_time"
    if n == 5:   return "doble_descanso_incompleto"
    if n >= 6:   return "doble_descanso"
    return "insuficiente"
# --- Porcentaje de jornada diaria
def calcular_porcentaje(row):
    if pd.isna(row["horas_efectivas"]):
        return np.nan
    base = 4 if row["incidencia_horas"] in ["part_time", "jornada_muy_corta"] else 8
    return (row["horas_efectivas"] / base) * 100
# --- Hora decimal desde datetime
def hora_decimal(fecha):
    if pd.isna(fecha):
        return np.nan
    return fecha.hour + fecha.minute / 60 + fecha.second / 3600
# --- Ajuste de descanso
def calcular_descanso_ajustado(descanso):
    if descanso == 0:
        return 0, "sin_descanso"
    elif descanso < 0.5:
        return descanso, "descanso_corto"
    elif descanso <= 1:
        return 1, "descanso_ajustado_1h"
    else:
        return descanso, "descanso_largo"
# --- Clasificación preliminar semanal FT/PT
def clasificar_tipo_semanal(horas):
    return "full_time" if horas >= UMBRAL_SEMANAL else "part_time"
# --- Horas extra semanales
def calcular_horas_extra(row):
    ref = 48 if row["tipo_usuario_preliminar"] == "full_time" else 23.5
    return max(row["horas_efectivas_ajustadas_semana"] - ref, 0)
# --- Horas faltantes semanales
def calcular_horas_faltantes(row):
    ref = 48 if row["tipo_usuario_preliminar"] == "full_time" else 23.5
    return max(ref - row["horas_efectivas_ajustadas_semana"], 0)
# --- Horas teóricas mensuales (FT: días×8 / PT: semanas_reales×23.5)
def calcular_horas_teoricas(row):
    if row["tipo_usuario"] == "full_time":
        return row["dias_trabajados"] * 8
    return row["semanas_trabajadas"] * 23.5
# --- Estado según días sin marcar
def clasificar_estado(dias):
    if dias <= 7:  return "activo"
    if dias <= 30: return "pendiente"
    return "inactivo"
# =========================================================
# [E] PROCESAMIENTO DE DATOS
# =========================================================
@st.cache_data
def cargar_y_procesar_datos(ruta_str: str, _mtime: float):
    """
    Carga y procesa el archivo .dat completo.
    Cacheado por ruta + fecha de modificación → no reprocesa
    al cambiar filtros del sidebar.
    """
    # --- Lectura del archivo
    df = pd.read_csv(
        ruta_str,
        header=None,
        sep=r"\s+",
        engine="python",
        encoding="latin-1",
        on_bad_lines="skip"
    )
    df.columns = [
        "id_usuario", "fecha", "hora",
        "estado_asistencia", "modo_verificacion",
        "modo_marcacion", "codigo_trabajo"
    ]
    # --- Conversión y limpieza de tipos
    df["fecha"]      = pd.to_datetime(df["fecha"]).dt.date
    df["hora"]       = pd.to_datetime(df["hora"], format="%H:%M:%S").dt.time
    df["fecha_hora"] = pd.to_datetime(df["fecha"].astype(str) + " " + df["hora"].astype(str))
    df               = df.sort_values(["id_usuario", "fecha_hora"])
    df["id_usuario"] = df["id_usuario"].astype(str)
    df = df[
        (df["id_usuario"].str.len() == 8) &
        (~df["id_usuario"].isin(["99999999", "NNNN"]))
    ].reset_index(drop=True)
    # --- Ciclo laboral y jornada
    df_temp = df.copy()
    df_temp["fecha_hora"] = pd.to_datetime(df_temp["fecha_hora"])
    df_temp = df_temp.sort_values(["id_usuario", "fecha_hora"])
    inicio_ciclo = pd.to_timedelta("08:00:00")
    df_temp["hora_dia"]       = pd.to_timedelta(df_temp["fecha_hora"].dt.time.astype(str))
    df_temp["jornada_laboral"] = df_temp["fecha_hora"].dt.date
    df_temp.loc[
        df_temp["hora_dia"] < inicio_ciclo, "jornada_laboral"
    ] = df_temp["fecha_hora"].dt.date - pd.Timedelta(days=1)
    # --- Marcaciones por jornada
    df_temp["num_marca"] = (
        df_temp.groupby(["id_usuario", "jornada_laboral"]).cumcount() + 1
    )
    df_temp["total_marcaciones"] = (
        df_temp.groupby(["id_usuario", "jornada_laboral"])["fecha_hora"].transform("count")
    )
    df_temp["primera_marca"] = (
        df_temp.groupby(["id_usuario", "jornada_laboral"])["fecha_hora"].transform("min")
    )
    df_temp["ultima_marca"] = (
        df_temp.groupby(["id_usuario", "jornada_laboral"])["fecha_hora"].transform("max")
    )
    df_temp["duracion_horas"] = (
        (df_temp["ultima_marca"] - df_temp["primera_marca"]).dt.total_seconds() / 3600
    )
    # --- Detección de jornada válida
    df_temp["jornada_valida"] = False
    cond_normal   = (df_temp["total_marcaciones"] >= 4) & (df_temp["duracion_horas"] >= 7)
    cond_parttime = (df_temp["total_marcaciones"] == 2) & (df_temp["duracion_horas"] >= 3)
    df_temp.loc[cond_normal | cond_parttime, "jornada_valida"] = True
    jornada_estado = (
        df_temp.groupby(["id_usuario", "jornada_laboral"])
        .agg(jornada_valida=("jornada_valida", "max"))
        .reset_index()
    )
    jornada_estado["jornada_valida_anterior"] = (
        jornada_estado.groupby("id_usuario")["jornada_valida"].shift()
    )
    df_temp = df_temp.merge(
        jornada_estado[["id_usuario", "jornada_laboral", "jornada_valida_anterior"]],
        on=["id_usuario", "jornada_laboral"],
        how="left"
    )
    df_temp["num_marca"] = (
        df_temp.groupby(["id_usuario", "jornada_laboral"]).cumcount() + 1
    )
    # --- Pivot de marcaciones
    df_pivot = df_temp.pivot_table(
        index=["id_usuario", "jornada_laboral"],
        columns="num_marca",
        values="fecha_hora",
        aggfunc="first"
    )
    df_pivot.columns      = [f"marca_{i}" for i in df_pivot.columns]
    df_pivot["total_marcaciones"] = df_pivot.notna().sum(axis=1)
    df_intermedio = df_pivot.reset_index().sort_values(["id_usuario", "jornada_laboral"])
    marcas_cols = df_intermedio.filter(like="marca_")
    df_intermedio["duracion_horas"] = (
        (marcas_cols.max(axis=1) - marcas_cols.min(axis=1)).dt.total_seconds() / 3600
    )
    df_intermedio = df_intermedio[
        (df_intermedio["total_marcaciones"] >= 2) &
        (df_intermedio["duracion_horas"] <= 15)
    ]
    # --- Códigos por jornada
    df_codigos = (
        df_temp.groupby(["id_usuario", "jornada_laboral"]).agg({
            "estado_asistencia": lambda x: ",".join(map(str, x)),
            "modo_verificacion": lambda x: ",".join(map(str, x)),
            "modo_marcacion":    lambda x: ",".join(map(str, x)),
            "codigo_trabajo":    lambda x: ",".join(map(str, x))
        }).reset_index()
    )
    df_intermedio = df_intermedio.merge(df_codigos, on=["id_usuario", "jornada_laboral"], how="left")
    # --- Limpieza de marcaciones cercanas
    marcas_limpias = df_intermedio.apply(limpiar_marcaciones, axis=1)
    marcas_limpias.columns = [f"marca_{i+1}" for i in range(marcas_limpias.shape[1])]
    df_marcaciones_limpias = pd.concat(
        [df_intermedio[["id_usuario", "jornada_laboral"]], marcas_limpias], axis=1
    )
    # =========================================================
    # CREACIÓN DF DIARIO
    # =========================================================
    df_intermedio["jornada_laboral"] = pd.to_datetime(df_intermedio["jornada_laboral"])
    df_intermedio = df_intermedio.sort_values(["id_usuario", "jornada_laboral"]).reset_index(drop=True)
    df_intermedio["indice_jornada"] = df_intermedio.groupby("id_usuario").cumcount().add(1)
    df_diario = df_intermedio[["id_usuario", "indice_jornada", "jornada_laboral"]].copy()
    df_diario = df_diario.sort_values(["id_usuario", "indice_jornada"]).reset_index(drop=True)
    # --- Variables de fecha
    df_diario["jornada_laboral"] = pd.to_datetime(
        df_diario["jornada_laboral"].astype(str).str.strip(), errors="coerce"
    )
    df_diario["anio"]         = df_diario["jornada_laboral"].dt.year
    df_diario["mes"]          = df_diario["jornada_laboral"].dt.month
    df_diario["dia"]          = df_diario["jornada_laboral"].dt.day
    df_diario["semana"]       = df_diario["jornada_laboral"].dt.isocalendar().week
    df_diario["dia_semana_num"] = df_diario["jornada_laboral"].dt.weekday + 1
    df_diario["nombre_mes"]   = df_diario["mes"].map(MESES)
    df_diario["dia_semana"]   = df_diario["dia_semana_num"].map(DIAS_ES)
    df_diario["es_fin_semana"] = df_diario["dia_semana_num"] >= 6
    # --- Marcaciones limpias a formato largo
    df_marcaciones_limpias["jornada_laboral"] = pd.to_datetime(
        df_marcaciones_limpias["jornada_laboral"].astype(str).str.strip(), errors="coerce"
    )
    marcas = [c for c in df_marcaciones_limpias.columns if c.startswith("marca_")]
    for c in marcas:
        df_marcaciones_limpias[c] = pd.to_datetime(df_marcaciones_limpias[c], errors="coerce")
    df_long = (
        df_marcaciones_limpias
        .melt(id_vars=["id_usuario", "jornada_laboral"], value_vars=marcas, value_name="fecha_hora")
        .dropna(subset=["fecha_hora"])
        .sort_values(["id_usuario", "jornada_laboral", "fecha_hora"])
    )
    # --- Pivot entrada/salida/descansos
    pivot = (
        df_long.groupby(["id_usuario", "jornada_laboral"])
        .apply(procesar_marcaciones, include_groups=False)
        .reset_index()
    )
    df_diario = df_diario.merge(pivot, on=["id_usuario", "jornada_laboral"], how="left")
    # --- Horas trabajadas y descanso
    df_diario["horas_trabajadas"] = (
        (df_diario["salida"] - df_diario["entrada"]).dt.total_seconds() / 3600
    )
    desc1 = (df_diario["fin_descanso_1"] - df_diario["inicio_descanso_1"]).dt.total_seconds() / 3600
    desc2 = (df_diario["fin_descanso_2"] - df_diario["inicio_descanso_2"]).dt.total_seconds() / 3600
    df_diario["horas_descanso"]   = desc1.fillna(0) + desc2.fillna(0)
    df_diario["horas_efectivas"]  = df_diario["horas_trabajadas"] - df_diario["horas_descanso"]
    # --- Conteo de marcaciones
    conteo = (
        df_long.groupby(["id_usuario", "jornada_laboral"]).size()
        .reset_index(name="total_marcaciones")
    )
    df_diario = df_diario.merge(conteo, on=["id_usuario", "jornada_laboral"], how="left")
    # --- Clasificaciones diarias
    df_diario["incidencia_horas"]       = df_diario["horas_efectivas"].apply(clasificar_horas)
    df_diario["incidencia_marcaciones"] = df_diario.apply(clasificar_marcaciones, axis=1)
    df_diario["porcentaje_jornada"]     = df_diario.apply(calcular_porcentaje, axis=1)
    # --- Horas en HH:MM
    df_diario["horas_trabajadas_hhmm"] = df_diario["horas_trabajadas"].apply(decimal_a_hhmm)
    df_diario["horas_descanso_hhmm"]   = df_diario["horas_descanso"].apply(decimal_a_hhmm)
    df_diario["horas_efectivas_hhmm"]  = df_diario["horas_efectivas"].apply(decimal_a_hhmm)
    # --- Hora decimal entrada/salida
    df_diario["hora_entrada_decimal"] = df_diario["entrada"].apply(hora_decimal)
    df_diario["hora_salida_decimal"]  = df_diario["salida"].apply(hora_decimal)
    # --- Feriados Perú
    feriados_peru = holidays.Peru()
    df_diario["es_feriado"] = df_diario["jornada_laboral"].dt.date.apply(
        lambda x: x in feriados_peru
    )
    # --- Códigos extra desde df_intermedio
    columnas_extra = df_intermedio[[
        "id_usuario", "jornada_laboral",
        "estado_asistencia", "modo_verificacion",
        "modo_marcacion", "codigo_trabajo"
    ]].drop_duplicates(subset=["id_usuario", "jornada_laboral"])
    df_diario = df_diario.merge(columnas_extra, on=["id_usuario", "jornada_laboral"], how="left")
    # --- Descanso ajustado
    df_diario[["horas_descanso_ajustadas", "observacion_descanso"]] = (
        df_diario["horas_descanso"].apply(
            lambda x: pd.Series(calcular_descanso_ajustado(x))
        )
    )
    df_diario["diferencia_descanso"]        = df_diario["horas_descanso_ajustadas"] - df_diario["horas_descanso"]
    df_diario["horas_efectivas_ajustadas"]  = df_diario["horas_trabajadas"] - df_diario["horas_descanso_ajustadas"]
    df_diario["horas_descanso_ajustadas_hhmm"]  = df_diario["horas_descanso_ajustadas"].apply(decimal_a_hhmm)
    df_diario["horas_efectivas_ajustadas_hhmm"] = df_diario["horas_efectivas_ajustadas"].apply(decimal_a_hhmm)
    df_diario["diferencia_descanso_hhmm"]        = df_diario["diferencia_descanso"].apply(decimal_a_hhmm)
    # =========================================================
    # CREACIÓN DF SEMANAL
    # =========================================================
    df_semanal = df_diario.groupby(["id_usuario", "anio", "semana"]).agg({
        "horas_trabajadas":        "sum",
        "horas_descanso":          "sum",
        "horas_descanso_ajustadas":"sum",
        "horas_efectivas":         "sum",
        "horas_efectivas_ajustadas":"sum",
        "diferencia_descanso":     "sum",
        "dia":                     "count",
        "es_fin_semana":           "sum",
        "es_feriado":              "sum",
        "total_marcaciones":       "sum"
    }).reset_index().rename(columns={
        "horas_trabajadas":         "horas_trabajadas_semana",
        "horas_descanso":           "horas_descanso_semana",
        "horas_descanso_ajustadas": "horas_descanso_ajustadas_semana",
        "horas_efectivas":          "horas_efectivas_semana",
        "horas_efectivas_ajustadas":"horas_efectivas_ajustadas_semana",
        "diferencia_descanso":      "diferencia_descanso_semana",
        "dia":                      "dias_trabajados",
        "es_fin_semana":            "dias_fin_semana_trabajados",
        "es_feriado":               "dias_feriados_trabajados",
        "total_marcaciones":        "total_marcaciones_semana"
    })
    df_semanal["tipo_usuario_preliminar"] = (
        df_semanal["horas_efectivas_ajustadas_semana"].apply(clasificar_tipo_semanal)
    )
    df_semanal["horas_extra"]    = df_semanal.apply(calcular_horas_extra, axis=1)
    df_semanal["horas_faltantes"] = df_semanal.apply(calcular_horas_faltantes, axis=1)
    df_semanal["horas_trabajadas_semana_hhmm"]          = df_semanal["horas_trabajadas_semana"].apply(decimal_a_hhmm)
    df_semanal["horas_efectivas_semana_hhmm"]           = df_semanal["horas_efectivas_semana"].apply(decimal_a_hhmm)
    df_semanal["horas_efectivas_ajustadas_semana_hhmm"] = df_semanal["horas_efectivas_ajustadas_semana"].apply(decimal_a_hhmm)
    df_semanal["horas_extra_hhmm"]                      = df_semanal["horas_extra"].apply(decimal_a_hhmm)
    df_semanal["horas_faltantes_hhmm"]                  = df_semanal["horas_faltantes"].apply(decimal_a_hhmm)
    df_semanal["mes"] = pd.to_datetime(
        df_semanal["anio"].astype(str) + "-W" +
        df_semanal["semana"].astype(str).str.zfill(2) + "-1",
        format="%Y-W%W-%w"
    ).dt.month
    # =========================================================
    # CREACIÓN DF MENSUAL
    # =========================================================
    df_mensual = df_diario.groupby(["id_usuario", "anio", "mes"]).agg(
        dias_trabajados         = ("jornada_laboral",           "count"),
        horas_reales_mes        = ("horas_efectivas_ajustadas", "sum"),
        feriados_trabajados     = ("es_feriado",                "sum"),
        fines_semana_trabajados = ("es_fin_semana",             "sum")
    ).reset_index()
    df_mensual["dias_mes"] = df_mensual.apply(
        lambda row: calendar.monthrange(int(row["anio"]), int(row["mes"]))[1], axis=1
    )
    df_mensual["semanas_equivalentes"] = df_mensual["dias_mes"] / 7
    df_mensual["promedio_horas_dia"]   = df_mensual["horas_reales_mes"] / df_mensual["dias_trabajados"]
    df_tipo_semanal_mes = (
        df_semanal.groupby(["id_usuario", "anio", "mes"])["tipo_usuario_preliminar"]
        .agg(lambda x: x.mode()[0])
        .reset_index()
        .rename(columns={"tipo_usuario_preliminar": "tipo_usuario"})
    )
    df_mensual = df_mensual.merge(df_tipo_semanal_mes, on=["id_usuario", "anio", "mes"], how="left")
    df_semanas_trabajadas = (
        df_semanal.groupby(["id_usuario", "anio", "mes"])["semana"]
        .count().reset_index()
        .rename(columns={"semana": "semanas_trabajadas"})
    )
    df_mensual = df_mensual.merge(df_semanas_trabajadas, on=["id_usuario", "anio", "mes"], how="left")
    df_mensual["horas_semanales_efectivas"] = df_mensual["horas_reales_mes"] / df_mensual["semanas_trabajadas"]
    df_mensual["horas_teoricas_mes"]        = df_mensual.apply(calcular_horas_teoricas, axis=1)
    df_mensual["horas_extra_mes"]    = (df_mensual["horas_reales_mes"] - df_mensual["horas_teoricas_mes"]).clip(lower=0).fillna(0)
    df_mensual["horas_faltantes_mes"] = (df_mensual["horas_teoricas_mes"] - df_mensual["horas_reales_mes"]).clip(lower=0).fillna(0)
    df_mensual["horas_reales_mes_hhmm"]    = df_mensual["horas_reales_mes"].apply(decimal_a_hhmm)
    df_mensual["horas_teoricas_mes_hhmm"]  = df_mensual["horas_teoricas_mes"].apply(decimal_a_hhmm)
    df_mensual["horas_extra_mes_hhmm"]     = df_mensual["horas_extra_mes"].apply(decimal_a_hhmm)
    df_mensual["horas_faltantes_mes_hhmm"] = df_mensual["horas_faltantes_mes"].apply(decimal_a_hhmm)
    df_mensual["cumplimiento_pct"] = (df_mensual["horas_reales_mes"] / df_mensual["horas_teoricas_mes"] * 100).fillna(0)
    df_mensual["extra_pct"]        = (df_mensual["horas_extra_mes"]  / df_mensual["horas_teoricas_mes"] * 100).fillna(0)
    df_mensual["faltante_pct"]     = (df_mensual["horas_faltantes_mes"] / df_mensual["horas_teoricas_mes"] * 100).fillna(0)
    # =========================================================
    # CREACIÓN DF USUARIOS
    # =========================================================
    fecha_referencia = df_diario["jornada_laboral"].max()
    df_usuarios_diario = df_diario.groupby("id_usuario").agg(
        primera_marcacion     = ("jornada_laboral",           "min"),
        ultima_marcacion      = ("jornada_laboral",           "max"),
        total_dias_trabajados = ("jornada_laboral",           "count"),
        total_horas_trabajadas= ("horas_efectivas_ajustadas", "sum"),
        promedio_horas_dia    = ("horas_efectivas_ajustadas", "mean")
    ).reset_index()
    df_tipo_moda = (
        df_mensual.groupby("id_usuario")["tipo_usuario"]
        .agg(lambda x: x.mode()[0]).reset_index()
        .rename(columns={"tipo_usuario": "tipo_moda"})
    )
    df_tipo_reciente = (
        df_mensual.sort_values(["anio", "mes"])
        .groupby("id_usuario")["tipo_usuario"].last().reset_index()
        .rename(columns={"tipo_usuario": "tipo_reciente"})
    )
    df_tipo_final = df_tipo_moda.merge(df_tipo_reciente, on="id_usuario", how="left")
    df_tipo_final["tipo_usuario"] = df_tipo_final.apply(
        lambda row: row["tipo_reciente"] if row["tipo_reciente"] != row["tipo_moda"] else row["tipo_moda"],
        axis=1
    )
    df_usuarios_mensual = df_mensual.groupby("id_usuario").agg(
        meses_trabajados  = ("mes",             "count"),
        promedio_horas_mes= ("horas_reales_mes","mean")
    ).reset_index().merge(df_tipo_final[["id_usuario", "tipo_usuario"]], on="id_usuario", how="left")
    df_usuarios = df_usuarios_diario.merge(df_usuarios_mensual, on="id_usuario", how="left")
    df_usuarios["dias_sin_marcar"] = (fecha_referencia - df_usuarios["ultima_marcacion"]).dt.days
    df_usuarios["estado_usuario"]  = df_usuarios["dias_sin_marcar"].apply(clasificar_estado)
    df_usuarios = df_usuarios[[
        "id_usuario", "tipo_usuario", "estado_usuario",
        "primera_marcacion", "ultima_marcacion", "dias_sin_marcar",
        "total_dias_trabajados", "total_horas_trabajadas",
        "promedio_horas_dia", "meses_trabajados", "promedio_horas_mes"
    ]]
    # =========================================================
    # RETROALIMENTACIÓN
    # =========================================================
    df_info_tipo   = df_usuarios[["id_usuario", "tipo_usuario"]]
    df_info_estado = df_usuarios[["id_usuario", "estado_usuario"]]
    df_diario  = df_diario.merge(df_info_tipo,   on="id_usuario", how="left")
    df_diario  = df_diario.merge(df_info_estado, on="id_usuario", how="left")
    df_semanal = df_semanal.merge(df_info_tipo,   on="id_usuario", how="left")
    df_semanal = df_semanal.merge(df_info_estado, on="id_usuario", how="left")
    df_mensual = df_mensual.merge(df_info_estado, on="id_usuario", how="left")
    return df, df_intermedio, df_marcaciones_limpias, df_diario, df_semanal, df_mensual, df_usuarios
# =========================================================
# CACHEADO: Excel para descarga
# Solo se regenera cuando cambia el .dat (mtime), nunca al filtrar
# =========================================================
@st.cache_data
def _excel_bytes(df: pd.DataFrame, _mtime: float) -> bytes:
    buf = io.BytesIO()
    df.to_excel(buf, index=False, engine="openpyxl")
    return buf.getvalue()
@st.cache_data
def _excel_todo_bytes(
    df_base, df_intermedio, df_marcaciones_limpias,
    df_diario, df_semanal, df_mensual, df_usuarios,
    _mtime: float
) -> bytes:
    buf = io.BytesIO()
    frames = {
        "df_base":                df_base,
        "df_intermedio":          df_intermedio,
        "df_marcaciones_limpias": df_marcaciones_limpias,
        "df_diario":              df_diario,
        "df_semanal":             df_semanal,
        "df_mensual":             df_mensual,
        "df_usuarios":            df_usuarios,
    }
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        for key, df_dl in frames.items():
            df_dl.to_excel(writer, sheet_name=NOMBRES_DF[key][:31], index=False)
    return buf.getvalue()
# =========================================================
# [F] CARGA DE DATOS
# =========================================================
archivos_dat = list(Path().glob("*.dat"))
if not archivos_dat:
    st.error("No se encontró ningún archivo .dat en la carpeta.")
    st.stop()
ruta_archivo = max(archivos_dat, key=lambda x: x.stat().st_mtime)
mtime        = ruta_archivo.stat().st_mtime
(df_base, df_intermedio, df_marcaciones_limpias,
 df_diario, df_semanal, df_mensual, df_usuarios) = cargar_y_procesar_datos(str(ruta_archivo), mtime)
dfs_sistema = {
    "df_base":                df_base,
    "df_intermedio":          df_intermedio,
    "df_marcaciones_limpias": df_marcaciones_limpias,
    "df_diario":              df_diario,
    "df_semanal":             df_semanal,
    "df_mensual":             df_mensual,
    "df_usuarios":            df_usuarios,
}
# =========================================================
# [G] SIDEBAR — Filtros y descargas
# =========================================================
fecha_hoy = datetime.today().strftime("%d-%m-%Y")
st.sidebar.markdown("""
<div style='text-align:center; padding:16px 0 8px 0;'>
    <span style='font-family:"Rajdhani",sans-serif; font-size:0.62rem;
                 letter-spacing:4px; color:rgba(255,255,255,0.45);
                 text-transform:uppercase;'>sistema de</span><br>
    <span style='font-family:"Orbitron",sans-serif; font-size:1.05rem;
                 font-weight:700; letter-spacing:2px;'>MARCACIONES</span>
</div>
""", unsafe_allow_html=True)
st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style='text-align:center; padding:6px 0 10px 0;'>
    <span style='font-family:"Orbitron",sans-serif; font-size:0.85rem;
                 font-weight:600; letter-spacing:3px;
                 color:rgba(255,255,255,0.90);'>MENÚ</span>
</div>
""", unsafe_allow_html=True)
if st.sidebar.button("↺  Restablecer", use_container_width=True):
    for key in ["filtro_estado", "filtro_tipo", "filtro_id",
                "modo_anio", "filtro_anio", "modo_mes", "filtro_mes"]:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()
st.sidebar.markdown("<div style='margin:4px 0'></div>", unsafe_allow_html=True)
# --- 1. Estado
estados_disp = sorted(df_usuarios["estado_usuario"].dropna().unique())
estado_sel = st.sidebar.multiselect(
    "Estado", options=estados_disp,
    format_func=lambda x: x.capitalize(),
    default=estados_disp, key="filtro_estado"
)
df_c1 = df_usuarios[df_usuarios["estado_usuario"].isin(estado_sel)]
st.sidebar.markdown("<div style='margin:4px 0'></div>", unsafe_allow_html=True)
# --- 2. Jornada
tipos_disp = sorted(df_c1["tipo_usuario"].dropna().unique())
tipo_sel = st.sidebar.multiselect(
    "Jornada", options=tipos_disp,
    format_func=lambda x: JORNADA_LABELS.get(x, x),
    default=tipos_disp, key="filtro_tipo"
)
df_c2 = df_c1[df_c1["tipo_usuario"].isin(tipo_sel)]
st.sidebar.markdown("<div style='margin:4px 0'></div>", unsafe_allow_html=True)
# --- 3. Colaborador
ids_disp = sorted(df_c2["id_usuario"].dropna().unique())
id_sel = st.sidebar.multiselect(
    "Colaborador  🔍", options=ids_disp,
    default=ids_disp, key="filtro_id",
    placeholder="Escribe para buscar..."
)
st.sidebar.markdown("---")
# --- 4. Año
anios_disp = sorted(df_diario["anio"].dropna().unique().astype(int))
modo_anio = st.sidebar.radio("Año", ["Rango", "Individual"], horizontal=True, key="modo_anio")
if modo_anio == "Rango":
    anio_rango = st.sidebar.slider(
        "Rango de años",
        min_value=anios_disp[0], max_value=anios_disp[-1],
        value=(anios_disp[0], anios_disp[-1]), key="filtro_anio"
    )
    anio_lista = list(range(anio_rango[0], anio_rango[1] + 1))
    st.sidebar.caption(f"{anio_rango[0]} → {anio_rango[1]}")
else:
    anio_sel = st.sidebar.selectbox("Seleccionar año", options=anios_disp, key="filtro_anio")
    anio_lista = [anio_sel]
st.sidebar.markdown("<div style='margin:4px 0'></div>", unsafe_allow_html=True)
# --- 5. Mes
meses_disp = sorted(df_diario["mes"].dropna().unique().astype(int))
modo_mes = st.sidebar.radio("Mes", ["Rango", "Individual"], horizontal=True, key="modo_mes")
if modo_mes == "Rango":
    mes_rango = st.sidebar.slider(
        "Rango de meses",
        min_value=meses_disp[0], max_value=meses_disp[-1],
        value=(meses_disp[0], meses_disp[-1]), format="%d", key="filtro_mes"
    )
    mes_lista = list(range(mes_rango[0], mes_rango[1] + 1))
    st.sidebar.caption(f"{MESES[mes_rango[0]]} → {MESES[mes_rango[1]]}")
else:
    mes_sel = st.sidebar.selectbox(
        "Seleccionar mes", options=meses_disp,
        format_func=lambda x: MESES.get(x, x), key="filtro_mes"
    )
    mes_lista = [mes_sel]
# --- Descargas (cacheadas: no se regeneran al filtrar)
st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style='text-align:center; padding:4px 0 8px 0;'>
    <span style='font-family:"Orbitron",sans-serif; font-size:0.75rem;
                 font-weight:600; letter-spacing:2px;
                 color:rgba(255,255,255,0.85);'>DESCARGAS</span>
</div>
""", unsafe_allow_html=True)
with st.sidebar.expander("↓  Individual"):
    for key, df_dl in dfs_sistema.items():
        datos = _excel_bytes(df_dl, mtime)
        st.download_button(
            label=f"↓  {NOMBRES_DF[key]}",
            data=datos,
            file_name=f"{NOMBRES_DF[key]} {fecha_hoy}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            key=f"dl_{key}"
        )
st.sidebar.markdown("<div style='margin:4px 0'></div>", unsafe_allow_html=True)
datos_todo = _excel_todo_bytes(
    df_base, df_intermedio, df_marcaciones_limpias,
    df_diario, df_semanal, df_mensual, df_usuarios,
    mtime
)
st.sidebar.download_button(
    label="↓  Descargar Todo",
    data=datos_todo,
    file_name=f"Sistema Marcaciones {fecha_hoy}.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True,
    key="dl_todo"
)
st.sidebar.markdown("""
<div class="sidebar-footer">
    <p style='font-family:"Inter",sans-serif; font-size:0.60rem;
              color:rgba(255,255,255,0.35); margin:0; line-height:1.9;'>
        <b style='color:rgba(255,255,255,0.52); font-family:"Rajdhani",sans-serif;
                  letter-spacing:1px;'>AUTORES</b><br>
        Jose A. Villalobos Taucaya<br>
        Royer F. Puma Llilca<br>
        <span style='color:rgba(255,255,255,0.28); font-size:0.57rem;'>
            joseantoniovillalobos55@gmail.com</span><br><br>
        <b style='color:rgba(255,255,255,0.52); font-family:"Rajdhani",sans-serif;
                  letter-spacing:1px;'>VERSIÓN</b>
        &nbsp;v1.0 &nbsp;·&nbsp; 08/04/2026
    </p>
</div>
""", unsafe_allow_html=True)
# =========================================================
# [H] APLICAR FILTROS
# =========================================================
df_diario_f = df_diario[
    df_diario["estado_usuario"].isin(estado_sel) &
    df_diario["tipo_usuario"].isin(tipo_sel) &
    df_diario["id_usuario"].isin(id_sel) &
    df_diario["anio"].isin(anio_lista) &
    df_diario["mes"].isin(mes_lista)
]
df_semanal_f = df_semanal[
    df_semanal["estado_usuario"].isin(estado_sel) &
    df_semanal["tipo_usuario"].isin(tipo_sel) &
    df_semanal["id_usuario"].isin(id_sel) &
    df_semanal["anio"].isin(anio_lista) &
    df_semanal["mes"].isin(mes_lista)
]
df_mensual_f = df_mensual[
    df_mensual["estado_usuario"].isin(estado_sel) &
    df_mensual["tipo_usuario"].isin(tipo_sel) &
    df_mensual["id_usuario"].isin(id_sel) &
    df_mensual["anio"].isin(anio_lista) &
    df_mensual["mes"].isin(mes_lista)
]
df_usuarios_f = df_usuarios[
    df_usuarios["estado_usuario"].isin(estado_sel) &
    df_usuarios["tipo_usuario"].isin(tipo_sel) &
    df_usuarios["id_usuario"].isin(id_sel)
]

# =========================================================
# [I] TABS PRINCIPALES
# =========================================================
def tab_header(titulo):
    st.markdown(f"""
    <h3 style='font-family:"Orbitron",sans-serif; font-size:1rem;
               letter-spacing:2px; color:white;'>{titulo}</h3>
    """, unsafe_allow_html=True)
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Resumen General",
    "📅 Operativo Diario",
    "📆 Control Semanal",
    "🗓️ Productividad Mensual",
    "👥 Usuarios"
])
# =========================================================
# TAB 1 — RESUMEN GENERAL
# =========================================================
with tab1:
    tab_header("RESUMEN GENERAL")
    # ── 6 KPIs ────────────────────────────────────────────
    total_horas    = df_diario_f["horas_efectivas_ajustadas"].sum()
    horas_extra    = df_semanal_f["horas_extra"].sum()
    horas_falt     = df_semanal_f["horas_faltantes"].sum()
    cumplimiento   = df_mensual_f["cumplimiento_pct"].mean() if not df_mensual_f.empty else 0
    n_activos      = df_usuarios_f[df_usuarios_f["estado_usuario"] == "activo"].shape[0]
    n_trabajadores = df_usuarios_f["id_usuario"].nunique()
    promedio_h_dia = (total_horas / n_trabajadores) if n_trabajadores > 0 else 0
    k1, k2, k3, k4, k5, k6 = st.columns(6)
    with k1:
        st.metric("👷 Activos", n_activos)
    with k2:
        st.metric("⏱ Horas Totales", decimal_a_hhmm(total_horas))
    with k3:
        st.metric("📈 Horas Extra", decimal_a_hhmm(horas_extra))
    with k4:
        st.metric("📉 Horas Faltantes", decimal_a_hhmm(horas_falt))
    with k5:
        st.metric("✅ Cumplimiento", f"{cumplimiento:.1f}%")
    with k6:
        st.metric("📊 Prom. h/Trabajador", decimal_a_hhmm(promedio_h_dia))
    st.markdown("<div style='margin:18px 0'></div>", unsafe_allow_html=True)
    if df_diario_f.empty or df_semanal_f.empty or df_mensual_f.empty:
        st.info("Sin datos para los filtros seleccionados.")
    else:
        # ── PREPARACIÓN DE DATOS ──────────────────────────
        _dias_es = {
            0:"lunes", 1:"martes", 2:"miércoles", 3:"jueves",
            4:"viernes", 5:"sábado", 6:"domingo"
        }
        _meses_es_full = {
            1:"enero", 2:"febrero", 3:"marzo", 4:"abril",
            5:"mayo", 6:"junio", 7:"julio", 8:"agosto",
            9:"septiembre", 10:"octubre", 11:"noviembre", 12:"diciembre"
        }
        _meses_es_corto = {
            1:"Ene", 2:"Feb", 3:"Mar", 4:"Abr",
            5:"May", 6:"Jun", 7:"Jul", 8:"Ago",
            9:"Sep", 10:"Oct", 11:"Nov", 12:"Dic"
        }
        # Diario
        diario_temp = (
            df_diario_f
            .groupby("jornada_laboral")
            .agg(
                horas_efectivas_ajustadas=("horas_efectivas_ajustadas", "sum"),
                trabajadores=("id_usuario", "nunique")
            )
            .reset_index()
            .sort_values("jornada_laboral")
        )
        diario_temp["promedio_h_trabajador"] = (
            diario_temp["horas_efectivas_ajustadas"] / diario_temp["trabajadores"]
        )
        diario_temp["anio"] = diario_temp["jornada_laboral"].dt.year
        diario_temp["mes"]  = diario_temp["jornada_laboral"].dt.month
        diario_temp["fecha_larga"] = diario_temp["jornada_laboral"].apply(
            lambda x: f"{_dias_es[x.weekday()]} {x.day} de {_meses_es_full[x.month]} de {x.year}"
        )
        ticks = (
            diario_temp.groupby(["anio", "mes"])["jornada_laboral"]
            .agg(["min", "max"]).reset_index()
        )
        ticks["centro"] = ticks["min"] + (ticks["max"] - ticks["min"]) / 2
        ticks["label"]  = ticks["mes"].map(_meses_es_corto)
        # Semanal
        semanal_temp = (
            df_semanal_f
            .groupby(["anio", "semana"])
            .agg(
                horas_efectivas=("horas_efectivas_ajustadas_semana", "sum"),
                horas_extra=("horas_extra", "sum"),
                trabajadores=("id_usuario", "nunique")
            )
            .reset_index()
        )
        semanal_temp["label"] = (
            semanal_temp["anio"].astype(str) + " · S" +
            semanal_temp["semana"].astype(str).str.zfill(2)
        )
        # Mensual
        mensual_temp = (
            df_mensual_f
            .groupby(["anio", "mes"])
            .agg(
                cumplimiento_pct=("cumplimiento_pct", "mean"),
                horas_reales=("horas_reales_mes", "sum"),
                trabajadores=("id_usuario", "nunique")
            )
            .reset_index()
        )
        mensual_temp["label"] = (
            mensual_temp["mes"].map(_meses_es_corto) + " " +
            mensual_temp["anio"].astype(str)
        )
        # ── ESTILOS COMUNES ───────────────────────────────
        _bg    = "#0D1117"
        _grid  = "rgba(255,255,255,0.06)"
        _borde = "#1E2A3A"
        def _layout(titulo):
            return dict(
                template="plotly_dark",
                plot_bgcolor=_bg,
                paper_bgcolor=_bg,
                font=dict(family="Rajdhani, Arial", color="#C9D6E3", size=13),
                title=dict(
                    text=titulo, x=0.5,
                    font=dict(size=17, family="Orbitron, Arial Black", color="#E8F0FF")
                ),
                margin=dict(t=70, b=100, l=70, r=30),
                hovermode="x unified",
                hoverlabel=dict(
                    bgcolor="#1A2233", bordercolor="#3A6EA5",
                    font=dict(color="#E0EAFF", size=12)
                )
            )
        def _xaxis(**kw):
            return dict(
                showline=True, linewidth=1, linecolor=_borde, mirror=True,
                showgrid=False, tickfont=dict(color="#9AAFC4"), **kw
            )
        def _yaxis(titulo, color):
            return dict(
                title_text=titulo, title_font=dict(size=12, color=color),
                tickfont=dict(color="#9AAFC4"),
                showline=True, linewidth=1, linecolor=_borde, mirror=True,
                showgrid=True, gridcolor=_grid, zeroline=False
            )
        # ── GRÁFICO 1 — EVOLUCIÓN DIARIA ─────────────────
        st.markdown("---")
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.8rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.4);
                  text-transform:uppercase; margin-bottom:4px;'>
            Tendencia · Diario
        </p>""", unsafe_allow_html=True)
        fig1 = px.line(diario_temp, x="jornada_laboral", y="horas_efectivas_ajustadas")
        fig1.update_traces(
            line=dict(color="#4FC3F7", width=2.5),
            marker=dict(symbol="circle", color="#00B0FF", size=5,
                        line=dict(color="#4FC3F7", width=1)),
            mode="lines+markers",
            customdata=diario_temp[["fecha_larga", "trabajadores", "promedio_h_trabajador"]],
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Horas efectivas: <b>%{y:.1f} h</b><br>"
                "Trabajadores: <b>%{customdata[1]}</b><br>"
                "Promedio: <b>%{customdata[2]:.1f} h/persona</b>"
                "<extra></extra>"
            )
        )
        fig1.update_xaxes(**_xaxis(
            tickmode="array", tickvals=ticks["centro"],
            ticktext=ticks["label"], title_text=""
        ))
        fig1.update_yaxes(**_yaxis("Horas efectivas", "#90CAF9"))
        for anio in diario_temp["anio"].unique():
            sub = diario_temp[diario_temp["anio"] == anio]
            centro = sub["jornada_laboral"].min() + (
                sub["jornada_laboral"].max() - sub["jornada_laboral"].min()) / 2
            fig1.add_annotation(
                x=centro, y=-0.20, text=f"<b>{anio}</b>",
                showarrow=False, xref="x", yref="paper",
                font=dict(size=12, color="#7B9BB5")
            )
        fig1.update_layout(**_layout("EVOLUCIÓN DE HORAS EFECTIVAS POR DÍA"))
        fig1.update_layout(margin=dict(t=70, b=130, l=70, r=30))
        st.plotly_chart(fig1, use_container_width=True)
        # ── GRÁFICO 2 — HORAS POR SEMANA ─────────────────
        st.markdown("---")
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.8rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.4);
                  text-transform:uppercase; margin-bottom:4px;'>
            Tendencia · Semanal
        </p>""", unsafe_allow_html=True)
        fig2 = px.bar(
            semanal_temp, x="label", y="horas_efectivas",
            custom_data=["horas_extra", "trabajadores"]
        )
        fig2.update_traces(
            marker=dict(
                color=semanal_temp["horas_efectivas"],
                colorscale=[[0, "#1565C0"], [0.5, "#1E88E5"], [1, "#29B6F6"]],
                showscale=False
            ),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Horas efectivas: <b>%{y:.1f} h</b><br>"
                "Horas extra: <b>%{customdata[0]:.1f} h</b><br>"
                "Trabajadores: <b>%{customdata[1]}</b>"
                "<extra></extra>"
            )
        )
        fig2.update_xaxes(**_xaxis(title_text="", tickangle=-45,
                                   nticks=min(len(semanal_temp), 30)))
        fig2.update_yaxes(**_yaxis("Horas efectivas acumuladas", "#90CAF9"))
        fig2.update_layout(**_layout("HORAS EFECTIVAS ACUMULADAS POR SEMANA"), bargap=0.25)
        st.plotly_chart(fig2, use_container_width=True)
        # ── GRÁFICO 3 — CUMPLIMIENTO MENSUAL ─────────────
        st.markdown("---")
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.8rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.4);
                  text-transform:uppercase; margin-bottom:4px;'>
            Tendencia · Mensual
        </p>""", unsafe_allow_html=True)
        fig3 = px.line(
            mensual_temp, x="label", y="cumplimiento_pct",
            markers=True, custom_data=["horas_reales", "trabajadores"]
        )
        fig3.add_hline(
            y=100, line_dash="dot", line_color="rgba(129,199,132,0.45)",
            line_width=1.5, annotation_text="Meta 100%",
            annotation_font=dict(color="#81C784", size=11),
            annotation_position="top right"
        )
        colores_pts = [
            "#EF5350" if v < 80 else "#FFA726" if v < 95 else "#66BB6A"
            for v in mensual_temp["cumplimiento_pct"]
        ]
        fig3.update_traces(
            line=dict(color="#81C784", width=2.5),
            marker=dict(size=9, color=colores_pts,
                        line=dict(color="#0D1117", width=2)),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Cumplimiento: <b>%{y:.1f}%</b><br>"
                "Horas reales: <b>%{customdata[0]:.1f} h</b><br>"
                "Trabajadores: <b>%{customdata[1]}</b>"
                "<extra></extra>"
            )
        )
        fig3.update_xaxes(**_xaxis(title_text="", tickangle=-35))
        fig3.update_yaxes(**_yaxis("Cumplimiento (%)", "#A5D6A7"), ticksuffix="%")
        fig3.update_layout(**_layout("CUMPLIMIENTO MENSUAL DE HORAS"))
        st.plotly_chart(fig3, use_container_width=True)
# =========================================================
# TAB 2 — OPERATIVO DIARIO
# =========================================================
with tab2:
    tab_header("OPERATIVO DIARIO")
    fechas_disp = sorted(df_diario_f["jornada_laboral"].dropna().unique())
    if not fechas_disp:
        st.info("Sin datos para los filtros seleccionados.")
    else:
        # ── Filtro de rango de fechas ─────────────────────
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.45);
                  text-transform:uppercase; margin:0 0 6px 0;'>
            Filtro de fechas
        </p>""", unsafe_allow_html=True)
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            fecha_ini = st.date_input(
                "Desde",
                value=pd.Timestamp(fechas_disp[0]).date(),
                min_value=pd.Timestamp(fechas_disp[0]).date(),
                max_value=pd.Timestamp(fechas_disp[-1]).date(),
                key="tab2_desde"
            )
        with col_f2:
            fecha_fin = st.date_input(
                "Hasta",
                value=pd.Timestamp(fechas_disp[-1]).date(),
                min_value=pd.Timestamp(fechas_disp[0]).date(),
                max_value=pd.Timestamp(fechas_disp[-1]).date(),
                key="tab2_hasta"
            )
        df_tab2 = df_diario_f[
            (df_diario_f["jornada_laboral"].dt.date >= fecha_ini) &
            (df_diario_f["jornada_laboral"].dt.date <= fecha_fin)
        ]
        if df_tab2.empty:
            st.info("Sin datos para el rango de fechas seleccionado.")
        else:
            # ── KPIs del filtro ───────────────────────────
            st.markdown("---")
            r1, r2, r3, r4 = st.columns(4)
            with r1:
                st.metric("⏱ Horas Efectivas",
                          decimal_a_hhmm(df_tab2["horas_efectivas_ajustadas"].sum()))
            with r2:
                st.metric("☕ Horas Descanso",
                          decimal_a_hhmm(df_tab2["horas_descanso_ajustadas"].sum()))
            with r3:
                st.metric("✋ Total Marcaciones",
                          int(df_tab2["total_marcaciones"].sum()))
            with r4:
                st.metric("📊 Prom. h/día",
                          decimal_a_hhmm(df_tab2["horas_efectivas_ajustadas"].mean()))
            st.markdown("<div style='margin:16px 0'></div>", unsafe_allow_html=True)
            # ── Selector de vista ─────────────────────────
            vista_t2 = st.radio(
                "Vista",
                ["📅 Horario Semanal", "📋 Tabla de Datos"],
                horizontal=True,
                key="tab2_vista"
            )
            st.markdown("<div style='margin:10px 0'></div>", unsafe_allow_html=True)
            # ==================================================
            # VISTA 1 — HORARIO SEMANAL (como Excel)
            # ==================================================
            if vista_t2 == "📅 Horario Semanal":
                # Selector de semana
                semanas_disp = (
                    df_tab2[["anio", "semana"]]
                    .drop_duplicates()
                    .sort_values(["anio", "semana"])
                )
                semanas_disp["label"] = (
                    semanas_disp["anio"].astype(str) + " · Semana " +
                    semanas_disp["semana"].astype(str).str.zfill(2)
                )
                sem_sel = st.selectbox(
                    "Semana",
                    options=semanas_disp["label"].tolist(),
                    index=len(semanas_disp) - 1,
                    key="tab2_semana"
                )
                sem_row = semanas_disp[semanas_disp["label"] == sem_sel].iloc[0]
                df_sem = df_tab2[
                    (df_tab2["anio"] == sem_row["anio"]) &
                    (df_tab2["semana"] == sem_row["semana"])
                ].copy()
                if df_sem.empty:
                    st.info("Sin datos para esa semana.")
                else:
                    # Formatear columnas del pivot
                    _dias_abrev = {
                        1:"Lun", 2:"Mar", 3:"Mié",
                        4:"Jue", 5:"Vie", 6:"Sáb", 7:"Dom"
                    }
                    df_sem["entrada_fmt"] = df_sem["entrada"].dt.strftime("%H:%M").fillna("—")
                    df_sem["salida_fmt"]  = df_sem["salida"].dt.strftime("%H:%M").fillna("—")
                    df_sem["horas_fmt"]   = df_sem["horas_efectivas_ajustadas_hhmm"].fillna("—")
                    df_sem["dia_label"]   = (
                        df_sem["dia_semana_num"].map(_dias_abrev) + " " +
                        df_sem["jornada_laboral"].dt.strftime("%d/%m")
                    )
                    df_sem["celda"] = (
                        df_sem["entrada_fmt"] + " → " +
                        df_sem["salida_fmt"] + "  [" +
                        df_sem["horas_fmt"] + "]"
                    )
                    # Pivot
                    tabla_sem = df_sem.pivot_table(
                        index=["id_usuario", "tipo_usuario"],
                        columns="dia_label",
                        values="celda",
                        aggfunc="first"
                    ).reset_index()
                    tabla_sem.columns.name = None
                    # Ordenar columnas por fecha real
                    orden_dias = (
                        df_sem[["dia_label", "jornada_laboral"]]
                        .drop_duplicates()
                        .sort_values("jornada_laboral")["dia_label"]
                        .tolist()
                    )
                    cols_pivot = ["id_usuario", "tipo_usuario"] + [
                        c for c in orden_dias if c in tabla_sem.columns
                    ]
                    tabla_sem = tabla_sem[cols_pivot].fillna("—")
                    tabla_sem = tabla_sem.rename(columns={
                        "id_usuario":   "Colaborador",
                        "tipo_usuario": "Jornada"
                    })
                    tabla_sem["Jornada"] = tabla_sem["Jornada"].map(JORNADA_LABELS)
                    st.dataframe(tabla_sem, use_container_width=True, hide_index=True)
                    # Totales de la semana por colaborador
                    totales_sem = (
                        df_sem.groupby("id_usuario")
                        .agg(
                            dias_trabajados=("jornada_laboral", "count"),
                            horas_efectivas=("horas_efectivas_ajustadas", "sum"),
                            marcaciones=("total_marcaciones", "sum")
                        )
                        .reset_index()
                    )
                    totales_sem["horas_efectivas"] = totales_sem["horas_efectivas"].apply(decimal_a_hhmm)
                    totales_sem = totales_sem.rename(columns={
                        "id_usuario":      "Colaborador",
                        "dias_trabajados": "Días trabajados",
                        "horas_efectivas": "Horas efectivas",
                        "marcaciones":     "Total marcaciones"
                    })
                    with st.expander("📊 Resumen de semana por colaborador"):
                        st.dataframe(totales_sem, use_container_width=True, hide_index=True)
                    # Descarga
                    buf_sem = io.BytesIO()
                    with pd.ExcelWriter(buf_sem, engine="openpyxl") as _w:
                        tabla_sem.to_excel(_w, sheet_name="Horario", index=False)
                        totales_sem.to_excel(_w, sheet_name="Resumen", index=False)
                    st.download_button(
                        "↓  Descargar semana",
                        data=buf_sem.getvalue(),
                        file_name=f"Horario_{sem_sel.replace(' · ', '_')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
            # ==================================================
            # VISTA 2 — TABLA DE DATOS (columnas inteligentes)
            # ==================================================
            else:
                # Columnas siempre visibles
                COLS_SIEMPRE = [
                    "id_usuario", "jornada_laboral", "dia_semana",
                    "entrada", "salida",
                    "horas_trabajadas_hhmm",
                    "horas_descanso_hhmm",
                    "horas_efectivas_ajustadas_hhmm",
                    "total_marcaciones",
                    "incidencia_horas",
                    "tipo_usuario", "estado_usuario"
                ]
                # Columnas técnicas opcionales (expandibles)
                COLS_EXTRA = [
                    "porcentaje_jornada",
                    "incidencia_marcaciones",
                    "horas_descanso_ajustadas_hhmm",
                    "observacion_descanso",
                    "diferencia_descanso_hhmm",
                    "es_feriado",
                    "es_fin_semana",
                    "estado_asistencia",
                    "modo_verificacion",
                    "modo_marcacion",
                    "codigo_trabajo"
                ]
                # Todo lo demás: oculto (puro cálculo interno)
                cols_vis = [c for c in COLS_SIEMPRE if c in df_tab2.columns]
                cols_ext = [c for c in COLS_EXTRA  if c in df_tab2.columns]
                mostrar_extra = st.checkbox(
                    "🔍 Mostrar columnas técnicas adicionales", value=False, key="tab2_extra"
                )
                cols_mostrar = cols_vis + (cols_ext if mostrar_extra else [])
                df_vista = (
                    df_tab2[cols_mostrar]
                    .sort_values(["id_usuario", "jornada_laboral"])
                    .reset_index(drop=True)
                )
                st.dataframe(df_vista, use_container_width=True, hide_index=True)
                # Descarga
                buf_datos = io.BytesIO()
                df_vista.to_excel(buf_datos, index=False, engine="openpyxl")
                st.download_button(
                    "↓  Descargar tabla",
                    data=buf_datos.getvalue(),
                    file_name=f"Operativo_Diario_{fecha_hoy}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            # ── GRÁFICO: Horas por día ────────────────────
            st.markdown("---")
            st.markdown("""
            <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                      letter-spacing:3px; color:rgba(255,255,255,0.4);
                      text-transform:uppercase; margin-bottom:4px;'>
                Horas efectivas · Por día
            </p>""", unsafe_allow_html=True)
            chart_t2 = (
                df_tab2.groupby("jornada_laboral")
                .agg(
                    horas=("horas_efectivas_ajustadas", "sum"),
                    trabajadores=("id_usuario", "nunique")
                )
                .reset_index()
                .sort_values("jornada_laboral")
            )
            chart_t2["fecha_str"] = chart_t2["jornada_laboral"].dt.strftime("%d/%m")
            fig_t2 = px.bar(chart_t2, x="fecha_str", y="horas",
                            custom_data=["trabajadores"])
            fig_t2.update_traces(
                marker=dict(
                    color=chart_t2["horas"],
                    colorscale=[[0, "#1565C0"], [0.5, "#1E88E5"], [1, "#29B6F6"]],
                    showscale=False
                ),
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Horas efectivas: <b>%{y:.1f} h</b><br>"
                    "Trabajadores: <b>%{customdata[0]}</b>"
                    "<extra></extra>"
                )
            )
            fig_t2.update_xaxes(
                showline=True, linewidth=1, linecolor="#1E2A3A", mirror=True,
                showgrid=False, tickfont=dict(color="#9AAFC4"),
                title_text="", tickangle=-45
            )
            fig_t2.update_yaxes(
                title_text="Horas efectivas",
                title_font=dict(size=12, color="#90CAF9"),
                tickfont=dict(color="#9AAFC4"),
                showline=True, linewidth=1, linecolor="#1E2A3A", mirror=True,
                showgrid=True, gridcolor="rgba(255,255,255,0.06)", zeroline=False
            )
            fig_t2.update_layout(
                template="plotly_dark",
                plot_bgcolor="#0D1117", paper_bgcolor="#0D1117",
                font=dict(family="Rajdhani, Arial", color="#C9D6E3", size=13),
                title=dict(
                    text="HORAS EFECTIVAS POR DÍA",
                    x=0.5,
                    font=dict(size=17, family="Orbitron, Arial Black", color="#E8F0FF")
                ),
                margin=dict(t=70, b=80, l=70, r=30),
                hovermode="x unified",
                hoverlabel=dict(bgcolor="#1A2233", bordercolor="#3A6EA5",
                                font=dict(color="#E0EAFF", size=12)),
                bargap=0.3
            )
            st.plotly_chart(fig_t2, use_container_width=True)
# =========================================================
# TAB 3 — CONTROL SEMANAL
# =========================================================
# =========================================================
# TAB 3 — CONTROL SEMANAL
# =========================================================
with tab3:
    tab_header("CONTROL SEMANAL")
    if df_semanal_f.empty:
        st.info("Sin datos para los filtros seleccionados.")
    else:
        # ── Agregar por semana (para gráficos) ───────────
        sem_agg = (
            df_semanal_f
            .groupby(["anio", "semana"])
            .agg(
                horas_extra=("horas_extra", "sum"),
                horas_faltantes=("horas_faltantes", "sum"),
                horas_efectivas=("horas_efectivas_ajustadas_semana", "sum"),
                dias_trabajados=("dias_trabajados", "sum"),
                feriados=("dias_feriados_trabajados", "sum"),
                fines_semana=("dias_fin_semana_trabajados", "sum"),
                trabajadores=("id_usuario", "nunique")
            )
            .reset_index()
            .sort_values(["anio", "semana"])
        )
        sem_agg["label"] = (
            sem_agg["anio"].astype(str) + " · S" +
            sem_agg["semana"].astype(str).str.zfill(2)
        )
        # ── KPIs globales ─────────────────────────────────
        st.markdown("---")
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.metric("📈 Total Horas Extra",
                      decimal_a_hhmm(df_semanal_f["horas_extra"].sum()))
        with k2:
            st.metric("📉 Total Horas Faltantes",
                      decimal_a_hhmm(df_semanal_f["horas_faltantes"].sum()))
        with k3:
            st.metric("🗓️ Feriados Trabajados",
                      int(df_semanal_f["dias_feriados_trabajados"].sum()))
        with k4:
            st.metric("📅 Fines de Semana",
                      int(df_semanal_f["dias_fin_semana_trabajados"].sum()))
        st.markdown("<div style='margin:18px 0'></div>", unsafe_allow_html=True)
        # ── Estilos comunes ───────────────────────────────
        _bg3   = "#0D1117"
        _grid3 = "rgba(255,255,255,0.06)"
        _brd3  = "#1E2A3A"
        def _lay3(titulo):
            return dict(
                template="plotly_dark",
                plot_bgcolor=_bg3, paper_bgcolor=_bg3,
                font=dict(family="Rajdhani, Arial", color="#C9D6E3", size=13),
                title=dict(text=titulo, x=0.5,
                           font=dict(size=17, family="Orbitron, Arial Black",
                                     color="#E8F0FF")),
                margin=dict(t=70, b=80, l=70, r=30),
                hovermode="x unified",
                hoverlabel=dict(bgcolor="#1A2233", bordercolor="#3A6EA5",
                                font=dict(color="#E0EAFF", size=12))
            )
        def _xax3(**kw):
            return dict(showline=True, linewidth=1, linecolor=_brd3, mirror=True,
                        showgrid=False, tickfont=dict(color="#9AAFC4"), **kw)
        def _yax3(titulo, color):
            return dict(title_text=titulo, title_font=dict(size=12, color=color),
                        tickfont=dict(color="#9AAFC4"),
                        showline=True, linewidth=1, linecolor=_brd3, mirror=True,
                        showgrid=True, gridcolor=_grid3, zeroline=False)
        # ── GRÁFICO 1 — HORAS EXTRA ───────────────────────
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.4);
                  text-transform:uppercase; margin-bottom:4px;'>
            Horas extra · Por semana
        </p>""", unsafe_allow_html=True)
        fig_extra = px.bar(sem_agg, x="label", y="horas_extra",
                           custom_data=["trabajadores"])
        fig_extra.update_traces(
            marker=dict(
                color=sem_agg["horas_extra"],
                colorscale=[[0, "#E65100"], [0.5, "#FF6D00"], [1, "#FF8A65"]],
                showscale=False
            ),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Horas extra: <b>%{y:.1f} h</b><br>"
                "Trabajadores: <b>%{customdata[0]}</b>"
                "<extra></extra>"
            )
        )
        fig_extra.update_xaxes(**_xax3(title_text="", tickangle=-45,
                                       nticks=min(len(sem_agg), 30)))
        fig_extra.update_yaxes(**_yax3("Horas extra", "#FFAB91"))
        fig_extra.update_layout(**_lay3("HORAS EXTRA POR SEMANA"), bargap=0.25)
        st.plotly_chart(fig_extra, use_container_width=True)
        # ── GRÁFICO 2 — HORAS FALTANTES ──────────────────
        st.markdown("---")
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.4);
                  text-transform:uppercase; margin-bottom:4px;'>
            Horas faltantes · Por semana
        </p>""", unsafe_allow_html=True)
        fig_falt = px.bar(sem_agg, x="label", y="horas_faltantes",
                          custom_data=["trabajadores"])
        fig_falt.update_traces(
            marker=dict(
                color=sem_agg["horas_faltantes"],
                colorscale=[[0, "#B71C1C"], [0.5, "#E53935"], [1, "#EF9A9A"]],
                showscale=False
            ),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Horas faltantes: <b>%{y:.1f} h</b><br>"
                "Trabajadores: <b>%{customdata[0]}</b>"
                "<extra></extra>"
            )
        )
        fig_falt.update_xaxes(**_xax3(title_text="", tickangle=-45,
                                      nticks=min(len(sem_agg), 30)))
        fig_falt.update_yaxes(**_yax3("Horas faltantes", "#EF9A9A"))
        fig_falt.update_layout(**_lay3("HORAS FALTANTES POR SEMANA"), bargap=0.25)
        st.plotly_chart(fig_falt, use_container_width=True)
        # ── MINI-TABLA: Horas extra por colaborador ───────
        st.markdown("---")
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.4);
                  text-transform:uppercase; margin-bottom:4px;'>
            Resumen de horas extra por colaborador
        </p>""", unsafe_allow_html=True)
        col_s1, col_s2 = st.columns([2, 1])
        with col_s2:
            semanas_lista = sem_agg["label"].tolist()
            sem_mini = st.selectbox(
                "Semana de referencia",
                options=["Todas"] + semanas_lista,
                index=len(semanas_lista),
                key="tab3_sem_mini"
            )
        if sem_mini == "Todas":
            df_mini_src = df_semanal_f
        else:
            _row = sem_agg[sem_agg["label"] == sem_mini].iloc[0]
            df_mini_src = df_semanal_f[
                (df_semanal_f["anio"] == _row["anio"]) &
                (df_semanal_f["semana"] == _row["semana"])
            ]
        mini_tabla = (
            df_mini_src[df_mini_src["horas_extra"] > 0]
            .groupby(["id_usuario", "tipo_usuario"])
            .agg(
                semanas_con_extra=("semana", "nunique"),
                horas_extra_total=("horas_extra", "sum"),
                dias_trabajados=("dias_trabajados", "sum"),
                feriados_trabajados=("dias_feriados_trabajados", "sum"),
                fines_semana_trabajados=("dias_fin_semana_trabajados", "sum")
            )
            .reset_index()
            .sort_values("horas_extra_total", ascending=False)
        )
        mini_tabla["horas_extra_total"] = (
            mini_tabla["horas_extra_total"].apply(decimal_a_hhmm)
        )
        mini_tabla["tipo_usuario"] = mini_tabla["tipo_usuario"].map(JORNADA_LABELS)
        mini_tabla = mini_tabla.rename(columns={
            "id_usuario":             "Colaborador",
            "tipo_usuario":           "Jornada",
            "semanas_con_extra":      "Semanas c/ extra",
            "horas_extra_total":      "Horas extra",
            "dias_trabajados":        "Días trabajados",
            "feriados_trabajados":    "Feriados",
            "fines_semana_trabajados":"Fines de semana"
        })
        if mini_tabla.empty:
            st.info("No hay colaboradores con horas extra en el período seleccionado.")
        else:
            st.dataframe(mini_tabla, use_container_width=True, hide_index=True)
        # ── TABLA SEMANAL — columnas inteligentes ─────────
        st.markdown("---")
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.4);
                  text-transform:uppercase; margin-bottom:4px;'>
            Detalle semanal por colaborador
        </p>""", unsafe_allow_html=True)
        COLS_SEM_SIEMPRE = [
            "id_usuario",
            "tipo_usuario",
            "anio",
            "semana",
            "dias_trabajados",
            "horas_efectivas_ajustadas_semana",
            "horas_extra",
            "horas_faltantes",
            "cumplimiento_pct"
        ]
        COLS_SEM_EXTRA = [
            "estado_usuario",
            "mes",
            "dias_feriados_trabajados",
            "dias_fin_semana_trabajados",
            "incidencia_horas_semana",
            "porcentaje_jornada_semana"
        ]
        cols_sem_vis = [c for c in COLS_SEM_SIEMPRE if c in df_semanal_f.columns]
        cols_sem_ext = [c for c in COLS_SEM_EXTRA  if c in df_semanal_f.columns]
        mostrar_sem_extra = st.checkbox(
            "🔍 Mostrar columnas adicionales", value=False, key="tab3_extra"
        )
        cols_sem_mostrar = cols_sem_vis + (cols_sem_ext if mostrar_sem_extra else [])
        df_sem_vista = (
            df_semanal_f[cols_sem_mostrar]
            .sort_values(["id_usuario", "anio", "semana"])
            .reset_index(drop=True)
            .copy()
        )
        # Formatear para pantalla
        for _c in ["horas_efectivas_ajustadas_semana", "horas_extra", "horas_faltantes"]:
            if _c in df_sem_vista.columns:
                df_sem_vista[_c] = df_sem_vista[_c].apply(decimal_a_hhmm)
        if "cumplimiento_pct" in df_sem_vista.columns:
            df_sem_vista["cumplimiento_pct"] = (
                df_sem_vista["cumplimiento_pct"].apply(lambda x: f"{x:.1f}%")
            )
        if "tipo_usuario" in df_sem_vista.columns:
            df_sem_vista["tipo_usuario"] = df_sem_vista["tipo_usuario"].map(JORNADA_LABELS)
        st.dataframe(df_sem_vista, use_container_width=True, hide_index=True)
        # Descarga en Excel real
        buf_sem3 = io.BytesIO()
        df_semanal_f[cols_sem_mostrar].to_excel(
            buf_sem3, index=False, engine="openpyxl"
        )
        st.download_button(
            "↓  Descargar tabla semanal",
            data=buf_sem3.getvalue(),
            file_name=f"Control_Semanal_{fecha_hoy}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

# =========================================================
# TAB 4 — PRODUCTIVIDAD MENSUAL
# =========================================================
with tab4:
    tab_header("PRODUCTIVIDAD MENSUAL")
    if df_mensual_f.empty:
        st.info("Sin datos para los filtros seleccionados.")
    else:
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.4);
                  text-transform:uppercase; margin:0 0 6px 0;'>
            Filtro por colaborador
        </p>""", unsafe_allow_html=True)
        usuarios_mens = sorted(df_mensual_f["id_usuario"].unique().tolist())
        usuario_sel4 = st.multiselect(
            "Colaborador(es)", options=usuarios_mens,
            default=[], placeholder="Todos", key="tab4_usuario"
        )
        df_tab4 = (
            df_mensual_f[df_mensual_f["id_usuario"].isin(usuario_sel4)]
            if usuario_sel4 else df_mensual_f
        )
        _mes_corto4 = {
            1:"Ene", 2:"Feb", 3:"Mar", 4:"Abr", 5:"May", 6:"Jun",
            7:"Jul", 8:"Ago", 9:"Sep", 10:"Oct", 11:"Nov", 12:"Dic"
        }
        mes_agg = (
            df_tab4
            .groupby(["anio", "mes"])
            .agg(
                horas_teoricas  = ("horas_teoricas_mes",  "sum"),
                horas_reales    = ("horas_reales_mes",    "sum"),
                horas_extra     = ("horas_extra_mes",     "sum"),
                horas_faltantes = ("horas_faltantes_mes", "sum"),
                promedio_dia    = ("promedio_horas_dia",  "mean"),
                trabajadores    = ("id_usuario",          "nunique")
            )
            .reset_index()
            .sort_values(["anio", "mes"])
        )
        mes_agg["label"] = (
            mes_agg["mes"].map(_mes_corto4) + " " + mes_agg["anio"].astype(str)
        )
        st.markdown("---")
        k1, k2, k3, k4_col = st.columns(4)
        with k1:
            st.metric("📊 Horas Reales",
                      decimal_a_hhmm(df_tab4["horas_reales_mes"].sum()))
        with k2:
            st.metric("📋 Horas Teóricas",
                      decimal_a_hhmm(df_tab4["horas_teoricas_mes"].sum()))
        with k3:
            st.metric("📈 Horas Extra",
                      decimal_a_hhmm(df_tab4["horas_extra_mes"].sum()))
        with k4_col:
            st.metric("📉 Horas Faltantes",
                      decimal_a_hhmm(df_tab4["horas_faltantes_mes"].sum()))
        st.markdown("<div style='margin:18px 0'></div>", unsafe_allow_html=True)
        _bg4   = "#0D1117"
        _grid4 = "rgba(255,255,255,0.06)"
        _brd4  = "#1E2A3A"
        def _lay4(titulo):
            return dict(
                template="plotly_dark",
                plot_bgcolor=_bg4, paper_bgcolor=_bg4,
                font=dict(family="Rajdhani, Arial", color="#C9D6E3", size=13),
                title=dict(text=titulo, x=0.5,
                           font=dict(size=17, family="Orbitron, Arial Black",
                                     color="#E8F0FF")),
                margin=dict(t=70, b=80, l=70, r=30),
                hovermode="x unified",
                hoverlabel=dict(bgcolor="#1A2233", bordercolor="#3A6EA5",
                                font=dict(color="#E0EAFF", size=12))
            )
        def _xax4(**kw):
            return dict(
                showline=True, linewidth=1, linecolor=_brd4, mirror=True,
                showgrid=False, tickfont=dict(color="#9AAFC4"), **kw
            )
        def _yax4(titulo, color):
            return dict(
                title_text=titulo, title_font=dict(size=12, color=color),
                tickfont=dict(color="#9AAFC4"),
                showline=True, linewidth=1, linecolor=_brd4, mirror=True,
                showgrid=True, gridcolor=_grid4, zeroline=False
            )
        # GRÁFICO 1 — TEÓRICO vs REAL
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.4);
                  text-transform:uppercase; margin-bottom:4px;'>
            Horas teóricas vs reales · Por mes
        </p>""", unsafe_allow_html=True)
        mes_agg_long = mes_agg[["label", "horas_teoricas", "horas_reales"]].copy()
        mes_agg_long["horas_teoricas"] = mes_agg_long["horas_teoricas"].astype(float)
        mes_agg_long["horas_reales"]   = mes_agg_long["horas_reales"].astype(float)
        mes_agg_long = mes_agg_long.melt(
            id_vars="label",
            value_vars=["horas_teoricas", "horas_reales"],
            var_name="tipo", value_name="horas"
        )
        mes_agg_long["tipo"] = mes_agg_long["tipo"].map({
            "horas_teoricas": "Teóricas",
            "horas_reales":   "Reales"
        })
        fig_vsreal = px.bar(
            mes_agg_long, x="label", y="horas", color="tipo",
            barmode="group",
            color_discrete_map={"Teóricas": "#455A64", "Reales": "#29B6F6"}
        )
        fig_vsreal.update_traces(
            hovertemplate="<b>%{x}</b><br>%{fullData.name}: <b>%{y:.1f} h</b><extra></extra>"
        )
        fig_vsreal.update_xaxes(**_xax4(title_text="", tickangle=-35))
        fig_vsreal.update_yaxes(**_yax4("Horas", "#90CAF9"))
        fig_vsreal.update_layout(
            **_lay4("HORAS TEÓRICAS vs REALES POR MES"),
            bargap=0.2, bargroupgap=0.1,
            legend=dict(title_text="", orientation="h",
                        yanchor="bottom", y=1.02, xanchor="right", x=1,
                        font=dict(color="#C9D6E3"))
        )
        st.plotly_chart(fig_vsreal, use_container_width=True)
        # GRÁFICO 2 — PROMEDIO HORAS POR DÍA
        st.markdown("---")
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.4);
                  text-transform:uppercase; margin-bottom:4px;'>
            Promedio de horas por día · Por mes
        </p>""", unsafe_allow_html=True)
        fig_prom = px.line(
            mes_agg, x="label", y="promedio_dia",
            markers=True, custom_data=["trabajadores"]
        )
        fig_prom.update_traces(
            line=dict(color="#4FC3F7", width=2.5),
            marker=dict(size=8, color="#00B0FF",
                        line=dict(color="#4FC3F7", width=1.5)),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Prom. horas/día: <b>%{y:.2f} h</b><br>"
                "Trabajadores: <b>%{customdata[0]}</b>"
                "<extra></extra>"
            )
        )
        fig_prom.update_xaxes(**_xax4(title_text="", tickangle=-35))
        fig_prom.update_yaxes(**_yax4("Horas promedio por día", "#90CAF9"))
        fig_prom.update_layout(**_lay4("PROMEDIO DE HORAS POR DÍA"))
        st.plotly_chart(fig_prom, use_container_width=True)
        # GRÁFICO 3 — EXTRA Y FALTANTES
        st.markdown("---")
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.4);
                  text-transform:uppercase; margin-bottom:4px;'>
            Horas extra y faltantes · Por mes
        </p>""", unsafe_allow_html=True)
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            fig_ext4 = px.bar(mes_agg, x="label", y="horas_extra")
            fig_ext4.update_traces(
                marker=dict(
                    color=mes_agg["horas_extra"],
                    colorscale=[[0,"#E65100"],[0.5,"#FF6D00"],[1,"#FF8A65"]],
                    showscale=False
                ),
                hovertemplate=(
                    "<b>%{x}</b><br>Horas extra: <b>%{y:.1f} h</b><extra></extra>"
                )
            )
            fig_ext4.update_xaxes(**_xax4(title_text="", tickangle=-45))
            fig_ext4.update_yaxes(**_yax4("Horas extra", "#FFAB91"))
            fig_ext4.update_layout(**_lay4("HORAS EXTRA"), bargap=0.3)
            fig_ext4.update_layout(margin=dict(t=70, b=90, l=60, r=20))
            st.plotly_chart(fig_ext4, use_container_width=True)
        with col_g2:
            fig_flt4 = px.bar(mes_agg, x="label", y="horas_faltantes")
            fig_flt4.update_traces(
                marker=dict(
                    color=mes_agg["horas_faltantes"],
                    colorscale=[[0,"#B71C1C"],[0.5,"#E53935"],[1,"#EF9A9A"]],
                    showscale=False
                ),
                hovertemplate=(
                    "<b>%{x}</b><br>Horas faltantes: <b>%{y:.1f} h</b><extra></extra>"
                )
            )
            fig_flt4.update_xaxes(**_xax4(title_text="", tickangle=-45))
            fig_flt4.update_yaxes(**_yax4("Horas faltantes", "#EF9A9A"))
            fig_flt4.update_layout(**_lay4("HORAS FALTANTES"), bargap=0.3)
            fig_flt4.update_layout(margin=dict(t=70, b=90, l=60, r=20))
            st.plotly_chart(fig_flt4, use_container_width=True)
        # TABLA MENSUAL
        st.markdown("---")
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.4);
                  text-transform:uppercase; margin-bottom:4px;'>
            Detalle mensual por colaborador
        </p>""", unsafe_allow_html=True)
        COLS_MES_SIEMPRE = [
            "id_usuario", "tipo_usuario", "anio", "mes",
            "dias_trabajados", "horas_teoricas_mes", "horas_reales_mes",
            "horas_extra_mes", "horas_faltantes_mes",
            "promedio_horas_dia", "cumplimiento_pct"
        ]
        COLS_MES_EXTRA = [
            "estado_usuario", "feriados_trabajados", "fines_semana_trabajados",
            "semanas_trabajadas", "horas_semanales_efectivas",
            "semanas_equivalentes", "extra_pct", "faltante_pct"
        ]
        cols_mes_vis = [c for c in COLS_MES_SIEMPRE if c in df_tab4.columns]
        cols_mes_ext = [c for c in COLS_MES_EXTRA  if c in df_tab4.columns]
        mostrar_mes_extra = st.checkbox(
            "🔍 Mostrar columnas adicionales", value=False, key="tab4_extra"
        )
        cols_mes_mostrar = cols_mes_vis + (cols_mes_ext if mostrar_mes_extra else [])
        df_mes_vista = (
            df_tab4[cols_mes_mostrar]
            .sort_values(["id_usuario", "anio", "mes"])
            .reset_index(drop=True).copy()
        )
        for _c in ["horas_teoricas_mes", "horas_reales_mes", "horas_extra_mes",
                   "horas_faltantes_mes", "promedio_horas_dia",
                   "horas_semanales_efectivas"]:
            if _c in df_mes_vista.columns:
                df_mes_vista[_c] = df_mes_vista[_c].apply(decimal_a_hhmm)
        for _c in ["cumplimiento_pct", "extra_pct", "faltante_pct"]:
            if _c in df_mes_vista.columns:
                df_mes_vista[_c] = df_mes_vista[_c].apply(lambda x: f"{x:.1f}%")
        if "tipo_usuario" in df_mes_vista.columns:
            df_mes_vista["tipo_usuario"] = df_mes_vista["tipo_usuario"].map(JORNADA_LABELS)
        st.dataframe(df_mes_vista, use_container_width=True, hide_index=True)
        buf_mes4 = io.BytesIO()
        df_tab4[cols_mes_mostrar].to_excel(buf_mes4, index=False, engine="openpyxl")
        st.download_button(
            "↓  Descargar tabla mensual",
            data=buf_mes4.getvalue(),
            file_name=f"Productividad_Mensual_{fecha_hoy}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
# =========================================================
# TAB 5 — USUARIOS
# =========================================================
with tab5:
    tab_header("USUARIOS")
    if df_usuarios_f.empty:
        st.info("Sin datos para los filtros seleccionados.")
    else:
        st.markdown("""
        <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                  letter-spacing:3px; color:rgba(255,255,255,0.4);
                  text-transform:uppercase; margin:0 0 6px 0;'>
            Filtros del tab
        </p>""", unsafe_allow_html=True)
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            estado_sel5 = st.multiselect(
                "Estado",
                options=sorted(df_usuarios_f["estado_usuario"].dropna().unique()),
                default=[], placeholder="Todos", key="tab5_estado"
            )
        with col_f2:
            tipo_sel5 = st.multiselect(
                "Jornada",
                options=sorted(df_usuarios_f["tipo_usuario"].dropna().unique()),
                default=[], placeholder="Todas", key="tab5_tipo"
            )
        with col_f3:
            usuario_sel5 = st.multiselect(
                "Colaborador",
                options=sorted(df_usuarios_f["id_usuario"].dropna().unique()),
                default=[], placeholder="Todos", key="tab5_usuario"
            )
        df_tab5 = df_usuarios_f.copy()
        if estado_sel5:
            df_tab5 = df_tab5[df_tab5["estado_usuario"].isin(estado_sel5)]
        if tipo_sel5:
            df_tab5 = df_tab5[df_tab5["tipo_usuario"].isin(tipo_sel5)]
        if usuario_sel5:
            df_tab5 = df_tab5[df_tab5["id_usuario"].isin(usuario_sel5)]
        if df_tab5.empty:
            st.info("Sin resultados para los filtros seleccionados.")
        else:
            st.markdown("---")
            k1, k2, k3, k4 = st.columns(4)
            with k1:
                st.metric("👷 Colaboradores", df_tab5["id_usuario"].nunique())
            with k2:
                st.metric("✅ Activos",
                          df_tab5[df_tab5["estado_usuario"] == "activo"].shape[0])
            with k3:
                st.metric("⛔ Inactivos",
                          df_tab5[df_tab5["estado_usuario"] != "activo"].shape[0])
            with k4:
                st.metric("⏱ Prom. h/día",
                          decimal_a_hhmm(df_tab5["promedio_horas_dia"].mean()))
            st.markdown("<div style='margin:18px 0'></div>", unsafe_allow_html=True)
            _bg5   = "#0D1117"
            _grid5 = "rgba(255,255,255,0.06)"
            _brd5  = "#1E2A3A"
            def _lay5(titulo):
                return dict(
                    template="plotly_dark",
                    plot_bgcolor=_bg5, paper_bgcolor=_bg5,
                    font=dict(family="Rajdhani, Arial", color="#C9D6E3", size=13),
                    title=dict(text=titulo, x=0.5,
                               font=dict(size=17, family="Orbitron, Arial Black",
                                         color="#E8F0FF")),
                    margin=dict(t=70, b=80, l=180, r=30),
                    hovermode="y unified",
                    hoverlabel=dict(bgcolor="#1A2233", bordercolor="#3A6EA5",
                                    font=dict(color="#E0EAFF", size=12))
                )
            # SECCIÓN 1 — RANKING HORAS
            st.markdown("""
            <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                      letter-spacing:3px; color:rgba(255,255,255,0.4);
                      text-transform:uppercase; margin-bottom:4px;'>
                Ranking · Horas trabajadas
            </p>""", unsafe_allow_html=True)
            ranking_h = (
                df_tab5[["id_usuario", "tipo_usuario",
                          "total_horas_trabajadas", "meses_trabajados"]]
                .sort_values("total_horas_trabajadas", ascending=True)
                .copy()
            )
            ranking_h["tipo_label"] = ranking_h["tipo_usuario"].map(JORNADA_LABELS)
            ranking_h["horas_fmt"]  = ranking_h["total_horas_trabajadas"].apply(decimal_a_hhmm)
            fig_rank = px.bar(
                ranking_h,
                x="total_horas_trabajadas", y="id_usuario",
                orientation="h",
                custom_data=["tipo_label", "meses_trabajados", "horas_fmt"]
            )
            fig_rank.update_traces(
                marker=dict(
                    color=ranking_h["total_horas_trabajadas"],
                    colorscale=[[0,"#1565C0"],[0.5,"#1E88E5"],[1,"#29B6F6"]],
                    showscale=False
                ),
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Horas totales: <b>%{customdata[2]}</b><br>"
                    "Meses trabajados: <b>%{customdata[1]}</b><br>"
                    "Jornada: <b>%{customdata[0]}</b>"
                    "<extra></extra>"
                )
            )
            fig_rank.update_xaxes(
                title_text="Horas trabajadas totales",
                title_font=dict(size=12, color="#90CAF9"),
                tickfont=dict(color="#9AAFC4"),
                showline=True, linewidth=1, linecolor=_brd5, mirror=True,
                showgrid=True, gridcolor=_grid5, zeroline=False
            )
            fig_rank.update_yaxes(
                title_text="",
                tickfont=dict(color="#C9D6E3", size=12),
                showline=True, linewidth=1, linecolor=_brd5, mirror=True,
                showgrid=False
            )
            fig_rank.update_layout(
                **_lay5("RANKING DE HORAS TRABAJADAS"),
                height=max(350, len(ranking_h) * 38)
            )
            st.plotly_chart(fig_rank, use_container_width=True)
            # SECCIÓN 2 — DÍAS SIN MARCAR
            st.markdown("---")
            st.markdown("""
            <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                      letter-spacing:3px; color:rgba(255,255,255,0.4);
                      text-transform:uppercase; margin-bottom:4px;'>
                Inactividad · Días sin marcar
            </p>""", unsafe_allow_html=True)
            dias_sin = (
                df_tab5[df_tab5["dias_sin_marcar"] > 0]
                [["id_usuario", "tipo_usuario", "estado_usuario",
                  "dias_sin_marcar", "ultima_marcacion"]]
                .sort_values("dias_sin_marcar", ascending=True)
                .copy()
            )
            if dias_sin.empty:
                st.success("Todos los colaboradores tienen marcaciones recientes.")
            else:
                dias_sin["tipo_label"] = dias_sin["tipo_usuario"].map(JORNADA_LABELS)
                dias_sin["color_val"]  = dias_sin["dias_sin_marcar"].apply(
                    lambda x: "#EF5350" if x > 30 else "#FFA726" if x > 7 else "#66BB6A"
                )
                fig_dias = px.bar(
                    dias_sin,
                    x="dias_sin_marcar", y="id_usuario",
                    orientation="h",
                    custom_data=["estado_usuario", "tipo_label", "ultima_marcacion"]
                )
                fig_dias.update_traces(
                    marker_color=dias_sin["color_val"],
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        "Días sin marcar: <b>%{x}</b><br>"
                        "Última marcación: <b>%{customdata[2]}</b><br>"
                        "Estado: <b>%{customdata[0]}</b><br>"
                        "Jornada: <b>%{customdata[1]}</b>"
                        "<extra></extra>"
                    )
                )
                fig_dias.update_xaxes(
                    title_text="Días sin marcar",
                    title_font=dict(size=12, color="#EF9A9A"),
                    tickfont=dict(color="#9AAFC4"),
                    showline=True, linewidth=1, linecolor=_brd5, mirror=True,
                    showgrid=True, gridcolor=_grid5, zeroline=False
                )
                fig_dias.update_yaxes(
                    title_text="",
                    tickfont=dict(color="#C9D6E3", size=12),
                    showline=True, linewidth=1, linecolor=_brd5, mirror=True,
                    showgrid=False
                )
                fig_dias.update_layout(
                    **_lay5("COLABORADORES CON INACTIVIDAD"),
                    height=max(300, len(dias_sin) * 38)
                )
                fig_dias.add_vline(x=7,  line_dash="dot",
                                   line_color="rgba(255,167,38,0.5)",
                                   annotation_text="7 días",
                                   annotation_font=dict(color="#FFA726", size=11))
                fig_dias.add_vline(x=30, line_dash="dot",
                                   line_color="rgba(239,83,80,0.5)",
                                   annotation_text="30 días",
                                   annotation_font=dict(color="#EF5350", size=11))
                st.plotly_chart(fig_dias, use_container_width=True)
            # SECCIÓN 3 — INACTIVOS
            st.markdown("---")
            st.markdown("""
            <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                      letter-spacing:3px; color:rgba(255,255,255,0.4);
                      text-transform:uppercase; margin-bottom:4px;'>
                Colaboradores inactivos
            </p>""", unsafe_allow_html=True)
            df_inact = df_tab5[df_tab5["estado_usuario"] != "activo"][[
                "id_usuario", "tipo_usuario", "estado_usuario",
                "ultima_marcacion", "dias_sin_marcar",
                "total_dias_trabajados", "meses_trabajados"
            ]].copy()
            if df_inact.empty:
                st.success("No hay colaboradores inactivos en el filtro actual.")
            else:
                df_inact["tipo_usuario"] = df_inact["tipo_usuario"].map(JORNADA_LABELS)
                st.dataframe(df_inact, use_container_width=True, hide_index=True)
            # SECCIÓN 4 — TABLA COMPLETA
            st.markdown("---")
            st.markdown("""
            <p style='font-family:"Rajdhani",sans-serif; font-size:0.78rem;
                      letter-spacing:3px; color:rgba(255,255,255,0.4);
                      text-transform:uppercase; margin-bottom:4px;'>
                Tabla de colaboradores
            </p>""", unsafe_allow_html=True)
            COLS_USR_SIEMPRE = [
                "id_usuario", "tipo_usuario", "estado_usuario",
                "dias_sin_marcar", "total_dias_trabajados",
                "total_horas_trabajadas", "promedio_horas_dia", "meses_trabajados"
            ]
            COLS_USR_EXTRA = [
                "promedio_horas_mes", "primera_marcacion", "ultima_marcacion"
            ]
            cols_usr_vis = [c for c in COLS_USR_SIEMPRE if c in df_tab5.columns]
            cols_usr_ext = [c for c in COLS_USR_EXTRA  if c in df_tab5.columns]
            mostrar_usr_extra = st.checkbox(
                "🔍 Mostrar columnas adicionales", value=False, key="tab5_extra"
            )
            cols_usr_mostrar = cols_usr_vis + (cols_usr_ext if mostrar_usr_extra else [])
            df_usr_vista = (
                df_tab5[cols_usr_mostrar]
                .sort_values("total_horas_trabajadas", ascending=False)
                .reset_index(drop=True).copy()
            )
            for _c in ["total_horas_trabajadas", "promedio_horas_dia",
                       "promedio_horas_mes"]:
                if _c in df_usr_vista.columns:
                    df_usr_vista[_c] = df_usr_vista[_c].apply(decimal_a_hhmm)
            if "tipo_usuario" in df_usr_vista.columns:
                df_usr_vista["tipo_usuario"] = (
                    df_usr_vista["tipo_usuario"].map(JORNADA_LABELS)
                )
            st.dataframe(df_usr_vista, use_container_width=True, hide_index=True)
            buf_usr5 = io.BytesIO()
            df_tab5[cols_usr_mostrar].to_excel(
                buf_usr5, index=False, engine="openpyxl"
            )
            st.download_button(
                "↓  Descargar tabla usuarios",
                data=buf_usr5.getvalue(),
                file_name=f"Usuarios_{fecha_hoy}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )