#!/usr/bin/env python3
"""
GENERADOR DE PÓSTER METABÓLICO INTEGRADO AMPLIADO (1200 × 900 mm) - VERSIÓN V3
================================================================================
Mejoras implementadas según retroalimentación:
1. Torrente vascular continuo de X=-760 a X=6560 a Y=350..418 px.
2. Banda Izquierda:
   - Vía 18: Digestión de lípidos (micela mixta, enterocito con borde en cepillo, REL, Golgi, quilomicrón y linfa).
   - Vía 19: Tejido adiposo con gota lipídica y cascada secuencial lipolítica completa con estructuras químicas:
     TAG ➔ ATGL ➔ DAG + 1º AG ➔ HSL ➔ 2-MAG + 2º AG ➔ MGL ➔ Glicerol + 3º AG.
   - Vía 20: Músculo esquelético con anatomía científica del sarcómero estriado en contracción (líneas Z, actina, miosina, túbulo T)
     y acoplamiento con Cori (lactato) y Cahill (alanina).
   - Vía 21: Cerebro y sistema nervioso con dibujo anatómico del encéfalo (hemisferio, cerebelo) y neurona multipolar mielinizada,
     con transporte de glucosa (GLUT1/3) y adaptación a cetonas (MCT) sin muros de texto.
3. Banda Derecha:
   - Vía 22: Lipoproteínas plasmáticas (VLDL, LDL, LDLR, HDL, SR-B1).
   - Vía 23: Biosíntesis de TAG y Fosfolípidos (Kennedy: G3P ➔ LPA ➔ PA ➔ DAG ➔ TAG / PC).
   - Vía 24: Biosíntesis de aminoácidos no esenciales (Ala, Ser, Gly, Cys, Asp, Asn, Glu, Gln, Pro, Tyr).
   - Vía 25: Conmutador visual de estados metabólicos.
4. Actualización de la leyenda institucional:
   - Vías metabólicas reorganizadas en 3 columnas equilibradas (1-8, 9-16, 17-25).
   - Título cambiado de 'CÓDIGO DE COLORES EDITORIAL:' a 'CÓDIGO DE COLORES:'.
5. Calibración geométrica de offsets para eliminar solapamientos.
"""

import base64
import os
import re
import shutil
import subprocess
import sys

DIR_SCRIPT = os.path.dirname(os.path.abspath(__file__))
DIR_BASE = os.path.dirname(DIR_SCRIPT)
DIR_HTML = os.path.join(DIR_BASE, "versiones_html")
DIR_IMPRESION = os.path.join(DIR_BASE, "versiones_impresion")

sys.path.append(DIR_SCRIPT)
import estructuras_ampliacion as ea
from interactividad_html import construir_html_mapa_ampliado

sys.path.append(os.path.join(DIR_BASE, "04_NITROGENO_Y_AMINOACIDOS", "via_13_transaminacion_y_desaminacion"))
import estructuras_aminoacidos as eaa

sys.path.append(os.path.join(DIR_BASE, "04_NITROGENO_Y_AMINOACIDOS", "via_12b_destinos_esqueletos_carbonados"))
import estructuras_destinos_aa as eda

RUTA_ORIGINAL_HTML = os.path.join(DIR_HTML, "prueba_visual_integrada_conectada.html")
RUTA_OUT_HTML = os.path.join(DIR_SCRIPT, "mapa_cartulina_ampliado.html")
RUTA_OUT_SVG = os.path.join(DIR_SCRIPT, "mapa_cartulina_ampliado.svg")
RUTA_OUT_PDF = os.path.join(DIR_SCRIPT, "mapa_cartulina_ampliado.pdf")
RUTA_OUT_PNG = os.path.join(DIR_SCRIPT, "mapa_cartulina_ampliado_preview.png")
RUTA_COPIA_PDF = os.path.join(DIR_IMPRESION, "mapa_metabolico_integrado_ampliado_120x90cm.pdf")


def cargar_fuentes_base64():
    """Genera reglas @font-face con archivos woff2 incrustados en base64 si existen."""
    d_inter = "/tmp/fonts_install/node_modules/@fontsource/inter/files"
    d_mono = "/tmp/fonts_install/node_modules/@fontsource/jetbrains-mono/files"
    css_fonts = []

    for w in [400, 600, 700, 800, 900]:
        fpath = os.path.join(d_inter, f"inter-latin-{w}-normal.woff2")
        if os.path.exists(fpath):
            with open(fpath, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            css_fonts.append(f"""
@font-face {{
  font-family: 'Inter';
  font-style: normal;
  font-weight: {w};
  font-display: swap;
  src: url('data:font/woff2;charset=utf-8;base64,{b64}') format('woff2');
}}""")

    for w in [600, 700, 800]:
        fpath = os.path.join(d_mono, f"jetbrains-mono-latin-{w}-normal.woff2")
        if os.path.exists(fpath):
            with open(fpath, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            css_fonts.append(f"""
@font-face {{
  font-family: 'JetBrains Mono';
  font-style: normal;
  font-weight: {w};
  font-display: swap;
  src: url('data:font/woff2;charset=utf-8;base64,{b64}') format('woff2');
}}""")

    return "\n".join(css_fonts)


# =============================================================================
# FUNCIONES AUXILIARES DE RENDERIZADO VISUAL
# =============================================================================

def badge_via(n, x, y, id_badge=None, color="#0284c7"):
    bid = id_badge or f"badge_via_{str(n).replace(' ', '_')}"
    return f"""
    <g id="{bid}" class="badge-via" transform="translate({x}, {y})">
      <circle cx="0" cy="0" r="14" fill="{color}" stroke="#ffffff" stroke-width="2.2" />
      <text x="0" y="5" fill="#ffffff" font-size="11.5" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">{n}</text>
    </g>
    """

def encabezado_via(x, y, n, titulo, subtitulo="", color="#0284c7"):
    sub = f'<text x="{x + 36}" y="{y + 19}" fill="#64748b" font-size="11" font-weight="700" font-family="\'Inter\', sans-serif">{subtitulo}</text>' if subtitulo else ""
    return f"""
    <g class="encabezado-seccion">
      {badge_via(n, x + 14, y + 2, color=color)}
      <text x="{x + 36}" y="{y + 2}" fill="{color}" font-size="15.5" font-weight="900" font-family="'Inter', sans-serif" letter-spacing="0.5">{titulo}</text>
      {sub}
    </g>
    """

def nodo_libre(x, y, nombre, carbonos, svg_mol, id_nodo="", text_right=True, dx=180, dy=24, detalle="", formula=""):
    txt_formula = f'<text x="{dx}" y="{dy + 17}" fill="#ea580c" font-size="11" font-weight="700" font-family="\'JetBrains Mono\', monospace">[{carbonos}] {formula}</text>'
    txt_det = f'<text x="{dx}" y="{dy + 34}" fill="#64748b" font-size="9.5" font-weight="600" font-family="\'Inter\', sans-serif">{detalle}</text>' if detalle else ""
    return f"""
    <g id="{id_nodo}" class="nodo-metabolito-libre" transform="translate({x}, {y})">
      <g>{svg_mol}</g>
      <text x="{dx}" y="{dy}" fill="#0f172a" font-size="14.5" font-weight="800" font-family="'Inter', sans-serif">{nombre}</text>
      {txt_formula}
      {txt_det}
    </g>
    """

def reaccion_flecha(x, y, h, enzima, entra="", sale="", ec="", color="#ea580c", text_dx=14, reversible=False, curvas_side="left", text_anchor="start", id_rx=""):
    curvas = ""
    if curvas_side == "left":
        if entra:
            curvas += f"""
            <path d="M -60 6 Q -20 6 -4 16" fill="none" stroke="#dc2626" stroke-width="1.8" marker-end="url(#arrowRed)"/>
            <text x="-66" y="9" fill="#dc2626" font-size="10" font-weight="800" font-family="'Inter', sans-serif" text-anchor="end">{entra}</text>
            """
        if sale:
            curvas += f"""
            <path d="M -4 20 Q -20 30 -60 30" fill="none" stroke="#059669" stroke-width="1.8" marker-end="url(#arrowGreen)"/>
            <text x="-66" y="34" fill="#059669" font-size="10" font-weight="800" font-family="'Inter', sans-serif" text-anchor="end">{sale}</text>
            """
    else:
        if entra:
            curvas += f"""
            <path d="M 60 6 Q 20 6 4 16" fill="none" stroke="#dc2626" stroke-width="1.8" marker-end="url(#arrowRed)"/>
            <text x="66" y="9" fill="#dc2626" font-size="10" font-weight="800" font-family="'Inter', sans-serif" text-anchor="start">{entra}</text>
            """
        if sale:
            curvas += f"""
            <path d="M 4 20 Q 20 30 60 30" fill="none" stroke="#059669" stroke-width="1.8" marker-end="url(#arrowGreen)"/>
            <text x="66" y="34" fill="#059669" font-size="10" font-weight="800" font-family="'Inter', sans-serif" text-anchor="start">{sale}</text>
            """
    
    if reversible:
        lineas = f"""
        <line x1="-3" y1="0" x2="-3" y2="{h}" stroke="{color}" stroke-width="2" marker-end="url(#arrowFlow)"/>
        <line x1="3" y1="{h}" x2="3" y2="0" stroke="{color}" stroke-width="2" marker-end="url(#arrowFlow)"/>
        """
    else:
        lineas = f"""<line x1="0" y1="0" x2="0" y2="{h}" stroke="{color}" stroke-width="2.6" marker-end="url(#arrowFlow)"/>"""
        
    anchor_attr = f'text-anchor="{text_anchor}"' if text_anchor != "start" else ""
    txt_ec = f'<text x="{text_dx}" y="{h//2 + 18}" fill="#64748b" font-size="9" font-family="\'JetBrains Mono\', monospace" {anchor_attr}>{ec}</text>' if ec else ""
    id_attr = f'id="{id_rx}"' if id_rx else ""
    return f"""
    <g {id_attr} class="reaccion-paso" transform="translate({x}, {y})">
      {lineas}
      {curvas}
      <text x="{text_dx}" y="{h//2 + 4}" fill="#0f172a" font-size="12" font-weight="800" font-family="'Inter', sans-serif" {anchor_attr}>{enzima}</text>
      {txt_ec}
    </g>
    """


# =============================================================================
# CONSTRUCCIÓN DE LAS BANDAS LATERALES Y CAPAS AMBIENTALES
# =============================================================================

def construir_fondo_izquierdo():
    """Fondo ambiental continuo a la izquierda con torrente vascular alineado a Y=350..418 px."""
    return f"""
    <g id="print_fondo_izq">
      <rect x="-760" y="0" width="760.5" height="5120" fill="url(#gradCitosolUnificado)" />

      <!-- Citoesqueleto y microfilamentos -->
      <g fill="none" stroke="#cbd5e1" opacity="0.3">
        <path d="M -760 480 Q -380 450 60 480" stroke-width="2.5" stroke-dasharray="16 12" />
        <path d="M -760 1120 Q -380 1160 60 1120" stroke-width="2" stroke-dasharray="12 14" />
        <path d="M -760 1880 Q -380 1840 60 1880" stroke-width="2.2" stroke-dasharray="14 10" />
        <path d="M -760 2680 Q -380 2720 60 2680" stroke-width="2" stroke-dasharray="12 12" />
        <path d="M -760 3580 Q -380 3540 60 3580" stroke-width="2.2" stroke-dasharray="14 10" />
      </g>

      <!-- Extensión del vientre muscular superior X: [-760, 0], Y: [12, 340] -->
      <rect x="-760" y="12" width="760.5" height="328" fill="url(#gradVientreMuscular)" stroke="#9f1239" stroke-width="3" />
      <g fill="none" stroke="#f43f5e" opacity="0.18" stroke-dasharray="14 10">
        <line x1="-760" y1="90" x2="0" y2="90" stroke-width="2"/>
        <line x1="-760" y1="180" x2="0" y2="180" stroke-width="2"/>
        <line x1="-760" y1="270" x2="0" y2="270" stroke-width="2"/>
      </g>

      <!-- TORRENTE VASCULAR CONTINUO IZQUIERDO (ALINEADO A Y = 350..418 PX) -->
      <path d="M -760 350 L 0.5 350 L 0.5 418 C -250 415, -500 418, -760 418 Z" fill="url(#print_gradPlasma)" />
      
      <!-- Corriente de plasma laminar continua -->
      <g fill="none" stroke="#ef4444" opacity="0.3" stroke-linecap="round">
        <path d="M -760 366 Q -380 374 0 366" stroke-width="2.5" stroke-dasharray="25 15" />
        <path d="M -760 384 Q -380 392 0 384" stroke-width="3" stroke-dasharray="35 20" />
        <path d="M -760 402 Q -380 410 0 402" stroke-width="2" stroke-dasharray="20 18" />
      </g>

      <!-- Eritrocitos bicóncavos -->
      <g opacity="0.88">
        <g transform="translate(-620, 384) rotate(-14)">
          <ellipse cx="0" cy="0" rx="26" ry="17" fill="url(#gradEritrocito)" stroke="#7f1d1d" stroke-width="1.8" />
          <ellipse cx="0" cy="0" rx="14" ry="8" fill="url(#gradEritrocitoCentro)" opacity="0.75" />
        </g>
        <g transform="translate(-410, 376) rotate(16)">
          <ellipse cx="0" cy="0" rx="24" ry="15" fill="url(#gradEritrocito)" stroke="#7f1d1d" stroke-width="1.6" />
          <ellipse cx="0" cy="0" rx="12" ry="7" fill="url(#gradEritrocitoCentro)" opacity="0.7" />
        </g>
        <g transform="translate(-190, 388) rotate(-8)">
          <ellipse cx="0" cy="0" rx="25" ry="16" fill="url(#gradEritrocito)" stroke="#7f1d1d" stroke-width="1.8" />
          <ellipse cx="0" cy="0" rx="13" ry="8" fill="url(#gradEritrocitoCentro)" opacity="0.75" />
        </g>
      </g>

      <!-- Membrana plasmática bicapa continua izquierda -->
      <path d="M -760 418 C -500 418, -250 414.7, 0 418 L 15 418.33" fill="none" stroke="#0284c7" stroke-width="10" stroke-linecap="round" />
      <path d="M -760 428 C -500 428, -250 424.7, 0 428 L 15 428.33" fill="none" stroke="#38bdf8" stroke-width="4" stroke-linecap="round" />
    </g>
    """


def construir_fondo_derecho():
    """Fondo ambiental continuo a la derecha con torrente vascular alineado a Y=350..418 px."""
    return f"""
    <g id="print_fondo_der">
      <rect x="5800" y="0" width="760" height="5120" fill="url(#gradCitosolUnificado)" />

      <!-- Citoesqueleto y microfilamentos -->
      <g fill="none" stroke="#cbd5e1" opacity="0.3">
        <path d="M 5800 480 Q 6180 510 6560 480" stroke-width="2.5" stroke-dasharray="16 12" />
        <path d="M 5800 1120 Q 6180 1080 6560 1120" stroke-width="2" stroke-dasharray="12 14" />
        <path d="M 5800 1880 Q 6180 1920 6560 1880" stroke-width="2.2" stroke-dasharray="14 10" />
        <path d="M 5800 2680 Q 6180 2640 6560 2680" stroke-width="2" stroke-dasharray="12 12" />
        <path d="M 5800 3580 Q 6180 3620 6560 3580" stroke-width="2.2" stroke-dasharray="14 10" />
      </g>

      <!-- Extensión vascular superior derecha -->
      <rect x="5800" y="12" width="760" height="328" fill="url(#gradVientreMuscular)" stroke="#9f1239" stroke-width="3" />

      <!-- TORRENTE VASCULAR CONTINUO DERECHO (ALINEADO A Y = 350..418 PX) -->
      <path d="M 5800 350 L 6560 350 L 6560 418 C 6350 418, 6050 418, 5800 418 Z" fill="url(#print_gradPlasma)" />

      <!-- Corriente de plasma laminar continua -->
      <g fill="none" stroke="#ef4444" opacity="0.3" stroke-linecap="round">
        <path d="M 5800 366 Q 6180 374 6560 366" stroke-width="2.5" stroke-dasharray="25 15" />
        <path d="M 5800 384 Q 6180 392 6560 384" stroke-width="3" stroke-dasharray="35 20" />
        <path d="M 5800 402 Q 6180 410 6560 402" stroke-width="2" stroke-dasharray="20 18" />
      </g>

      <!-- Eritrocitos bicóncavos -->
      <g opacity="0.88">
        <g transform="translate(5980, 382) rotate(14)">
          <ellipse cx="0" cy="0" rx="25" ry="16" fill="url(#gradEritrocito)" stroke="#7f1d1d" stroke-width="1.8" />
          <ellipse cx="0" cy="0" rx="13" ry="8" fill="url(#gradEritrocitoCentro)" opacity="0.75" />
        </g>
        <g transform="translate(6240, 376) rotate(-12)">
          <ellipse cx="0" cy="0" rx="24" ry="15" fill="url(#gradEritrocito)" stroke="#7f1d1d" stroke-width="1.6" />
          <ellipse cx="0" cy="0" rx="12" ry="7" fill="url(#gradEritrocitoCentro)" opacity="0.7" />
        </g>
        <g transform="translate(6460, 386) rotate(10)">
          <ellipse cx="0" cy="0" rx="25" ry="16" fill="url(#gradEritrocito)" stroke="#7f1d1d" stroke-width="1.8" />
          <ellipse cx="0" cy="0" rx="13" ry="8" fill="url(#gradEritrocitoCentro)" opacity="0.75" />
        </g>
      </g>

      <!-- Membrana plasmática bicapa continua derecha -->
      <path d="M 5770 431.4 C 5960 431.4, 6250 424, 6560 418" fill="none" stroke="#0284c7" stroke-width="10" stroke-linecap="round" />
      <path d="M 5770 441.4 C 5960 441.4, 6250 434, 6560 428" fill="none" stroke="#38bdf8" stroke-width="4" stroke-linecap="round" />
    </g>
    """


# =============================================================================
# CONTENIDOS METABÓLICOS DE LA BANDA IZQUIERDA
# =============================================================================

def construir_banda_izquierda():
    """Genera las rutas, estructuras y esquemas anatómicos de la banda izquierda (X in [-760, 0])."""
    p = ['<g id="ampliacion_tematica_izquierda">']

    # -------------------------------------------------------------------------
    # VÍA 18: DIGESTIÓN Y ABSORCIÓN DE LÍPIDOS DIETARIOS
    # -------------------------------------------------------------------------
    p.append('<g id="ruta_digestion_lipidos" class="ruta-metabolica">')
    p.append(encabezado_via(-710, 480, 18, "DIGESTIÓN Y TRANSPORTE DE LÍPIDOS DIETARIOS", "Luz intestinal • Emulsión micelar • Enterocito • Linfa quilífera", color="#0d9488"))

    # Micela mixta y lipasa pancreática
    p.append(ea.esquema_micela_mixta(cx=-520, cy=610, radio=66))
    
    p.append("""
    <g id="rx_lipasa_pancreatica" transform="translate(-360, 560)">
      <rect x="0" y="0" width="260" height="92" rx="8" fill="#f0fdfa" stroke="#0d9488" stroke-width="2"/>
      <text x="130" y="22" font-family="'Inter', sans-serif" font-size="12" font-weight="900" fill="#0f766e" text-anchor="middle">LIPASA PANCREÁTICA</text>
      <text x="130" y="38" font-family="'JetBrains Mono', monospace" font-size="9.5" font-weight="700" fill="#134e4a" text-anchor="middle">EC 3.1.1.3 + Colipasa</text>
      <line x1="15" y1="46" x2="245" y2="46" stroke="#ccfbf1" stroke-width="1.5"/>
      <text x="130" y="64" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">TAG + 2 H₂O ➔</text>
      <text x="130" y="80" font-family="'Inter', sans-serif" font-size="11" font-weight="900" fill="#ea580c" text-anchor="middle">2-MAG + 2 Ácidos Grasos</text>
    </g>
    """)

    # Enterocito anatómico
    p.append(ea.esquema_enterocito(x=-690, y=720, w=620, h=360))

    # Quilomicrón naciente (TAG exógenos) + 3 pasos vasculares de la Vía Exógena
    p.append(ea.esquema_lipoproteina(
        cx=-652, cy=1178, radio=56,
        tipo="QUILOMICRÓN",
        apoproteina="ApoB-48",
        color_apo="#dc2626",
        nucleo="Núcleo: TAG exógenos",
        monocapa="Dieta · >85% TAG",
        color_nucleo="#ea580c",
        fill_nucleo="#ffedd5",
    ))

    # Tarjeta con los 3 pasos vasculares de la Vía Exógena (Sangre -> Capilares -> Hígado)
    p.append("""
    <g id="via_exogena_quilomicron_pasos" transform="translate(-578, 1094)">
      <rect x="0" y="0" width="318" height="164" rx="10" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.8"/>
      <rect x="10" y="8" width="298" height="20" rx="6" fill="#0d9488"/>
      <text x="159" y="21.5" font-family="'Inter', sans-serif" font-size="9.2" font-weight="900" fill="#ffffff" text-anchor="middle">VÍA EXÓGENA EN SANGRE (QUILOMICRÓN ➔ HÍGADO)</text>

      <text x="12" y="45" font-family="'Inter', sans-serif" font-size="8.8" font-weight="800" fill="#0f766e">1. Préstamo desde HDL:</text>
      <text x="12" y="57" font-family="'Inter', sans-serif" font-size="8.2" font-weight="600" fill="#0f172a">En sangre recibe <tspan font-weight="800" fill="#059669">Apo C-II</tspan> y <tspan font-weight="800" fill="#7c3aed">Apo E</tspan> desde las HDL.</text>

      <text x="12" y="75" font-family="'Inter', sans-serif" font-size="8.8" font-weight="800" fill="#1d4ed8">2. Descarga en capilares (LPL):</text>
      <text x="12" y="87" font-family="'Inter', sans-serif" font-size="8.2" font-weight="600" fill="#0f172a"><tspan font-weight="800" fill="#059669">Apo C-II</tspan> activa la <tspan font-weight="800" fill="#1d4ed8">LPL</tspan> endotelial (músculo, corazón,</text>
      <text x="12" y="99" font-family="'Inter', sans-serif" font-size="8.2" font-weight="600" fill="#0f172a">adiposo) ➔ libera <tspan font-weight="800" fill="#ea580c">AG libres + glicerol</tspan>.</text>

      <text x="12" y="117" font-family="'Inter', sans-serif" font-size="8.8" font-weight="800" fill="#7c3aed">3. Retorno al hígado (Remanente):</text>
      <text x="12" y="129" font-family="'Inter', sans-serif" font-size="8.2" font-weight="600" fill="#0f172a">Sin TAG ➔ <tspan font-weight="800" fill="#b45309">Remanente</tspan> (rico en ésteres de colest.)</text>
      <text x="12" y="141" font-family="'Inter', sans-serif" font-size="8.2" font-weight="600" fill="#0f172a">captado en hígado por endocitosis vía <tspan font-weight="800" fill="#7c3aed">Receptor Apo E</tspan>.</text>

      <text x="159" y="156" font-family="'JetBrains Mono', monospace" font-size="7.8" font-weight="800" fill="#0f766e" text-anchor="middle">➔ Enlaza con Vía 22 (Transporte Lipoproteico)</text>
    </g>
    """)

    # Flecha corta Quilomicrón -> tarjeta vascular y canal linfático hacia el torrente vascular (Y=418)
    p.append("""
    <g id="drenaje_linfatico_a_sangre">
      <line x1="-596" y1="1178" x2="-580" y2="1178" stroke="#0d9488" stroke-width="2.4" marker-end="url(#arrowTeal)"/>
      <path d="M -260 1120 C -130 1070, -70 580, -70 418" fill="none" stroke="#16a34a" stroke-width="3.2" stroke-dasharray="8 5" marker-end="url(#arrowGreen)"/>
      <rect x="-240" y="445" width="150" height="34" rx="6" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.8"/>
      <text x="-165" y="461" font-family="'Inter', sans-serif" font-size="9.5" font-weight="900" fill="#15803d" text-anchor="middle">CONDUCTO TORÁCICO</text>
      <text x="-165" y="473" font-family="'Inter', sans-serif" font-size="8" font-weight="700" fill="#166534" text-anchor="middle">Drenaje linfático ➔ Sangre</text>
    </g>
    """)
    p.append('</g>')

    # -------------------------------------------------------------------------
    # VÍA 19: TEJIDO ADIPOSO (CASCADA LIPOLÍTICA COMPLETA CON ESTRUCTURAS)
    # -------------------------------------------------------------------------
    p.append('<g id="ruta_tejido_adiposo" class="ruta-metabolica">')
    p.append(encabezado_via(-710, 1290, 19, "TEJIDO ADIPOSO: CASCADA LIPOLÍTICA COMPLETA", "Gota lipídica • ATGL ➔ HSL ➔ MGL con estructuras químicas completas", color="#ea580c"))

    # Contenedor del adipocito
    p.append("""
    <g transform="translate(-690, 1340)">
      <!-- Membrana celular adipocitaria -->
      <rect x="0" y="0" width="620" height="960" rx="16" fill="#fffbeb" stroke="#d97706" stroke-width="3" opacity="0.95"/>
      <text x="310" y="30" font-family="'Inter', sans-serif" font-size="13.5" font-weight="900" fill="#78350f" text-anchor="middle">ADIPOCITO UNILOCULAR: GOTA LIPÍDICA Y LIPÓLISIS SECUENCIAL</text>
      
      <!-- Control hormonal nítido -->
      <g transform="translate(30, 45)">
        <rect x="0" y="0" width="260" height="38" rx="6" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.8"/>
        <text x="130" y="17" font-family="'Inter', sans-serif" font-size="10.5" font-weight="900" fill="#15803d" text-anchor="middle">[+ INSULINA]</text>
        <text x="130" y="30" font-family="'Inter', sans-serif" font-size="8.5" font-weight="800" fill="#166534" text-anchor="middle">↑ Síntesis TAG / Inhibe ATGL y HSL</text>
      </g>
      <g transform="translate(330, 45)">
        <rect x="0" y="0" width="260" height="38" rx="6" fill="#fef2f2" stroke="#dc2626" stroke-width="1.8"/>
        <text x="130" y="17" font-family="'Inter', sans-serif" font-size="10.5" font-weight="900" fill="#b91c1c" text-anchor="middle">[+ GLUCAGÓN / ADRENALINA]</text>
        <text x="130" y="30" font-family="'Inter', sans-serif" font-size="8.5" font-weight="800" fill="#991b1b" text-anchor="middle">PKA fosforila Perilipina-1 (PLIN1) y HSL</text>
      </g>
    </g>
    """)

    # PASO 1: TRIACILGLICEROL ➔ ATGL ➔ DAG + 1º AG
    p.append(nodo_libre(-660, 1450, "Triacilglicerol de Reserva", "TAG", ea.TRIACILGLICEROL, "m_adipo_tag", dx=190, dy=20, detalle="Almacenado en gota lipídica con PLIN1"))
    p.append(reaccion_flecha(-520, 1560, 60, "ATGL (Lipasa Adiposa de TAG)", entra="+ H₂O", sale="+ 1º AG libre", ec="EC 3.1.1.3 (+ CGI-58)", color="#ea580c", id_rx="rx_atgl"))

    # PASO 2: 1,2-DIACILGLICEROL ➔ HSL ➔ 2-MAG + 2º AG
    p.append(nodo_libre(-660, 1670, "1,2-Diacilglicerol (DAG)", "DAG", ea.DIACILGLICEROL, "m_adipo_dag", dx=190, dy=20, detalle="Sustrato de HSL fosforilada por PKA"))
    p.append(reaccion_flecha(-520, 1780, 60, "HSL (Lipasa Sensible a Hormonas)", entra="+ H₂O", sale="+ 2º AG libre", ec="EC 3.1.1.79 (PKA / Glucagón)", color="#ea580c", id_rx="rx_hsl"))

    # PASO 3: 2-MONOACILGLICEROL ➔ MGL ➔ GLICEROL LIBRE + 3º AG
    p.append(nodo_libre(-660, 1890, "2-Monoacilglicerol (2-MAG)", "MAG", ea.MONOACILGLICEROL_2, "m_adipo_mag", dx=190, dy=20, detalle="Sustrato final de MGL citosólica"))
    p.append(reaccion_flecha(-520, 2000, 60, "MGL (Monoacilglicerol Lipasa)", entra="+ H₂O", sale="+ 3º AG libre", ec="EC 3.1.1.23", color="#ea580c", id_rx="rx_mgl"))

    # PRODUCTO FINAL: GLICEROL LIBRE
    p.append(nodo_libre(-660, 2110, "Glicerol Libre", "3C", ea.GLICEROL_ESTRUCTURA, "m_adipo_glicerol", dx=190, dy=20, detalle="El adipocito carece de Glicerol Quinasa"))

    # =========================================================================
    # CONEXIONES VASCULARES Y COLECTORES CON LÍNEAS Y FLECHAS PUNTEADAS (0 SOLAPAMIENTOS)
    # =========================================================================
    p.append("""
    <!-- 1. POOL COLECTOR DE LOS 3 ÁCIDOS GRASOS LIBRES -->
    <g id="colector_3ag_adipocito">
      <!-- Convergencia de los 3 cortes enzimáticos (ATGL, HSL, MGL) hacia el Pool con flechas punteadas -->
      <path d="M -580 1590 C -450 1590, -360 1700, -280 1700" fill="none" stroke="#ea580c" stroke-width="2" stroke-dasharray="6 4" marker-end="url(#arrowOrange)"/>
      <path d="M -580 1810 C -450 1810, -360 1726, -280 1726" fill="none" stroke="#ea580c" stroke-width="2" stroke-dasharray="6 4" marker-end="url(#arrowOrange)"/>
      <path d="M -580 2030 C -450 2030, -360 1750, -280 1750" fill="none" stroke="#ea580c" stroke-width="2" stroke-dasharray="6 4" marker-end="url(#arrowOrange)"/>

      <!-- Caja del Pool de 3 AG libres -->
      <rect x="-280" y="1680" width="190" height="92" rx="10" fill="#fff7ed" stroke="#ea580c" stroke-width="2"/>
      <text x="-185" y="1703" font-family="'Inter', sans-serif" font-size="11" font-weight="900" fill="#c2410c" text-anchor="middle">POOL: 3 AG LIBRES</text>
      <text x="-185" y="1720" font-family="'Inter', sans-serif" font-size="9" font-weight="700" fill="#ea580c" text-anchor="middle">3 (R-COO⁻) de ATGL/HSL/MGL</text>
      <line x1="-270" y1="1728" x2="-100" y2="1728" stroke="#fed7aa" stroke-width="1"/>
      <text x="-185" y="1744" font-family="'Inter', sans-serif" font-size="9" font-weight="800" fill="#0f172a" text-anchor="middle">Transportador CD36 / FATP</text>
      <text x="-185" y="1760" font-family="'Inter', sans-serif" font-size="8.5" font-weight="700" fill="#64748b" text-anchor="middle">+ Albúmina Sérica en Sangre</text>
    </g>

    <!-- Salida y transporte vascular de 3 AG + Albúmina con línea y flechas punteadas ascendentes -->
    <g id="salida_vascular_adipocito">
      <path d="M -90 1726 L -40 1726 L -40 425" fill="none" stroke="#ea580c" stroke-width="2.8" stroke-dasharray="8 5" marker-end="url(#arrowOrange)"/>
      <g transform="translate(-145, 1080)">
        <rect x="-85" y="-14" width="170" height="28" rx="6" fill="#fff7ed" stroke="#ea580c" stroke-width="1.6"/>
        <text x="0" y="4" font-family="'Inter', sans-serif" font-size="9" font-weight="900" fill="#c2410c" text-anchor="middle">3 AG + Albúmina ➔ Sangre</text>
      </g>
    </g>

    <!-- 2. COLECTOR Y SALIDA DE GLICEROL LIBRE POR AQUAPORINA-7 -->
    <g id="colector_glicerol_adipocito">
      <!-- Flecha punteada desde la molécula de Glicerol hacia el colector -->
      <path d="M -340 2120 L -280 2120" fill="none" stroke="#0284c7" stroke-width="2" stroke-dasharray="6 4" marker-end="url(#arrowBlue)"/>

      <!-- Caja de salida de Glicerol -->
      <rect x="-280" y="2080" width="190" height="80" rx="10" fill="#f0f9ff" stroke="#0284c7" stroke-width="2"/>
      <text x="-185" y="2102" font-family="'Inter', sans-serif" font-size="11" font-weight="900" fill="#0369a1" text-anchor="middle">GLICEROL LIBRE</text>
      <text x="-185" y="2118" font-family="'Inter', sans-serif" font-size="9" font-weight="700" fill="#0284c7" text-anchor="middle">El adipocito carece de GK</text>
      <line x1="-270" y1="2126" x2="-100" y2="2126" stroke="#bae6fd" stroke-width="1"/>
      <text x="-185" y="2142" font-family="'Inter', sans-serif" font-size="9" font-weight="800" fill="#0f172a" text-anchor="middle">Aquaporina-7 (AQP7)</text>
      <text x="-185" y="2154" font-family="'Inter', sans-serif" font-size="8.5" font-weight="700" fill="#64748b" text-anchor="middle">➔ Sangre a Hígado (GNG)</text>
    </g>

    <!-- Salida y transporte vascular de Glicerol con línea y flechas punteadas ascendentes -->
    <g id="salida_vascular_glicerol">
      <path d="M -90 2120 L -15 2120 L -15 425" fill="none" stroke="#0284c7" stroke-width="2.6" stroke-dasharray="8 5" marker-end="url(#arrowBlue)"/>
      <g transform="translate(-140, 1220)">
        <rect x="-80" y="-14" width="160" height="28" rx="6" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.6"/>
        <text x="0" y="4" font-family="'Inter', sans-serif" font-size="9" font-weight="900" fill="#0369a1" text-anchor="middle">Glicerol ➔ Hígado (GNG)</text>
      </g>
    </g>
    """)
    p.append('</g>')

    # -------------------------------------------------------------------------
    # VÍA 20: MÚSCULO ESQUELÉTICO Y SARCÓMERO EN CONTRACCIÓN (CORI Y CAHILL)
    # -------------------------------------------------------------------------
    p.append('<g id="ruta_musculo_esqueletico" class="ruta-metabolica">')
    p.append(encabezado_via(-710, 2350, 20, "MÚSCULO ESQUELÉTICO: SARCÓMERO EN CONTRACCIÓN", "Anatomía de la miofibrilla estriada • Ciclo de Cori (Lactato) • Cahill (Alanina)", color="#9f1239"))

    # Sarcómero anatómico detallado en contracción
    p.append(ea.esquema_sarcómero_muscular(cx=-380, cy=2520, w=620, h=270))

    # Flujo bioquímico muscular anaerobio acoplado a la contracción
    p.append("""
    <g transform="translate(-690, 2690)">
      <rect x="0" y="0" width="620" height="180" rx="10" fill="#fff1f2" stroke="#9f1239" stroke-width="2"/>
      
      <!-- Panel Cori -->
      <g transform="translate(30, 20)">
        <rect x="0" y="0" width="260" height="90" rx="8" fill="#ffffff" stroke="#e11d48" stroke-width="1.8"/>
        <text x="130" y="24" font-family="'Inter', sans-serif" font-size="12" font-weight="900" fill="#be123c" text-anchor="middle">ACOPLAMIENTO CORI (LACTATO)</text>
        <text x="130" y="46" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">Glucógeno ➔ Piruvato ➔ Lactato</text>
        <text x="130" y="66" font-family="'JetBrains Mono', monospace" font-size="10" font-weight="900" fill="#059669" text-anchor="middle">LDH-M: Regenera NAD⁺ (+2 ATP)</text>
      </g>
      
      <!-- Panel Cahill -->
      <g transform="translate(330, 20)">
        <rect x="0" y="0" width="260" height="90" rx="8" fill="#ffffff" stroke="#059669" stroke-width="1.8"/>
        <text x="130" y="24" font-family="'Inter', sans-serif" font-size="12" font-weight="900" fill="#047857" text-anchor="middle">ACOPLAMIENTO CAHILL (ALANINA)</text>
        <text x="130" y="46" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">Piruvato + BCAA ➔ L-Alanina</text>
        <text x="130" y="66" font-family="'JetBrains Mono', monospace" font-size="10" font-weight="800" fill="#0d9488" text-anchor="middle">ALT muscular / Exporta nitrógeno</text>
      </g>

      <!-- Recaptación hepática -->
      <text x="310" y="135" font-family="'Inter', sans-serif" font-size="11" font-weight="800" fill="#881337" text-anchor="middle">➔ Lactato y Alanina viajan por sangre al hepatocito central (Gluconeogénesis y Urea)</text>
      <text x="310" y="155" font-family="'Inter', sans-serif" font-size="9.5" font-weight="700" fill="#64748b" text-anchor="middle">Permite sostener la contracción anaerobia máxima sin acidificar el sarcoplasma</text>
    </g>
    """)
    p.append('</g>')

    # -------------------------------------------------------------------------
    # VÍA 21: CEREBRO Y SISTEMA NERVIOSO (DIBUJO ANATÓMICO DIDÁCTICO)
    # -------------------------------------------------------------------------
    p.append('<g id="ruta_cerebro_combustibles" class="ruta-metabolica">')
    p.append(encabezado_via(-710, 2920, 21, "CEREBRO Y SISTEMA NERVIOSO: BHE Y NEURONA", "Anatomía del encéfalo • Neurona mielinizada • GLUT1/3 • Cuerpos cetónicos", color="#2563eb"))

    # Dibujo anatómico del cerebro, cerebelo y neurona mielinizada
    p.append(ea.esquema_cerebro_y_neurona_didactico(x=-690, y=2970, w=620, h=420))
    p.append('</g>')

    p.append("</g>")
    return "\n".join(p)


# =============================================================================
# CONTENIDOS METABÓLICOS DE LA BANDA DERECHA
# =============================================================================

def construir_banda_derecha():
    """Genera las rutas, estructuras y esquemas anatómicos de la banda derecha (X in [5800, 6560])."""
    p = ['<g id="ampliacion_tematica_derecha">']

    # -------------------------------------------------------------------------
    # VÍA 22: CASCADA DE LIPOPROTEÍNAS PLASMÁTICAS Y TRANSPORTE REVERSO (3 EJES)
    # -------------------------------------------------------------------------
    p.append('<g id="ruta_lipoproteinas" class="ruta-metabolica">')
    p.append(encabezado_via(5850, 466, 22, "LIPOPROTEÍNAS PLASMÁTICAS Y TRANSPORTE REVERSO", "3 Ejes Funcionales: Vía Exógena (Quilomicrón) • Vía Endógena (VLDL ➔ IDL ➔ LDL) • Reverso (HDL)", color="#2563eb"))

    # EJE 1: VÍA EXÓGENA (barra resumen enlazada con Vía 18)
    p.append("""
    <g id="eje_1_via_exogena" transform="translate(5822, 496)">
      <rect x="0" y="0" width="716" height="62" rx="10" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.8"/>
      <rect x="10" y="8" width="218" height="19" rx="9" fill="#0d9488"/>
      <text x="119" y="21" font-family="'Inter', sans-serif" font-size="9.2" font-weight="900" fill="#ffffff" text-anchor="middle">1. VÍA EXÓGENA (Intestino ➔ Hígado)</text>
      <rect x="572" y="8" width="134" height="19" rx="9" fill="#ccfbf1" stroke="#0d9488" stroke-width="1.1"/>
      <text x="639" y="20.5" font-family="'JetBrains Mono', monospace" font-size="8.2" font-weight="800" fill="#0f766e" text-anchor="middle">Conexión Vía 18</text>

      <rect x="12" y="33" width="152" height="22" rx="5" fill="#ffffff" stroke="#ea580c" stroke-width="1.3"/>
      <text x="88" y="47.5" font-family="'Inter', sans-serif" font-size="8.6" font-weight="800" fill="#c2410c" text-anchor="middle">Quilomicrón (ApoB-48 · TAG)</text>
      <line x1="164" y1="44" x2="184" y2="44" stroke="#0d9488" stroke-width="2" marker-end="url(#arrowTeal)"/>

      <rect x="188" y="33" width="144" height="22" rx="5" fill="#ffffff" stroke="#059669" stroke-width="1.3"/>
      <text x="260" y="47.5" font-family="'Inter', sans-serif" font-size="8.5" font-weight="800" fill="#047857" text-anchor="middle">+ Apo C-II / Apo E (HDL)</text>
      <line x1="332" y1="44" x2="352" y2="44" stroke="#0d9488" stroke-width="2" marker-end="url(#arrowTeal)"/>

      <rect x="356" y="33" width="148" height="22" rx="5" fill="#eff6ff" stroke="#2563eb" stroke-width="1.3"/>
      <text x="430" y="47.5" font-family="'Inter', sans-serif" font-size="8.5" font-weight="800" fill="#1d4ed8" text-anchor="middle">Capilares: LPL (+ Apo C-II)</text>
      <line x1="504" y1="44" x2="524" y2="44" stroke="#0d9488" stroke-width="2" marker-end="url(#arrowTeal)"/>

      <rect x="528" y="33" width="178" height="22" rx="5" fill="#f5f3ff" stroke="#7c3aed" stroke-width="1.3"/>
      <text x="617" y="47.5" font-family="'Inter', sans-serif" font-size="8.5" font-weight="800" fill="#6d28d9" text-anchor="middle">Remanente ➔ Hígado (Apo E)</text>
    </g>
    """)

    # EJE 2: VÍA ENDÓGENA (VLDL -> IDL -> LDL -> LDLR)
    p.append("""
    <g id="eje_2_via_endogena_marco">
      <rect x="5822" y="568" width="716" height="354" rx="12" fill="rgba(239, 246, 255, 0.35)" stroke="#2563eb" stroke-width="1.6"/>
      <rect x="5832" y="576" width="268" height="20" rx="9" fill="#2563eb"/>
      <text x="5966" y="589.5" font-family="'Inter', sans-serif" font-size="9.2" font-weight="900" fill="#ffffff" text-anchor="middle">2. VÍA ENDÓGENA (Hígado ➔ Tejidos Periféricos)</text>
    </g>
    """)

    # Partícula 1: VLDL Hepática (rica en TAG endógenos)
    p.append(ea.esquema_lipoproteina(
        cx=5914, cy=676, radio=54,
        tipo="VLDL HEPÁTICA",
        apoproteina="ApoB-100",
        color_apo="#dc2626",
        nucleo="Núcleo: TAG endógenos",
        monocapa="Hígado · rica en TAG",
        color_nucleo="#ea580c",
        fill_nucleo="#ffedd5",
    ))

    # Flecha 1: VLDL -> IDL por LPL (+ Apo C-II)
    p.append("""
    <g id="rx_lpl_vldl_idl" transform="translate(5972, 626)">
      <path d="M 4 50 L 146 50" fill="none" stroke="#2563eb" stroke-width="2.8" marker-end="url(#arrowBlue)"/>
      <rect x="14" y="10" width="122" height="30" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
      <text x="75" y="23" font-family="'Inter', sans-serif" font-size="9.2" font-weight="900" fill="#1d4ed8" text-anchor="middle">LPL (+ Apo C-II)</text>
      <text x="75" y="35" font-family="'Inter', sans-serif" font-size="7.8" font-weight="700" fill="#059669" text-anchor="middle">Activador obligatorio</text>
      <text x="75" y="65" font-family="'Inter', sans-serif" font-size="8.4" font-weight="800" fill="#64748b" text-anchor="middle">Pérdida de TAG</text>
      <text x="75" y="76" font-family="'Inter', sans-serif" font-size="7.8" font-weight="700" fill="#64748b" text-anchor="middle">en circulación</text>
    </g>
    """)

    # Partícula 2 (NUEVA): IDL intermedia (precursor directo de LDL)
    p.append(ea.esquema_lipoproteina(
        cx=6180, cy=676, radio=48,
        tipo="IDL",
        apoproteina="ApoB-100 / E",
        color_apo="#7c3aed",
        nucleo="TAG ↓ · Ésteres ↑",
        monocapa="Precursor de LDL",
        color_nucleo="#b45309",
        fill_nucleo="#fef3c7",
    ))

    # Flecha 2: IDL -> LDL por LH (Lipasa Hepática)
    p.append("""
    <g id="rx_lh_idl_ldl" transform="translate(6232, 626)">
      <path d="M 4 50 L 140 50" fill="none" stroke="#2563eb" stroke-width="2.8" marker-end="url(#arrowBlue)"/>
      <rect x="12" y="10" width="120" height="30" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
      <text x="72" y="23" font-family="'Inter', sans-serif" font-size="9.2" font-weight="900" fill="#1d4ed8" text-anchor="middle">LH (Lipasa Hep.)</text>
      <text x="72" y="35" font-family="'Inter', sans-serif" font-size="7.8" font-weight="700" fill="#64748b" text-anchor="middle">Remodelado final</text>
      <text x="72" y="65" font-family="'Inter', sans-serif" font-size="8.4" font-weight="800" fill="#64748b" text-anchor="middle">Pérdida TAG + Apo E</text>
      <text x="72" y="76" font-family="'Inter', sans-serif" font-size="7.8" font-weight="700" fill="#7c3aed" text-anchor="middle">(o captación hepática)</text>
    </g>
    """)

    # Partícula 3: LDL (núcleo rico en ésteres de colesterol)
    p.append(ea.esquema_lipoproteina(
        cx=6436, cy=676, radio=48,
        tipo="LDL",
        apoproteina="ApoB-100",
        color_apo="#dc2626",
        nucleo="Ésteres de Colest.",
        monocapa="Destino: Periferia",
        color_nucleo="#b91c1c",
        fill_nucleo="#fee2e2",
    ))

    # Endocitosis de LDL mediada por Receptor (LDLR)
    p.append("""
    <g id="rx_ldlr_endocitosis" transform="translate(5838, 766)">
      <rect x="0" y="0" width="684" height="142" rx="10" fill="#ffffff" stroke="#2563eb" stroke-width="1.8"/>
      <text x="342" y="24" font-family="'Inter', sans-serif" font-size="12.5" font-weight="900" fill="#1d4ed8" text-anchor="middle">ENDOCITOSIS DE LDL MEDIADA POR RECEPTOR (LDLR)</text>
      <text x="342" y="46" font-family="'Inter', sans-serif" font-size="10.5" font-weight="700" fill="#0f172a" text-anchor="middle">1. ApoB-100 se une al Receptor LDLR en fositas recubiertas de clatrina (tejidos periféricos e hígado)</text>
      <text x="342" y="67" font-family="'Inter', sans-serif" font-size="10.5" font-weight="700" fill="#0f172a" text-anchor="middle">2. Degradación lisosómica: Libera Colesterol Libre Intracelular</text>
      <line x1="26" y1="80" x2="658" y2="80" stroke="#cbd5e1" stroke-width="1.4"/>
      <text x="342" y="99" font-family="'Inter', sans-serif" font-size="10.5" font-weight="900" fill="#dc2626" text-anchor="middle">Efecto del Colesterol Libre Intracelular:</text>
      <text x="342" y="121" font-family="'Inter', sans-serif" font-size="10.2" font-weight="800" fill="#0f172a" text-anchor="middle">↓ HMG-CoA Reductasa  |  ↓ Síntesis LDLR (SREBP-2)  |  ↑ ACAT (esterifica colesterol INTRACELULAR)</text>
    </g>
    """)

    # EJE 3: TRANSPORTE REVERSO DE COLESTEROL (HDL)
    p.append("""
    <g id="eje_3_transporte_reverso_marco">
      <rect x="5822" y="930" width="716" height="170" rx="12" fill="#f0fdf4" stroke="#059669" stroke-width="1.8"/>
      <rect x="5832" y="938" width="292" height="20" rx="9" fill="#059669"/>
      <text x="5978" y="951.5" font-family="'Inter', sans-serif" font-size="9.2" font-weight="900" fill="#ffffff" text-anchor="middle">3. TRANSPORTE REVERSO (Periferia ➔ Hígado)</text>
    </g>
    """)

    p.append(ea.esquema_lipoproteina(
        cx=5914, cy=1030, radio=48,
        tipo="HDL MADURA",
        apoproteina="ApoA-I",
        color_apo="#059669",
        nucleo="Ésteres (LCAT)",
        monocapa="Recoge Colest. libre",
        color_nucleo="#047857",
        fill_nucleo="#d1fae5",
    ))

    p.append("""
    <g id="rx_transporte_reverso_hdl" transform="translate(5986, 964)">
      <rect x="0" y="0" width="538" height="126" rx="9" fill="#ffffff" stroke="#10b981" stroke-width="1.5"/>
      <text x="269" y="21" font-family="'Inter', sans-serif" font-size="11.2" font-weight="900" fill="#047857" text-anchor="middle">TRANSPORTE REVERSO DE COLESTEROL (HDL)</text>
      <text x="269" y="40" font-family="'Inter', sans-serif" font-size="9.8" font-weight="700" fill="#0f172a" text-anchor="middle">1. ApoA-I capta colesterol libre periférico vía ABCA1 / ABCG1</text>
      <text x="269" y="57" font-family="'Inter', sans-serif" font-size="9.8" font-weight="800" fill="#059669" text-anchor="middle">2. LCAT (en plasma, activada por ApoA-I) esterifica el colesterol hacia el núcleo</text>
      <text x="269" y="74" font-family="'Inter', sans-serif" font-size="9.8" font-weight="700" fill="#0f172a" text-anchor="middle">3. Captación selectiva hepática vía Receptor SR-B1 ➔ Excreción como Sales Biliares</text>
      <rect x="14" y="86" width="510" height="30" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.3"/>
      <text x="269" y="100" font-family="'Inter', sans-serif" font-size="8.8" font-weight="900" fill="#166534" text-anchor="middle">★ CLAVE DE EXAMEN (LCAT vs. ACAT): Ambas esterifican colesterol en sitios distintos</text>
      <text x="269" y="111.5" font-family="'Inter', sans-serif" font-size="8.4" font-weight="800" fill="#0f172a" text-anchor="middle">LCAT = en PLASMA (superficie de HDL)   ≠   ACAT = INTRACELULAR (REL, almacén celular)</text>
    </g>
    """)
    p.append('</g>')

    # -------------------------------------------------------------------------
    # VÍA 23: BIOSÍNTESIS DE TRIACILGLICEROLES Y FOSFOLÍPIDOS DE MEMBRANA
    # -------------------------------------------------------------------------
    p.append('<g id="ruta_sintesis_tag_fosfolipidos" class="ruta-metabolica">')
    p.append(encabezado_via(5850, 1122, 23, "BIOSÍNTESIS DE TRIACILGLICEROLES Y FOSFOLÍPIDOS", "Vía de Kennedy y Estrategia CDP-DAG • Glicerol-3-P ➔ LPA ➔ PA ➔ DAG / CDP-DAG", color="#7c3aed"))

    # Etiqueta de compartimento celular (REL) y marco sutil de membrana del REL
    p.append("""
    <g id="compartimento_rel_via23">
      <rect x="5886" y="1150" width="392" height="22" rx="11" fill="#f5f3ff" stroke="#7c3aed" stroke-width="1.5"/>
      <text x="6082" y="1165" font-family="'Inter', sans-serif" font-size="9.8" font-weight="800" fill="#5b21b6" text-anchor="middle">COMPARTIMENTO: Membrana del Retículo Endoplasmático Liso (REL)</text>
      <rect x="5812" y="1180" width="736" height="1105" rx="14" fill="rgba(245, 243, 255, 0.22)" stroke="#c4b5fd" stroke-width="1.5" stroke-dasharray="7 5"/>
      <text x="6536" y="1196" font-family="'Inter', sans-serif" font-size="8.8" font-weight="800" fill="#7c3aed" text-anchor="end" opacity="0.85">Membrana del REL</text>
    </g>
    """)

    # Dos entradas visuales hacia Glicerol-3-Fosfato (DHAP y Glicerol libre)
    p.append("""
    <g id="entradas_g3p">
      <rect x="5824" y="1192" width="232" height="50" rx="8" fill="#eff6ff" stroke="#2563eb" stroke-width="1.6"/>
      <text x="5940" y="1208" font-family="'Inter', sans-serif" font-size="10.2" font-weight="900" fill="#1d4ed8" text-anchor="middle">DHAP (desde Glucólisis)</text>
      <text x="5940" y="1222" font-family="'Inter', sans-serif" font-size="8.8" font-weight="700" fill="#0f172a" text-anchor="middle">G3P-DH · + NADH ➔ NAD⁺</text>
      <text x="5940" y="1235" font-family="'Inter', sans-serif" font-size="8.2" font-weight="700" fill="#2563eb" text-anchor="middle">Vía principal (adipocitos, hígado, riñón)</text>

      <rect x="6074" y="1192" width="232" height="50" rx="8" fill="#fffbeb" stroke="#d97706" stroke-width="1.6"/>
      <text x="6190" y="1208" font-family="'Inter', sans-serif" font-size="10.2" font-weight="900" fill="#b45309" text-anchor="middle">Glicerol libre</text>
      <text x="6190" y="1222" font-family="'Inter', sans-serif" font-size="8.8" font-weight="700" fill="#0f172a" text-anchor="middle">Glicerol quinasa · + ATP ➔ ADP</text>
      <text x="6190" y="1235" font-family="'Inter', sans-serif" font-size="8.2" font-weight="700" fill="#b45309" text-anchor="middle">Solo en hígado y riñón</text>

      <path d="M 5940 1242 C 5940 1262, 5972 1262, 5982 1280" fill="none" stroke="#2563eb" stroke-width="2.4" marker-end="url(#arrowBlue)"/>
      <path d="M 6190 1242 C 6190 1262, 6034 1262, 6014 1280" fill="none" stroke="#d97706" stroke-width="2.4" marker-end="url(#arrowOrange)"/>
    </g>
    """)

    p.append(nodo_libre(5880, 1286, "Glicerol-3-Fosfato", "3C-P", ea.GLICEROL_3_FOSFATO, "m_der_g3p", dx=140, dy=20, detalle="Precursor común (C-3 fosforilado)"))
    p.append(reaccion_flecha(6020, 1378, 80, "GPAT (Glicerol-3-P Aciltransferasa)", entra="+ Acil-CoA", sale="+ CoA-SH", ec="EC 2.3.1.15", color="#7c3aed", id_rx="rx_gpat"))
    p.append("""
    <g id="tag_acilacion_1">
      <rect x="6102" y="1430" width="114" height="17" rx="8" fill="#ede9fe" stroke="#7c3aed" stroke-width="1.2"/>
      <text x="6159" y="1442" font-family="'Inter', sans-serif" font-size="8.8" font-weight="800" fill="#6d28d9" text-anchor="middle">1.ª acilación (C1)</text>
    </g>
    """)
    
    p.append(nodo_libre(5880, 1464, "Lisofosfatidato (LPA)", "1-Acil", ea.LISOFOSFATIDATO, "m_der_lpa", dx=190, dy=20, detalle="Intermediario monoacilado (sn-1)"))
    p.append(reaccion_flecha(6020, 1556, 80, "AGPAT (Acilglicerol-P Aciltransferasa)", entra="+ Acil-CoA", sale="+ CoA-SH", ec="EC 2.3.1.51", color="#7c3aed", id_rx="rx_agpat"))
    p.append("""
    <g id="tag_acilacion_2">
      <rect x="6102" y="1608" width="114" height="17" rx="8" fill="#ede9fe" stroke="#7c3aed" stroke-width="1.2"/>
      <text x="6159" y="1620" font-family="'Inter', sans-serif" font-size="8.8" font-weight="800" fill="#6d28d9" text-anchor="middle">2.ª acilación (C2)</text>
    </g>
    """)

    # Llave discreta agrupando el tramo G3P -> LPA -> PA (2 x Aciltransferasas)
    p.append("""
    <g id="llave_dos_aciltransferasas">
      <path d="M 6386 1372 Q 6398 1372 6398 1388 L 6398 1492 Q 6398 1507 6410 1507 Q 6398 1507 6398 1522 L 6398 1626 Q 6398 1642 6386 1642" fill="none" stroke="#7c3aed" stroke-width="2" stroke-linecap="round" opacity="0.82"/>
      <text x="6418" y="1498" font-family="'Inter', sans-serif" font-size="10" font-weight="900" fill="#6d28d9">2 × Aciltransferasas</text>
      <text x="6418" y="1512" font-family="'Inter', sans-serif" font-size="8.8" font-weight="700" fill="#475569">G3P ➔ LPA ➔ PA</text>
      <text x="6418" y="1525" font-family="'Inter', sans-serif" font-size="8.4" font-weight="600" fill="#64748b">(C1 y C2 acilados)</text>
    </g>
    """)

    p.append(nodo_libre(5880, 1642, "ÁCIDO FOSFATÍDICO (PA)", "1,2-Diacil-3-P", ea.ACIDO_FOSFATIDICO, "m_der_pa", dx=190, dy=20, detalle="★ PUNTO DE BIFURCACIÓN CENTRAL"))
    p.append(reaccion_flecha(6020, 1736, 82, "PAP (Fosfatidato Fosfatasa)", entra="+ H₂O", sale="+ Pi", ec="Lipina-1 · EC 3.1.3.4", color="#7c3aed", id_rx="rx_pap"))

    # Bifurcación derecha desde Ácido Fosfatídico (PA): Estrategia 1 (activación del PA con CTP -> CDP-DAG -> PI / Cardiolipina)
    p.append("""
    <g id="rama_estrategia1_cdpdag">
      <rect x="6298" y="1656" width="238" height="22" rx="11" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.5"/>
      <text x="6417" y="1671" font-family="'Inter', sans-serif" font-size="9.2" font-weight="900" fill="#0f766e" text-anchor="middle">ESTRATEGIA 1 · Activación del PA (CTP)</text>

      <path d="M 6266 1694 L 6397 1694 Q 6417 1694 6417 1714" fill="none" stroke="#0d9488" stroke-width="2.8" marker-end="url(#arrowTeal)"/>

      <g id="rx_cds">
        <rect x="6300" y="1722" width="234" height="58" rx="8" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.8"/>
        <text x="6417" y="1740" font-family="'Inter', sans-serif" font-size="10.5" font-weight="900" fill="#0f766e" text-anchor="middle">Citidiltransferasa (CDS)</text>
        <text x="6402" y="1756" font-family="'Inter', sans-serif" font-size="9.5" font-weight="800" fill="#dc2626" text-anchor="end">+ CTP</text>
        <text x="6417" y="1756" font-family="'Inter', sans-serif" font-size="9.5" font-weight="800" fill="#64748b" text-anchor="middle">➔</text>
        <text x="6432" y="1756" font-family="'Inter', sans-serif" font-size="9.5" font-weight="800" fill="#059669" text-anchor="start">+ PPᵢ</text>
        <text x="6417" y="1770" font-family="'JetBrains Mono', monospace" font-size="8.2" font-weight="700" fill="#475569" text-anchor="middle">EC 2.7.7.41 · Activación lipídica</text>
      </g>

      <line x1="6417" y1="1780" x2="6417" y2="1808" stroke="#0d9488" stroke-width="2.6" marker-end="url(#arrowTeal)"/>

      <g id="m_der_cdpdag">
        <rect x="6300" y="1814" width="234" height="46" rx="8" fill="#ccfbf1" stroke="#0f766e" stroke-width="2"/>
        <text x="6417" y="1833" font-family="'Inter', sans-serif" font-size="10.8" font-weight="900" fill="#134e4a" text-anchor="middle">CDP-Diacilglicerol (CDP-DAG)</text>
        <text x="6417" y="1849" font-family="'Inter', sans-serif" font-size="8.8" font-weight="700" fill="#0f766e" text-anchor="middle">Intermediario activado con CMP</text>
      </g>

      <g id="rx_pi_cl">
        <line x1="6417" y1="1860" x2="6417" y2="1918" stroke="#0d9488" stroke-width="2.6" marker-end="url(#arrowTeal)"/>
        <text x="6408" y="1884" font-family="'Inter', sans-serif" font-size="9.5" font-weight="800" fill="#dc2626" text-anchor="end">+ Inositol / PG</text>
        <text x="6408" y="1898" font-family="'Inter', sans-serif" font-size="8.2" font-weight="600" fill="#475569" text-anchor="end">PI / CL sintasas</text>
        <text x="6426" y="1892" font-family="'Inter', sans-serif" font-size="9.8" font-weight="800" fill="#059669" text-anchor="start">+ CMP</text>
      </g>

      <g id="m_der_pi_cl">
        <rect x="6300" y="1926" width="234" height="62" rx="9" fill="#ecfdf5" stroke="#059669" stroke-width="2"/>
        <text x="6417" y="1945" font-family="'Inter', sans-serif" font-size="10.5" font-weight="900" fill="#065f46" text-anchor="middle">Fosfatidilinositol (PI)</text>
        <text x="6417" y="1961" font-family="'Inter', sans-serif" font-size="10.5" font-weight="900" fill="#065f46" text-anchor="middle">Cardiolipina (CL)</text>
        <text x="6417" y="1977" font-family="'Inter', sans-serif" font-size="8.4" font-weight="700" fill="#047857" text-anchor="middle">Señalización (PI) · MMI (Cardiolipina)</text>
      </g>
    </g>
    """)

    p.append(nodo_libre(5880, 1824, "1,2-Diacilglicerol (DAG)", "DAG", ea.DIACILGLICEROL, "m_der_dag", dx=190, dy=20, detalle="Precursor de TAG y Fosfolípidos (PC/PE)"))

    # Bifurcación inferior desde DAG: TAG / Fosfolípidos (Estrategia 2)
    p.append("""
    <g transform="translate(6020, 1930)">
      <path d="M -22 0 C -40 42, -52 85, -52 148" fill="none" stroke="#ea580c" stroke-width="3" marker-end="url(#arrowOrange)"/>
      <rect x="-202" y="46" width="140" height="44" rx="7" fill="#fff7ed" stroke="#ea580c" stroke-width="1.8"/>
      <text x="-132" y="64" font-family="'Inter', sans-serif" font-size="10.2" font-weight="900" fill="#c2410c" text-anchor="middle">DGAT + Acil-CoA</text>
      <text x="-132" y="79" font-family="'JetBrains Mono', monospace" font-size="8.3" font-weight="700" fill="#ea580c" text-anchor="middle">EC 2.3.1.20 (- CoA-SH)</text>

      <path d="M 40 0 C 70 40, 95 85, 95 148" fill="none" stroke="#0284c7" stroke-width="3" marker-end="url(#arrowBlue)"/>
      <rect x="118" y="72" width="232" height="58" rx="7" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.8"/>
      <text x="234" y="88" font-family="'Inter', sans-serif" font-size="9" font-weight="900" fill="#0369a1" text-anchor="middle">ESTRATEGIA 2 · Cabeza polar activada</text>
      <text x="234" y="104" font-family="'Inter', sans-serif" font-size="10.2" font-weight="900" fill="#0f172a" text-anchor="middle">CPT + CDP-Colina (- CMP)</text>
      <text x="234" y="118" font-family="'JetBrains Mono', monospace" font-size="8.2" font-weight="700" fill="#0284c7" text-anchor="middle">Vía de Kennedy · PC / PE de bicapas</text>
    </g>
    """)

    p.append(nodo_libre(5840, 2092, "Triacilglicerol (TAG)", "Reserva", ea.TRIACILGLICEROL, "m_der_tag_reserva", dx=10, dy=118, detalle="Almacenamiento energético en gotas"))
    p.append(nodo_libre(6160, 2092, "Fosfatidilcolina (PC)", "Membrana", ea.FOSFATIDILCOLINA, "m_der_pc_membrana", dx=10, dy=134, detalle="Fosfolípido mayoritario de bicapas"))
    p.append('</g>')

    # -------------------------------------------------------------------------
    # VÍA 24: BIOSÍNTESIS DE AMINOÁCIDOS NO ESENCIALES
    # -------------------------------------------------------------------------
    p.append('<g id="ruta_biosintesis_aminoacidos" class="ruta-metabolica">')
    p.append(encabezado_via(5850, 2350, 24, "BIOSÍNTESIS DE AMINOÁCIDOS NO ESENCIALES", "Esqueletos centrales de Glucólisis y Krebs ➔ Transaminación (PLP)", color="#059669"))

    # Piruvato a Alanina
    p.append(nodo_libre(5880, 2430, "Piruvato (Glucólisis)", "3C", eaa.PIRUVATO_AMINO, "m_aa_pyr", dx=140, dy=20, detalle="Esqueleto cetoácido"))
    p.append(reaccion_flecha(6020, 2525, 55, "ALT (Alanina Aminotransferasa)", entra="+ Glutamato", sale="+ α-KG", ec="EC 2.6.1.2 (PLP)", color="#059669", reversible=True, id_rx="rx_alt_amino"))
    p.append(nodo_libre(5880, 2600, "L-Alanina", "3C", eaa.ALANINA, "m_aa_ala", dx=140, dy=20, detalle="Transaminación directa"))

    # Oxalacetato a Aspartato y Asparagina
    p.append(nodo_libre(6220, 2430, "Oxalacetato (Krebs)", "4C", eaa.OXALACETATO_AMINO, "m_aa_oaa", dx=140, dy=20, detalle="Cetoácido dicarboxílico"))
    p.append(reaccion_flecha(6360, 2565, 55, "AST (Aspartato Aminotransferasa)", entra="+ Glu", sale="+ α-KG", ec="EC 2.6.1.1 (PLP)", color="#059669", reversible=True, curvas_side="right", text_dx=-14, text_anchor="end", id_rx="rx_ast_amino"))
    p.append(nodo_libre(6220, 2640, "L-Aspartato", "4C", eaa.ASPARTATO_AMINO, "m_aa_asp", dx=140, dy=20, detalle="Donador de N en Urea"))
    p.append(reaccion_flecha(6360, 2775, 55, "Asparagina Sintetasa", entra="+ Gln + ATP", sale="+ Glu + AMP + PPi", ec="EC 6.3.5.4", color="#059669", curvas_side="right", text_dx=-14, text_anchor="end", id_rx="rx_asn_sintetasa"))
    p.append(nodo_libre(6220, 2850, "L-Asparagina", "4C", ea.L_ASPARAGINA, "m_aa_asn", dx=140, dy=20, detalle="Amida neutra"))

    # α-Cetoglutarato a Glutamato, Glutamina y Prolina
    p.append(nodo_libre(5880, 2715, "α-Cetoglutarato (Krebs)", "5C", eaa.ALFA_CETOGLUTARATO, "m_aa_akg", dx=140, dy=20, detalle="Colector común de nitrógeno"))
    p.append(reaccion_flecha(6020, 2870, 55, "GDH (Glutamato DH)", entra="+ NH₄⁺ + NADPH", sale="+ NADP⁺", ec="EC 1.4.1.3", color="#059669", reversible=True, id_rx="rx_gdh_amino"))
    p.append(nodo_libre(5880, 2945, "L-Glutamato", "5C", eaa.GLUTAMATO, "m_aa_glu", dx=140, dy=20, detalle="Aminoácido central del metabolismo"))
    
    p.append("""
    <g id="rx_gln_sintetasa" transform="translate(6020, 3080)">
      <path d="M 0 0 L 0 50" stroke="#059669" stroke-width="2.6" marker-end="url(#arrowGreen)"/>
      <text x="14" y="26" font-family="'Inter', sans-serif" font-size="11" font-weight="800" fill="#0f172a">Glutamina Sintetasa (+ NH₄⁺, ATP)</text>
    </g>
    """)
    p.append(nodo_libre(5880, 3150, "L-Glutamina", "5C", eaa.GLUTAMINA, "m_aa_gln", dx=140, dy=20, detalle="Transporte no tóxico de amonio"))
    p.append(nodo_libre(6220, 3150, "L-Prolina", "5C", ea.L_PROLINA, "m_aa_pro", dx=140, dy=20, detalle="Iminoácido cíclico"))

    # 3-Fosfoglicerato a Serina, Glicina y Cisteína
    p.append(nodo_libre(5880, 3300, "3-Fosfoglicerato (Glucólisis)", "3C-P", ea.GLICEROL_ESTRUCTURA, "m_aa_3pg", dx=140, dy=20, detalle="Vía de biosíntesis de serina"))
    p.append(reaccion_flecha(6020, 3410, 55, "Vía de Fosfoserina (3 pasos)", entra="+ NAD⁺ + Glu", sale="+ NADH + α-KG + Pi", ec="PHGDH / PSAT / PSP", color="#059669", id_rx="rx_via_serina"))
    p.append(nodo_libre(5880, 3485, "L-Serina", "3C", ea.L_SERINA, "m_aa_ser", dx=140, dy=20, detalle="Precursor de Gly, Cys y Esfingolípidos"))

    p.append(reaccion_flecha(6020, 3610, 55, "SHMT (Serina Hidroximetiltransferasa)", entra="+ THF", sale="+ N⁵,N¹⁰-CH₂-THF", ec="EC 2.1.2.1 (PLP)", color="#059669", reversible=True, id_rx="rx_shmt"))
    p.append(nodo_libre(5880, 3685, "Glicina", "2C", ea.L_GLICINA, "m_aa_gly", dx=140, dy=20, detalle="Hemo • Purinas • Glutatión"))
    p.append(nodo_libre(6220, 3685, "L-Cisteína", "3C", ea.L_CISTEINA, "m_aa_cys", dx=140, dy=20, detalle="Azufre derivado de Metionina"))

    # Fenilalanina a Tirosina
    p.append(nodo_libre(5880, 3840, "L-Fenilalanina (Esencial)", "9C", eda.FENILALANINA, "m_aa_phe", dx=140, dy=20, detalle="Aminoácido aromático dietario"))
    p.append(reaccion_flecha(6020, 4005, 55, "PAH (Fenilalanina Hidroxilasa)", entra="+ O₂ + BH₄", sale="+ BH₂ + H₂O", ec="EC 1.14.16.1", color="#059669", id_rx="rx_pah"))
    p.append(nodo_libre(5880, 4080, "L-Tirosina", "9C", eda.TIROSINA, "m_aa_tyr", dx=140, dy=20, detalle="Precursor de Catecolaminas y Melanina"))
    p.append('</g>')

    # -------------------------------------------------------------------------
    # VÍA 25: CONMUTADOR VISUAL DE ESTADOS METABÓLICOS Y HORMONALES
    # -------------------------------------------------------------------------
    p.append('<g id="ruta_conmutador_estados" class="ruta-metabolica">')
    p.append(encabezado_via(5850, 4270, 25, "INTEGRACIÓN POR ESTADOS METABÓLICOS Y HORMONALES", "Conmutador de flujos energéticos • Posprandial vs Ayuno vs Ejercicio", color="#ea580c"))

    p.append("""
    <g transform="translate(5860, 4330)">
      <rect x="0" y="0" width="650" height="540" rx="12" fill="#fffbeb" stroke="#d97706" stroke-width="2.5"/>
      <text x="325" y="32" font-family="'Inter', sans-serif" font-size="14" font-weight="900" fill="#92400e" text-anchor="middle">CONMUTADOR DE FLUJOS ENERGÉTICOS INTERTISULARES</text>

      <g transform="translate(25, 55)">
        <rect x="0" y="0" width="290" height="140" rx="8" fill="#ffffff" stroke="#16a34a" stroke-width="2"/>
        <text x="145" y="24" font-family="'Inter', sans-serif" font-size="12" font-weight="900" fill="#15803d" text-anchor="middle">ESTADO POSPRANDIAL (INSULINA ↑)</text>
        <text x="145" y="46" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">• Hígado: Glucógeno ↑ + Lipogénesis ↑</text>
        <text x="145" y="68" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">• Adipocito: GLUT-4 ↑ + Síntesis TAG ↑</text>
        <text x="145" y="90" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">• Músculo: Glucógeno ↑ + Síntesis proteica ↑</text>
        <line x1="20" y1="102" x2="270" y2="102" stroke="#bbf7d0" stroke-width="1.5"/>
        <text x="145" y="122" font-family="'Inter', sans-serif" font-size="10" font-weight="900" fill="#166534" text-anchor="middle">ALMACENAMIENTO Y ANABOLISMO</text>
      </g>

      <g transform="translate(335, 55)">
        <rect x="0" y="0" width="290" height="140" rx="8" fill="#ffffff" stroke="#ea580c" stroke-width="2"/>
        <text x="145" y="24" font-family="'Inter', sans-serif" font-size="12" font-weight="900" fill="#c2410c" text-anchor="middle">AYUNO TEMPRANO (GLUCAGÓN ↑)</text>
        <text x="145" y="46" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">• Hígado: Glucogenólisis ↑ + GNG ↑</text>
        <text x="145" y="68" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">• Adipocito: Lipólisis masiva (ATGL/HSL)</text>
        <text x="145" y="90" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">• Músculo: β-Oxidación de AG (ahorra glucosa)</text>
        <line x1="20" y1="102" x2="270" y2="102" stroke="#fed7aa" stroke-width="1.5"/>
        <text x="145" y="122" font-family="'Inter', sans-serif" font-size="10" font-weight="900" fill="#9a3412" text-anchor="middle">MANTENIMIENTO DE LA NORMOGLUCEMIA</text>
      </g>

      <g transform="translate(25, 215)">
        <rect x="0" y="0" width="290" height="140" rx="8" fill="#ffffff" stroke="#7c3aed" stroke-width="2"/>
        <text x="145" y="24" font-family="'Inter', sans-serif" font-size="12" font-weight="900" fill="#6d28d9" text-anchor="middle">AYUNO PROLONGADO (CETONAS ↑)</text>
        <text x="145" y="46" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">• Hígado: Cetogénesis acelerada</text>
        <text x="145" y="68" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">• Cerebro: Consume β-Hidroxibutirato (60%)</text>
        <text x="145" y="90" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">• Proteólisis muscular: Disminuye marcadamente</text>
        <line x1="20" y1="102" x2="270" y2="102" stroke="#ddd6fe" stroke-width="1.5"/>
        <text x="145" y="122" font-family="'Inter', sans-serif" font-size="10" font-weight="900" fill="#5b21b6" text-anchor="middle">PRESERVACIÓN DE LA MASA MUSCULAR</text>
      </g>

      <g transform="translate(335, 215)">
        <rect x="0" y="0" width="290" height="140" rx="8" fill="#ffffff" stroke="#dc2626" stroke-width="2"/>
        <text x="145" y="24" font-family="'Inter', sans-serif" font-size="12" font-weight="900" fill="#b91c1c" text-anchor="middle">EJERCICIO VIGOROSO (AMPK ↑)</text>
        <text x="145" y="46" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">• Músculo: Glucógeno local ➔ + ATP rápido</text>
        <text x="145" y="68" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">• Glucólisis anaerobia: Genera Lactato</text>
        <text x="145" y="90" font-family="'Inter', sans-serif" font-size="10.5" font-weight="800" fill="#0f172a" text-anchor="middle">• Ciclo de Cori: Lactato ➔ Hígado ➔ Glucosa</text>
        <line x1="20" y1="102" x2="270" y2="102" stroke="#fecaca" stroke-width="1.5"/>
        <text x="145" y="122" font-family="'Inter', sans-serif" font-size="10" font-weight="900" fill="#991b1b" text-anchor="middle">REGENERACIÓN CONTINUA DE NAD⁺</text>
      </g>

      <g transform="translate(25, 375)">
        <rect x="0" y="0" width="600" height="145" rx="8" fill="#ffffff" stroke="#d97706" stroke-width="1.8"/>
        <text x="300" y="26" font-family="'Inter', sans-serif" font-size="12" font-weight="900" fill="#b45309" text-anchor="middle">LEYENDA DE FLUJOS DE COMBUSTIBLE INTERTISULAR</text>
        <text x="300" y="52" font-family="'Inter', sans-serif" font-size="11" font-weight="700" fill="#334155" text-anchor="middle">• Glucosa: Cerebro (obligatorio) • Eritrocitos (exclusivo) • Músculo/Hígado (almacén)</text>
        <text x="300" y="74" font-family="'Inter', sans-serif" font-size="11" font-weight="700" fill="#334155" text-anchor="middle">• Ácidos Grasos + Albúmina: Músculo y Miocardio en reposo • Hígado en ayuno</text>
        <text x="300" y="96" font-family="'Inter', sans-serif" font-size="11" font-weight="700" fill="#334155" text-anchor="middle">• Cuerpos Cetónicos: Riñón, Músculo y Adaptación Cerebral durante el ayuno</text>
        <text x="300" y="124" font-family="'Inter', sans-serif" font-size="10.5" font-weight="900" fill="#047857" text-anchor="middle">El Hígado actúa como el órgano amortiguador y distribuidor central del organismo</text>
      </g>
    </g>
    """)
    p.append('</g>')

    p.append("</g>")
    return "\n".join(p)


# =============================================================================
# REESTRUCTURACIÓN DE LA LEYENDA INSTITUCIONAL CENTRAL
# =============================================================================

def actualizar_bloque_leyenda_central(inner_svg):
    """
    Reestructura y amplía el bloque de leyenda institucional (3650 × 505 px) para aprovechar
    todo el espacio vertical y horizontal en sus 4 secciones:
    1. Vías Metabólicas (1–25) en 3 columnas amplias con badges r=13.5 y tipografía de 13.5/10.8 px.
    2. Convenciones y Efectores con cápsulas grandes (58×30 px), título de 13 px y subtítulo explicativo.
    3. Código de Colores con muestras cuadradas (26×26 px), título de 13 px y desglose funcional.
    4. Nomenclatura Enzimática (EC) ampliada a cuerpo 12–13.5 px ocupando toda la altura de la tarjeta.
    """
    vias_todas_col1 = [
        {"n": 1, "nombre": "Glucólisis", "resumen": "Glucosa → 2 Piruvato (+2 ATP, +2 NADH citosólico)", "color": "#0284c7"},
        {"n": 2, "nombre": "Gluconeogénesis", "resumen": "Piruvato / Lactato / Ala → Glucosa (4 rodeos irreversibles)", "color": "#7c3aed"},
        {"n": 3, "nombre": "Glucógeno (Síntesis y lisis)", "resumen": "Glucogenogénesis (GS) y Glucogenólisis (GP) citosólica", "color": "#b45309"},
        {"n": 4, "nombre": "Vía de las pentosas fosfato", "resumen": "G6P → 2 NADPH + Ribosa-5-P (Fase oxidativa y no oxidativa)", "color": "#059669"},
        {"n": 5, "nombre": "Complejo PDH (Piruvato DH)", "resumen": "Piruvato → Acetil-CoA + CO₂ + NADH (5 cofactores: TPP, Lip, CoA, FAD, NAD⁺)", "color": "#ea580c"},
        {"n": 6, "nombre": "Ciclo de Krebs (TCA)", "resumen": "Acetil-CoA → 2 CO₂ + 3 NADH + FADH₂ + GTP (Matriz mitocondrial)", "color": "#c2410c"},
        {"n": 7, "nombre": "Cadena Respiratoria & ATP Sintasa", "resumen": "Complejos I–IV y Fosforilación oxidativa por fuerza protón-motriz", "color": "#16a34a"},
        {"n": 8, "nombre": "Lanzaderas (Malato-Asp / G3P)", "resumen": "Transferencia de equivalentes reductores (NADH citosólico → MMI)", "color": "#0284c7"},
    ]

    vias_todas_col2 = [
        {"n": 9, "nombre": "β-oxidación (y lanzadera carnitina)", "resumen": "Palmitoil-CoA (16C) → 8 Acetil-CoA + 7 FADH₂ + 7 NADH", "color": "#b45309"},
        {"n": 10, "nombre": "Lipogénesis de novo (ACC / FAS)", "resumen": "Acetil-CoA → Malonil-CoA → Palmitato (consumo de 14 NADPH)", "color": "#0d9488"},
        {"n": 11, "nombre": "Cetogénesis hepática", "resumen": "Acetil-CoA → HMG-CoA → Acetoacetato, D-β-Hidroxibutirato y Acetona", "color": "#be123c"},
        {"n": 12, "nombre": "Síntesis de colesterol", "resumen": "Acetil-CoA → HMG-CoA → Mevalonato (HMGCR) → Escualeno → Colesterol", "color": "#4f46e5"},
        {"n": "12B", "nombre": "Destinos de esqueletos carbonados", "resumen": "Convergencia de los 20 aminoácidos (glucogénicos y cetogénicos)", "color": "#2563eb"},
        {"n": 13, "nombre": "Transaminación y desaminación", "resumen": "Aminotransferasas (ALT/AST con PLP) y Glutamato DH → NH₄⁺", "color": "#2563eb"},
        {"n": 14, "nombre": "Ciclo de la urea (Ornitina)", "resumen": "NH₄⁺ + HCO₃⁻ + Aspartato → Urea excretable (CPS-I a Arginasa)", "color": "#0891b2"},
        {"n": 15, "nombre": "Biosíntesis de nucleótidos", "resumen": "Síntesis de novo y salvamento de Purinas (IMP/AMP/GMP) y Pirimidinas", "color": "#0284c7"},
        {"n": 16, "nombre": "Catabolismo de nucleótidos", "resumen": "Purinas → Hipoxantina → Xantina → Ácido Úrico; Pirimidinas → β-Ala", "color": "#475569"},
    ]

    vias_todas_col3 = [
        {"n": 17, "nombre": "Ciclo de Cori (Músculo ⇄ Hígado)", "resumen": "Lactato muscular anaeróbico reciclado a Glucosa hepática", "color": "#9f1239"},
        {"n": 18, "nombre": "Digestión y absorción de lípidos", "resumen": "Sales biliares → Micela mixta → Enterocito (REL) → Quilomicrón", "color": "#0d9488"},
        {"n": 19, "nombre": "Tejido adiposo (lipólisis secuencial)", "resumen": "TAG → ATGL → DAG → HSL → 2-MAG → MGL → 3 AG libres + Glicerol", "color": "#ea580c"},
        {"n": 20, "nombre": "Músculo esquelético y sarcómero", "resumen": "Contracción actina-miosina dependiente de ATP/Ca²⁺; Cori y Cahill", "color": "#9f1239"},
        {"n": 21, "nombre": "Cerebro y combustibles neuronales", "resumen": "Barrera hematoencefálica: Glucosa (GLUT1/3) y cuerpos cetónicos (MCT)", "color": "#2563eb"},
        {"n": 22, "nombre": "Lipoproteínas plasmáticas", "resumen": "Transporte endógeno VLDL → IDL → LDL (ApoB-100) y reverso HDL", "color": "#2563eb"},
        {"n": 23, "nombre": "Biosíntesis de TAG y fosfolípidos", "resumen": "Vía de Kennedy: G3P → LPA → Ácido Fosfatídico → DAG → TAG / PC", "color": "#7c3aed"},
        {"n": 24, "nombre": "Biosíntesis de AA no esenciales", "resumen": "Síntesis de Ala, Ser, Gly, Cys, Asp, Asn, Glu, Gln, Pro y Tyr", "color": "#059669"},
        {"n": 25, "nombre": "Integración y conmutador hormonal", "resumen": "Coordinación intertisular: Estado Posprandial (Insulina) vs Ayuno", "color": "#ea580c"},
    ]

    def render_col_vias(items, x_offset, titulo):
        svg_items = []
        for i, v in enumerate(items):
            y_pos = i * 42
            nom = v['nombre'].replace('&', '&amp;')
            res = v['resumen'].replace('&', '&amp;')
            fs_num = "9.5" if len(str(v['n'])) > 2 else "11"
            svg_items.append(f'''
            <g id="badge_leyenda_{v['n']}" class="badge-via" data-via="{v['n']}" transform="translate(0, {y_pos})" style="cursor: pointer;">
              <circle cx="14" cy="4" r="13.5" fill="{v['color']}"/>
              <text x="14" y="8" fill="#ffffff" font-size="{fs_num}" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">{v['n']}</text>
              <text x="35" y="1" fill="#0f172a" font-size="13.5" font-weight="800" font-family="'Inter', sans-serif">{nom}</text>
              <text x="35" y="17" fill="#475569" font-size="10.2" font-weight="600" font-family="'Inter', sans-serif">{res}</text>
            </g>''')
        return f'''
        <g transform="translate({x_offset}, 118)">
          <text x="0" y="-16" fill="#0284c7" font-size="14" font-weight="900" font-family="'Inter', sans-serif" letter-spacing="0.8">{titulo}</text>
          {''.join(svg_items)}
        </g>'''

    col1_svg = render_col_vias(vias_todas_col1, 35, "VÍAS METABÓLICAS (1–8):")
    col2_svg = render_col_vias(vias_todas_col2, 600, "VÍAS METABÓLICAS (9–16):")
    col3_svg = render_col_vias(vias_todas_col3, 1175, "VÍAS DE INTEGRACIÓN Y ÓRGANOS (17–25):")

    convenciones_data = [
        ("(+)", "#dcfce7", "#16a34a", "#15803d", "Activador alostérico (+)", "Efector positivo que incrementa la afinidad o Vmáx enzimática"),
        ("(-)", "#fee2e2", "#dc2626", "#b91c1c", "Inhibidor alostérico (-)", "Efector negativo o retroinhibición por producto final"),
        ("(P)", "#fef3c7", "#d97706", "#b45309", "Modificación covalente (P)", "Regulación hormonal por fosforilación / desfosforilación"),
        ("⇄", "#f1f5f9", "#64748b", "#0f172a", "Reacción reversible (⇄)", "Etapa cercana al equilibrio termodinámico (ΔG ≈ 0)"),
        ("→", "#ffedd5", "#ea580c", "#c2410c", "Reacción irreversible (→)", "Paso limitante exergónico (ΔG ≪ 0 · punto de control)"),
        ("- - →", "#e0f2fe", "#0284c7", "#0369a1", "Conexión inter-vía (- - →)", "Flujo de metabolitos entre compartimentos o rutas"),
        ("▭", "#ede9fe", "#7c3aed", "#6d28d9", "Transportador de membrana", "Proteínas integrales: GLUT, MPC, CACT, AGC, OGC, MCT"),
        ("[nC]", "#ffedd5", "#ea580c", "#ea580c", "Conteo de carbonos [nC]", "Número de átomos de carbono del esqueleto metabólico"),
    ]
    simbolos_svg = []
    for i, (sim, bg, stroke, fg, tit, sub) in enumerate(convenciones_data):
        y_s = i * 46
        simbolos_svg.append(f'''
        <g transform="translate(0, {y_s})">
          <rect x="0" y="-12" width="56" height="30" rx="7" fill="{bg}" stroke="{stroke}" stroke-width="1.5"/>
          <text x="28" y="8" fill="{fg}" font-size="13" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">{sim}</text>
          <text x="68" y="1" fill="#0f172a" font-size="13" font-weight="800" font-family="'Inter', sans-serif">{tit}</text>
          <text x="68" y="17" fill="#475569" font-size="10.2" font-weight="600" font-family="'Inter', sans-serif">{sub}</text>
        </g>''')

    colores_data = [
        ("#ea580c", "#ffedd5", "Flujo principal de carbono", "Ejes catabólicos centrales (Glucólisis, PDH, Krebs)"),
        ("#7c3aed", "#ede9fe", "Gluconeogénesis y Fosfolípidos", "Rodeos anabólicos irreversibles y vía de Kennedy"),
        ("#b45309", "#fef3c7", "Glucógeno y β-Oxidación", "Movilización de reservas energéticas y acil-CoA"),
        ("#059669", "#d1fae5", "Pentosas Fosfato y Biosíntesis AA", "Generación de poder reductor (NADPH) y anabolismo"),
        ("#2563eb", "#dbeafe", "Metabolismo Nitrogenado y SNC", "Transaminación, Ciclo de la Urea y lipoproteínas"),
        ("#16a34a", "#dcfce7", "(+) Activación / Síntesis de ATP", "Estimulación alostérica y fosforilación oxidativa"),
        ("#dc2626", "#fee2e2", "(-) Inhibición / Consumo de ATP", "Freno alostérico, patologías y gasto energético"),
        ("#ca8a04", "#fef9c3", "(P) Control Hormonal Covalente", "Señalización Insulina (desfosforila) vs Glucagón (PKA)"),
    ]
    colores_svg = []
    for i, (col, bg, tit, sub) in enumerate(colores_data):
        y_c = i * 46
        colores_svg.append(f'''
        <g transform="translate(0, {y_c})">
          <rect x="0" y="-10" width="26" height="26" rx="7" fill="{bg}" stroke="{col}" stroke-width="2"/>
          <circle cx="13" cy="3" r="6.5" fill="{col}"/>
          <text x="38" y="1" fill="#0f172a" font-size="12.8" font-weight="800" font-family="'Inter', sans-serif">{tit}</text>
          <text x="38" y="17" fill="#475569" font-size="10.2" font-weight="600" font-family="'Inter', sans-serif">{sub}</text>
        </g>''')

    nuevo_bloque_leyenda = f'''<g id="bloque_leyenda" data-arrastrable="1" transform="translate(100, 4220)" filter="url(#shadowCard)">
      <!-- Fondo ampliado a 505 px de alto para alinear con el bloque de autoría -->
      <rect width="3650" height="505" rx="22" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.8" />
      <path d="M 0 22 Q 0 0 22 0 L 3628 0 Q 3650 0 3650 22 L 3650 10 L 0 10 Z" fill="url(#gradHeaderAutoria)" />

      <!-- Encabezado -->
      <g transform="translate(35, 26)">
        <rect x="0" y="0" width="250" height="30" rx="7" fill="#e0f2fe" stroke="#0284c7" stroke-width="1.4" />
        <text x="125" y="20" fill="#0369a1" font-size="12.5" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle" letter-spacing="1">GUÍA Y CONVENCIONES</text>
        <text x="270" y="22" fill="#0f172a" font-size="21" font-weight="900" font-family="'Inter', sans-serif">LEYENDA DE VÍAS METABÓLICAS &amp; CONTROL ALOSTÉRICO / COVALENTE</text>
        <rect x="1480" y="-1" width="900" height="32" rx="8" fill="#fef3c7" stroke="#d97706" stroke-width="1.3"/>
        <text x="1496" y="20" fill="#92400e" font-size="12.5" font-weight="800" font-family="'Inter', sans-serif">[Nota] Célula didáctica integrada: Gluconeogénesis, Cetogénesis y Ciclo de la Urea son primordialmente hepáticos</text>
      </g>
      <line x1="35" y1="72" x2="3615" y2="72" stroke="#e2e8f0" stroke-width="1.8" />

      <!-- Columnas 1, 2 y 3: Las 25 Vías Metabólicas -->
      {col1_svg}
      {col2_svg}
      {col3_svg}

      <line x1="1765" y1="88" x2="1765" y2="485" stroke="#e2e8f0" stroke-width="2" />

      <!-- Columna 4: Convenciones y Efectores -->
      <g transform="translate(1790, 118)">
        <text x="0" y="-16" fill="#0f766e" font-size="14" font-weight="900" font-family="'Inter', sans-serif" letter-spacing="0.8">CONVENCIONES Y EFECTORES:</text>
        {''.join(simbolos_svg)}
      </g>

      <line x1="2485" y1="88" x2="2485" y2="485" stroke="#e2e8f0" stroke-width="2" />

      <!-- Columna 5: Código de Colores -->
      <g transform="translate(2510, 118)">
        <text x="0" y="-16" fill="#b45309" font-size="14" font-weight="900" font-family="'Inter', sans-serif" letter-spacing="0.8">CÓDIGO DE COLORES:</text>
        {''.join(colores_svg)}
      </g>

      <line x1="3020" y1="88" x2="3020" y2="485" stroke="#e2e8f0" stroke-width="2" />

      <!-- Columna 6: Nomenclatura Enzimática (EC) -->
      <g id="leyenda_col_ec" transform="translate(3045, 118)">
        <text x="0" y="-16" fill="#7c3aed" font-size="14" font-weight="900" font-family="'Inter', sans-serif" letter-spacing="0.8">NOMENCLATURA ENZIMÁTICA (EC):</text>

        <!-- Header badge y título -->
        <g transform="translate(0, 4)">
          <rect x="0" y="-12" width="106" height="28" rx="6" fill="#f5f3ff" stroke="#c4b5fd" stroke-width="1.5"/>
          <text x="53" y="7" fill="#6d28d9" font-size="13" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">EC x.x.x.x</text>
          <text x="118" y="7" fill="#0f172a" font-size="13.5" font-weight="800" font-family="'Inter', sans-serif">Comisión de Enzimas (Enzyme Commission)</text>
        </g>

        <!-- Intro -->
        <text x="0" y="42" fill="#475569" font-size="11.5" font-weight="600" font-family="'Inter', sans-serif">Código internacional de 4 cifras que clasifica cada enzima según la reacción química catalizada:</text>

        <!-- 1.ª Cifra -->
        <text x="0" y="72" fill="#1e293b" font-size="12.5" font-weight="800" font-family="'Inter', sans-serif"><tspan fill="#7c3aed" font-weight="900">1.ª cifra</tspan> · Clase principal de reacción (clases 1 a 7):</text>

        <!-- 7 Clases en 2 columnas -->
        <g transform="translate(0, 96)">
          <g transform="translate(0, 0)">
            <rect x="0" y="-12" width="23" height="23" rx="5" fill="#ede9fe" stroke="#a78bfa" stroke-width="1.3"/>
            <text x="11.5" y="4.5" fill="#6d28d9" font-size="11.5" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">1</text>
            <text x="32" y="4.5" fill="#334155" font-size="11.5" font-family="'Inter', sans-serif"><tspan font-weight="800" fill="#0f172a">Oxidorreductasas</tspan> (redox / e⁻)</text>
          </g>
          <g transform="translate(0, 32)">
            <rect x="0" y="-12" width="23" height="23" rx="5" fill="#ede9fe" stroke="#a78bfa" stroke-width="1.3"/>
            <text x="11.5" y="4.5" fill="#6d28d9" font-size="11.5" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">2</text>
            <text x="32" y="4.5" fill="#334155" font-size="11.5" font-family="'Inter', sans-serif"><tspan font-weight="800" fill="#0f172a">Transferasas</tspan> (transfieren grupos)</text>
          </g>
          <g transform="translate(0, 64)">
            <rect x="0" y="-12" width="23" height="23" rx="5" fill="#ede9fe" stroke="#a78bfa" stroke-width="1.3"/>
            <text x="11.5" y="4.5" fill="#6d28d9" font-size="11.5" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">3</text>
            <text x="32" y="4.5" fill="#334155" font-size="11.5" font-family="'Inter', sans-serif"><tspan font-weight="800" fill="#0f172a">Hidrolasas</tspan> (ruptura con H₂O)</text>
          </g>
          <g transform="translate(0, 96)">
            <rect x="0" y="-12" width="23" height="23" rx="5" fill="#ede9fe" stroke="#a78bfa" stroke-width="1.3"/>
            <text x="11.5" y="4.5" fill="#6d28d9" font-size="11.5" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">4</text>
            <text x="32" y="4.5" fill="#334155" font-size="11.5" font-family="'Inter', sans-serif"><tspan font-weight="800" fill="#0f172a">Liasas</tspan> (adición/ruptura sin H₂O)</text>
          </g>
        </g>

        <g transform="translate(290, 96)">
          <g transform="translate(0, 0)">
            <rect x="0" y="-12" width="23" height="23" rx="5" fill="#ede9fe" stroke="#a78bfa" stroke-width="1.3"/>
            <text x="11.5" y="4.5" fill="#6d28d9" font-size="11.5" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">5</text>
            <text x="32" y="4.5" fill="#334155" font-size="11.5" font-family="'Inter', sans-serif"><tspan font-weight="800" fill="#0f172a">Isomerasas</tspan> (reordenamiento)</text>
          </g>
          <g transform="translate(0, 32)">
            <rect x="0" y="-12" width="23" height="23" rx="5" fill="#ede9fe" stroke="#a78bfa" stroke-width="1.3"/>
            <text x="11.5" y="4.5" fill="#6d28d9" font-size="11.5" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">6</text>
            <text x="32" y="4.5" fill="#334155" font-size="11.5" font-family="'Inter', sans-serif"><tspan font-weight="800" fill="#0f172a">Ligasas</tspan> (unión con gasto de ATP)</text>
          </g>
          <g transform="translate(0, 64)">
            <rect x="0" y="-12" width="23" height="23" rx="5" fill="#ede9fe" stroke="#a78bfa" stroke-width="1.3"/>
            <text x="11.5" y="4.5" fill="#6d28d9" font-size="11.5" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">7</text>
            <text x="32" y="4.5" fill="#334155" font-size="11.5" font-family="'Inter', sans-serif"><tspan font-weight="800" fill="#0f172a">Translocasas</tspan> (bombas/transporte)</text>
          </g>
        </g>

        <!-- 2.ª y 3.ª Cifras -->
        <g transform="translate(0, 232)">
          <rect x="0" y="-12" width="68" height="24" rx="5" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="1.3"/>
          <text x="34" y="4.5" fill="#0f172a" font-size="11" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">2.ª y 3.ª</text>
          <text x="80" y="4.5" fill="#334155" font-size="11.5" font-family="'Inter', sans-serif"><tspan font-weight="800" fill="#0f172a">Subclase y sub-subclase:</tspan> enlace químico, grupo donador y aceptor.</text>
        </g>

        <!-- 4.ª Cifra -->
        <g transform="translate(0, 268)">
          <rect x="0" y="-12" width="68" height="24" rx="5" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="1.3"/>
          <text x="34" y="4.5" fill="#0f172a" font-size="11" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">4.ª cifra</text>
          <text x="80" y="4.5" fill="#334155" font-size="11.5" font-family="'Inter', sans-serif"><tspan font-weight="800" fill="#0f172a">Número serie:</tspan> identificador específico de la enzima y su sustrato.</text>
        </g>

        <!-- Tarjeta de ejemplo ampliada -->
        <g transform="translate(0, 298)">
          <rect x="0" y="0" width="575" height="62" rx="9" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>
          <text x="16" y="24" fill="#7c3aed" font-size="11.5" font-weight="900" font-family="'JetBrains Mono', monospace">Ejemplo:</text>
          <text x="88" y="24" fill="#0f172a" font-size="12.5" font-weight="900" font-family="'JetBrains Mono', monospace">EC 2.7.1.1 · Hexoquinasa / Glucoquinasa</text>
          <text x="16" y="46" fill="#475569" font-size="10.5" font-weight="700" font-family="'Inter', sans-serif">2: Transferasa ➔ 7: Fosfotransferasa ➔ 1: Aceptor grupo hidroxilo (-OH) ➔ 1: D-hexosa-6-fosfotransferasa</text>
        </g>
      </g>
    </g>'''

    patron_bloque = r'<g id="bloque_leyenda"[\s\S]*?(?=\s*<!-- BLOQUE INSTITUCIONAL Y AUTORÍA)'
    if re.search(patron_bloque, inner_svg):
        inner_svg = re.sub(patron_bloque, nuevo_bloque_leyenda + "\n", inner_svg, count=1)

    return inner_svg


# =============================================================================
# ENSAMBLAJE FINAL DEL PÓSTER VECTORIAL COMPLETO
# =============================================================================

def ensamblar_mapa_ampliado():
    print(f"1. Leyendo mapa central original: {RUTA_ORIGINAL_HTML}")
    with open(RUTA_ORIGINAL_HTML, "r", encoding="utf-8") as f:
        html_orig = f.read()

    svg_start = html_orig.find("<svg")
    if svg_start == -1:
        raise ValueError("No se encontró la etiqueta <svg en el archivo original")
    svg_tag_end = html_orig.find(">", svg_start) + 1
    svg_close = html_orig.rfind("</svg>")
    inner_svg_orig = html_orig[svg_tag_end:svg_close]

    print(f"   ✓ Mapa original extraído ({len(inner_svg_orig):,} caracteres)")

    # Actualizar la leyenda central para incluir las nuevas vías y 'CÓDIGO DE COLORES:'
    inner_svg_orig = actualizar_bloque_leyenda_central(inner_svg_orig)
    print("   ✓ Leyenda institucional actualizada con Vías 18–25 y rótulo corregido")

    css_fonts = cargar_fuentes_base64()

    W_CANVAS = 7320
    H_CANVAS = 5120
    VB_X = -760
    VB_Y = 0

    fondo_izq = construir_fondo_izquierdo()
    fondo_der = construir_fondo_derecho()
    banda_izq = construir_banda_izquierda()
    banda_der = construir_banda_derecha()

    svg_final = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W_CANVAS}" height="{H_CANVAS}" viewBox="{VB_X} {VB_Y} {W_CANVAS} {H_CANVAS}">
    <style>
      {css_fonts}
      text {{ font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
    </style>
    <defs>
      <linearGradient id="print_gradPlasma" x1="0" y1="350" x2="0" y2="431.5" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#450a0a" stop-opacity="0.95"/>
        <stop offset="65%" stop-color="#7f1d1d" stop-opacity="0.9"/>
        <stop offset="100%" stop-color="#991b1b" stop-opacity="0.85"/>
      </linearGradient>

      <marker id="arrowOrange" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto">
        <path d="M0,0 L9,4.5 L0,9 Z" fill="#ea580c"/>
      </marker>
      <marker id="arrowTeal" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto">
        <path d="M0,0 L9,4.5 L0,9 Z" fill="#0d9488"/>
      </marker>
    </defs>

    <!-- 1. Fondo base del lienzo completo -->
    <g id="print_fondo_base">
      <rect x="{VB_X}" y="{VB_Y}" width="{W_CANVAS}" height="{H_CANVAS}" fill="#f1f5f9" />
    </g>

    <!-- 2. Extensiones laterales biológicas continuas (con torrente vascular a Y=350..418) -->
    {fondo_izq}
    {fondo_der}

    <!-- 3. Contenido íntegro del mapa central original con leyenda actualizada -->
    {inner_svg_orig}

    <!-- 4. Contenidos de ampliación temática en las bandas laterales -->
    {banda_izq}
    {banda_der}
</svg>"""

    print("2. Aplicando calibraciones y correcciones biológicas validadas...")
    from correcciones_mapa import aplicar_correcciones_mapa
    svg_final = aplicar_correcciones_mapa(svg_final)

    print(f"   Escribiendo SVG ampliado en: {RUTA_OUT_SVG}")
    with open(RUTA_OUT_SVG, "w", encoding="utf-8") as f:
        f.write(svg_final)

    print("3. Generando visor interactivo enriquecido de 25 vías...")
    html_final = construir_html_mapa_ampliado(svg_final, W_CANVAS, H_CANVAS, VB_X, VB_Y)

    print(f"   Escribiendo HTML visor interactivo en: {RUTA_OUT_HTML}")
    with open(RUTA_OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_final)

    # Guardar copias directas en versiones_html/
    ruta_copia_html1 = os.path.join(DIR_HTML, "mapa_cartulina_ampliado.html")
    ruta_copia_html2 = os.path.join(DIR_HTML, "mapa_ampliado_interactivo.html")
    ruta_copia_html_num = os.path.join(DIR_HTML, "01_mapa_ampliado_completo_25_vias.html")
    ruta_copia_index = os.path.join(DIR_HTML, "index.html")
    with open(ruta_copia_html1, "w", encoding="utf-8") as f:
        f.write(html_final)
    with open(ruta_copia_html2, "w", encoding="utf-8") as f:
        f.write(html_final)
    with open(ruta_copia_html_num, "w", encoding="utf-8") as f:
        f.write(html_final)
    with open(ruta_copia_index, "w", encoding="utf-8") as f:
        f.write(html_final)
    print(f"   ✓ Copias interactivas guardadas en:")
    print(f"     - {ruta_copia_html_num} (Entregable principal numerado)")
    print(f"     - {ruta_copia_html1}")
    print(f"     - {ruta_copia_html2}")
    print(f"     - {ruta_copia_index}")

    # Exportación con rsvg-convert a PDF y PNG
    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        print("4. Generando PDF imprimible vectorial a tamaño completo (1200 × 840 mm) con rsvg-convert...")
        cmd_pdf = [
            rsvg, "-f", "pdf",
            "-w", "1200mm",
            "-h", "840mm",
            "--page-width", "1200mm",
            "--page-height", "840mm",
            "-o", RUTA_OUT_PDF,
            RUTA_OUT_SVG
        ]
        subprocess.run(cmd_pdf, check=True)
        print(f"   ✓ PDF vectorial generado con éxito: {RUTA_OUT_PDF}")

        # Copia de seguridad en versiones_impresion/
        shutil.copy2(RUTA_OUT_PDF, RUTA_COPIA_PDF)
        ruta_copia_pdf_num = os.path.join(DIR_IMPRESION, "01_mapa_ampliado_completo_120x90cm.pdf")
        shutil.copy2(RUTA_OUT_PDF, ruta_copia_pdf_num)
        ruta_copia_pdf_full = os.path.join(DIR_IMPRESION, "01_mapa_ampliado_completo_tamano_completo.pdf")
        shutil.copy2(RUTA_OUT_PDF, ruta_copia_pdf_full)
        ruta_copia_pdf_84 = os.path.join(DIR_IMPRESION, "01_mapa_ampliado_completo_120x84cm.pdf")
        shutil.copy2(RUTA_OUT_PDF, ruta_copia_pdf_84)
        print(f"   ✓ Copias guardadas en:")
        print(f"     - {ruta_copia_pdf_num} (Entregable principal PDF)")
        print(f"     - {ruta_copia_pdf_full}")
        print(f"     - {ruta_copia_pdf_84}")
        print(f"     - {RUTA_COPIA_PDF}")

        print("5. Generando vista previa PNG en alta resolución (2400 × 1678 px)...")
        cmd_png = [
            rsvg,
            "-w", "2400",
            "-h", "1678",
            "-o", RUTA_OUT_PNG,
            RUTA_OUT_SVG
        ]
        subprocess.run(cmd_png, check=True)
        print(f"   ✓ Vista previa PNG generada con éxito: {RUTA_OUT_PNG}")
    else:
        print("   ⚠ rsvg-convert no encontrado en el sistema; solo se crearon SVG y HTML.")

    print("\n=======================================================")
    print("¡AMPLIACIÓN DEL TEMARIO GENERADA EXITOSAMENTE!")
    print("=======================================================")


if __name__ == "__main__":
    ensamblar_mapa_ampliado()
