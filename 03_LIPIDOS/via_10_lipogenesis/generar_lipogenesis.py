#!/usr/bin/env python3
"""
GENERADOR DE LA LIPOGÉNESIS (SÍNTESIS DE NOVO DE ÁCIDOS GRASOS)
================================================================
Diseñado en concordancia 100% estricta con el estilo editorial de:
- 01_CARBOHIDRATOS/via_01_glucolisis/Glucolisis.svg
- 02_RESPIRACION_Y_ENERGIA/via_06_ciclo_de_krebs/Ciclo_de_Krebs.svg
- 03_LIPIDOS/via_09_beta_oxidacion/Beta_Oxidacion.svg

Características:
- Lienzo vertical clásico de 1000 x 2650 px.
- Flujo central libre sobre fondo biológico real (Matriz mitocondrial arriba ➔ Citosol abajo).
- Sin tarjetas ni globos artificiales; metabolitos y enzimas libres.
- Trazos oscuros #0f172a, oxígenos en rojo #dc2626, OH en azul #0284c7, S-CoA en púrpura #7c3aed, S-ACP en verde azulado #0d9488.
- Todas las rutas y curvas de Bézier tienen fill="none" (cero polígonos/triángulos negros).
- Todo elemento móvil identificado con data-arrastrable="1" e IDs semánticos.
"""

from pathlib import Path
from estructuras_lipogenesis import (
    CITRATO,
    ACETIL_COA_LIPO,
    MALONIL_COA,
    ACETOACETIL_ACP,
    D_BETA_HIDROXIACIL_ACP,
    TRANS_DELTA2_ENOIL_ACP,
    BUTIRIL_ACP,
    PALMITATO_LIBRE
)
from entorno_lipogenesis import DEFS_ENTORNO_LIPOGENESIS, generar_entorno_lipogenesis_svg

DEFS_FLECHAS_SVG = """
<marker id="arrowFlow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
  <path d="M 0 0 L 6 3 L 0 6 Z" fill="#ea580c" />
</marker>
<marker id="arrowRed" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto">
  <path d="M 0 0 L 5 2.5 L 0 5 Z" fill="#dc2626" />
</marker>
<marker id="arrowSlate" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto">
  <path d="M 0 0 L 5 2.5 L 0 5 Z" fill="#475569" />
</marker>
<marker id="arrowGreen" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto">
  <path d="M 0 0 L 5 2.5 L 0 5 Z" fill="#059669" />
</marker>
<marker id="arrowBlue" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto">
  <path d="M 0 0 L 5 2.5 L 0 5 Z" fill="#0284c7" />
</marker>
<marker id="arrowPurple" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto">
  <path d="M 0 0 L 5 2.5 L 0 5 Z" fill="#7c3aed" />
</marker>
<marker id="arrowTeal" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto">
  <path d="M 0 0 L 5 2.5 L 0 5 Z" fill="#0d9488" />
</marker>
"""

CABECERA_HTML = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Lipogénesis (Síntesis de Ácidos Grasos) en Entorno Biológico Real</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&family=JetBrains+Mono:wght@600;700;800&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Inter', sans-serif;
      background: #e2e8f0;
      color: #0f172a;
      padding: 30px 15px;
      display: flex;
      flex-direction: column;
      align-items: center;
    }
    .lienzo-svg {
      width: 1000px;
      background: #ffffff;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      box-shadow: 0 15px 35px rgba(0, 0, 0, 0.12);
      overflow: hidden;
    }
    svg { display: block; width: 100%; height: auto; }
  </style>
</head>
<body>
  <div class="lienzo-svg">
    <svg width="1000" height="2650" viewBox="0 0 1000 2650" xmlns="http://www.w3.org/2000/svg">
      <defs>
        """ + DEFS_FLECHAS_SVG + DEFS_ENTORNO_LIPOGENESIS + """
      </defs>
"""

PIE_HTML = """
    </svg>
  </div>
</body>
</html>
"""

def crear_metabolito(x, y, id_tag, nombre, carbonos, detalle="", svg_estructura="", texto_izquierda=False):
    """Construye un metabolito libre idéntico al estándar de Glucólisis y Beta-Oxidación."""
    if texto_izquierda:
        pos_estructura = "translate(150, 0)"
        pos_texto = "translate(130, 25)"
        alineacion = 'text-anchor="end"'
    else:
        pos_estructura = "translate(0, 0)"
        pos_texto = "translate(275, 25)"
        alineacion = ''

    return f"""
    <!-- Metabolito: {nombre} -->
    <g id="{id_tag}" data-arrastrable="1" transform="translate({x}, {y})">
      <g transform="{pos_estructura}">
        {svg_estructura}
      </g>
      <g transform="{pos_texto}">
        <text x="0" y="0" fill="#0f172a" font-size="16.5" font-weight="800" font-family="'Inter', sans-serif" {alineacion}>{nombre}</text>
        <text x="0" y="18" fill="#ea580c" font-size="12" font-weight="700" font-family="'JetBrains Mono', monospace" {alineacion}>{carbonos}</text>
        <text x="0" y="34" fill="#64748b" font-size="11" font-family="'Inter', sans-serif" {alineacion}>{detalle}</text>
      </g>
    </g>
    """

def crear_reaccion(x, y, id_tag, enzima, ec="", regulacion="", entra_energia="", sale_energia="", 
                   es_ganancia=False, entrada_agua=False, salida_agua=False, entrada_coa=False, 
                   es_nadph=False, altura=55):
    """Genera una reacción con arcos curvados idéntica a Glucólisis y Ciclo de Krebs."""
    curvas_energia = ""
    
    # 1. Entrada de energía o reactivo (desde la izquierda hacia el centro)
    if entra_energia:
        if es_nadph:
            color_entrada = "#0d9488"
            marcador_entrada = "url(#arrowTeal)"
        elif es_ganancia:
            color_entrada = "#475569"
            marcador_entrada = "url(#arrowSlate)"
        else:
            color_entrada = "#dc2626"
            marcador_entrada = "url(#arrowRed)"

        curvas_energia += f"""
        <path d="M -80 10 Q -30 10 -4 20" fill="none" stroke="{color_entrada}" stroke-width="1.8" marker-end="{marcador_entrada}"/>
        <text x="-85" y="13" fill="{color_entrada}" font-size="11" font-weight="800" font-family="'Inter', sans-serif" text-anchor="end">{entra_energia}</text>
        """
        
    # 2. Salida de producto energético (desde el centro hacia la izquierda)
    if sale_energia:
        if es_nadph:
            color_salida = "#475569"
            marcador_salida = "url(#arrowSlate)"
        elif es_ganancia:
            color_salida = "#059669"
            marcador_salida = "url(#arrowGreen)"
        else:
            color_salida = "#475569"
            marcador_salida = "url(#arrowSlate)"

        curvas_energia += f"""
        <path d="M -4 26 Q -30 36 -80 36" fill="none" stroke="{color_salida}" stroke-width="1.8" marker-end="{marcador_salida}"/>
        <text x="-85" y="39" fill="{color_salida}" font-size="11" font-weight="800" font-family="'Inter', sans-serif" text-anchor="end">{sale_energia}</text>
        """

    # 3. Entrada o salida de agua
    if entrada_agua:
        curvas_energia += f"""
        <path d="M -75 16 Q -25 16 -4 26" fill="none" stroke="#0284c7" stroke-width="1.8" marker-end="url(#arrowBlue)"/>
        <text x="-80" y="19" fill="#0284c7" font-size="11" font-weight="800" font-family="'Inter', sans-serif" text-anchor="end">+ 1 H₂O</text>
        """
    elif salida_agua:
        curvas_energia += f"""
        <path d="M -4 26 Q -25 36 -75 36" fill="none" stroke="#0284c7" stroke-width="1.8" marker-end="url(#arrowBlue)"/>
        <text x="-80" y="39" fill="#0284c7" font-size="11" font-weight="800" font-family="'Inter', sans-serif" text-anchor="end">- 1 H₂O</text>
        """

    # 4. Entrada de Coenzima A
    if entrada_coa:
        curvas_energia += f"""
        <path d="M -75 16 Q -25 16 -4 26" fill="none" stroke="#7c3aed" stroke-width="1.8" marker-end="url(#arrowPurple)"/>
        <text x="-80" y="19" fill="#7c3aed" font-size="11" font-weight="800" font-family="'Inter', sans-serif" text-anchor="end">+ 1 CoA-SH</text>
        """

    # Rótulo de regulación
    reg_svg = ""
    if regulacion:
        reg_svg = f"""<text x="0" y="27" fill="#059669" font-size="10" font-weight="800" font-family="'Inter', sans-serif">{regulacion}</text>"""

    return f"""
    <!-- Reacción: {enzima} -->
    <g id="{id_tag}" data-arrastrable="1" transform="translate({x}, {y})">
      <!-- Flecha central de flujo -->
      <line x1="0" y1="0" x2="0" y2="{altura}" stroke="#ea580c" stroke-width="2.6" marker-end="url(#arrowFlow)"/>
      
      <!-- Acoplamiento de reactivos y energía -->
      {curvas_energia}
      
      <!-- Textos informativos de la enzima a la derecha -->
      <g transform="translate(18, 14)">
        <text x="0" y="0" fill="#0f172a" font-size="12.5" font-weight="800" font-family="'Inter', sans-serif">{enzima}</text>
        <text x="0" y="14" fill="#64748b" font-size="10" font-family="'JetBrains Mono', monospace">{ec}</text>
        {reg_svg}
      </g>
    </g>
    """

def generar_svg_completo():
    """Genera el contenido SVG total de la Lipogénesis."""
    partes = []

    # 1. Fondo celular y compartimentos (MMI en y=300-345)
    partes.append(generar_entorno_lipogenesis_svg(ancho=1000, alto=2650, y_mmi_ini=300, y_mmi_fin=345))

    # Eje central de las reacciones: x = 385. Metabolitos: x = 240
    x_eje = 385
    x_metab = 240

    # =========================================================================
    # FASE 1: ORIGEN MITOCONDRIAL DEL CITRATO Y SU TRANSPORTE (MMI)
    # =========================================================================
    # El acetil-CoA no atraviesa la MMI: se condensa con oxalacetato para
    # formar citrato, que sí puede salir al citosol.
    partes.append(f"""
    <!-- Sustratos de la citrato sintasa: acetil-CoA confinado a la matriz -->
    <g id="m_acetil_coa_matriz" data-arrastrable="1" transform="translate(95, 55)">
      {ACETIL_COA_LIPO}
      <text x="0" y="78" fill="#0f172a" font-size="12" font-weight="800" font-family="'Inter', sans-serif">Acetil-CoA (matriz)</text>
      <text x="0" y="94" fill="#92400e" font-size="9.5" font-weight="700" font-family="'Inter', sans-serif">No cruza la MMI</text>
    </g>
    <g id="m_oxalacetato_matriz" data-arrastrable="1" transform="translate(650, 73)">
      <g stroke="#0f172a" stroke-width="2.2" fill="none" stroke-linecap="round">
        <line x1="0" y1="0" x2="22" y2="0"/>
        <line x1="42" y1="0" x2="62" y2="0"/>
      </g>
      <text x="-2" y="4" fill="#dc2626" font-size="10.5" font-weight="900" font-family="'Inter', sans-serif" text-anchor="end">⁻OOC</text>
      <text x="32" y="4" fill="#0f172a" font-size="10.5" font-weight="900" font-family="'Inter', sans-serif" text-anchor="middle">C(=O)</text>
      <text x="52" y="4" fill="#0f172a" font-size="10.5" font-weight="900" font-family="'Inter', sans-serif">CH₂</text>
      <text x="82" y="4" fill="#dc2626" font-size="10.5" font-weight="900" font-family="'Inter', sans-serif">COO⁻</text>
      <text x="0" y="42" fill="#0f172a" font-size="12" font-weight="800" font-family="'Inter', sans-serif">Oxalacetato (matriz)</text>
      <text x="0" y="58" fill="#92400e" font-size="9.5" font-weight="700" font-family="'Inter', sans-serif">Intermediario del ciclo de Krebs</text>
    </g>

    <!-- Condensación matricial antes de que el citrato cruce la MMI -->
    <path d="M 285 112 Q 340 135 373 157" fill="none" stroke="#ea580c" stroke-width="2.2" marker-end="url(#arrowFlow)"/>
    <path d="M 700 140 Q 560 130 402 157" fill="none" stroke="#ea580c" stroke-width="2.2" marker-end="url(#arrowFlow)"/>
    <g id="rx_citrato_sintasa" data-arrastrable="1" transform="translate(385, 155)">
      <line x1="0" y1="0" x2="0" y2="40" stroke="#ea580c" stroke-width="2.6" marker-end="url(#arrowFlow)"/>
      <text x="18" y="10" fill="#0f172a" font-size="11.5" font-weight="800" font-family="'Inter', sans-serif">Citrato sintasa</text>
      <text x="18" y="24" fill="#64748b" font-size="9.5" font-family="'JetBrains Mono', monospace">EC 2.3.3.1 • + H₂O</text>
      <text x="18" y="38" fill="#7c3aed" font-size="9.5" font-weight="800" font-family="'Inter', sans-serif">Libera CoA-SH</text>
    </g>
    """)

    # Citrato formado en la matriz a partir de acetil-CoA + oxalacetato.
    partes.append(crear_metabolito(
        x=x_metab, y=210,
        id_tag="m_citrato_matriz",
        nombre="Citrato (Matriz Mitocondrial)",
        carbonos="6 Carbonos (Tricarboxilato)",
        detalle="Formado por citrato sintasa; forma de exportar acetilos",
        svg_estructura=CITRATO
    ))

    # Transportador SLC25A1 incrustado en la MMI (y=322)
    partes.append(f"""
    <!-- Línea hacia el transportador -->
    <line x1="{x_eje}" y1="282" x2="{x_eje}" y2="310" stroke="#ea580c" stroke-width="2.6" marker-end="url(#arrowFlow)"/>

    <!-- Transportador SLC25A1 -->
    <g id="carrier_citrato" data-arrastrable="1" transform="translate({x_eje}, 322)">
      <rect x="-70" y="-13" width="140" height="26" rx="6" fill="#fef3c7" stroke="#b45309" stroke-width="2"/>
      <text x="0" y="5" fill="#78350f" font-size="11.5" font-weight="900" font-family="'JetBrains Mono', monospace" text-anchor="middle">SLC25A1 (Carrier)</text>
      <text x="78" y="4" fill="#0284c7" font-size="9.5" font-weight="800" font-family="'Inter', sans-serif">Antiporte Citrato / Malato</text>
    </g>

    <!-- Línea saliente hacia el citosol -->
    <line x1="{x_eje}" y1="335" x2="{x_eje}" y2="360" stroke="#ea580c" stroke-width="2.6" marker-end="url(#arrowFlow)"/>
    """)

    # 2. Citrato en el Citosol (y=410)
    partes.append(crear_metabolito(
        x=x_metab, y=410,
        id_tag="m_citrato_citosol",
        nombre="Citrato (Citosol)",
        carbonos="6 Carbonos (Sustrato Citosólico)",
        detalle="Exportado desde la mitocondria para alimentar la síntesis",
        svg_estructura=CITRATO
    ))

    # =========================================================================
    # FASE 2: CLIVAJE Y ACTIVACIÓN (ATP CITRATO LIASA Y ACC)
    # =========================================================================
    # Reacción 1: ATP Citrato Liasa
    partes.append(crear_reaccion(
        x=x_eje, y=505,
        id_tag="rx_citrato_liasa",
        enzima="ATP Citrato Liasa (ACLY)",
        ec="EC 2.3.3.8 • Citrato + CoA + ATP",
        regulacion="Libera Oxalacetato (➔ NADPH por Enzima Málica)",
        entra_energia="- 1 ATP + CoA-SH",
        sale_energia="+ Oxalacetato + ADP + Pi",
        es_ganancia=False,
        altura=60
    ))

    # 3. Acetil-CoA Citosólico (y=610), generado por ACLY y no transportado
    partes.append(crear_metabolito(
        x=x_metab, y=610,
        id_tag="m_acetil_coa_cit",
        nombre="Acetil-CoA (Citosol)",
        carbonos="2 Carbonos (Unidad de Cebado)",
        detalle="Unidad carbonada fundamental para la cadena",
        svg_estructura=ACETIL_COA_LIPO
    ))

    # Reacción 2: Acetil-CoA Carboxilasa (ACC) [PASO COMPROMETIDO / MARCAPASOS]
    partes.append(crear_reaccion(
        x=x_eje, y=710,
        id_tag="rx_acc_carboxilasa",
        enzima="Acetil-CoA Carboxilasa (ACC)",
        ec="EC 6.4.1.2 • Marcapasos alostérico",
        regulacion="⊕ Activada por Citrato • ⊣ Glucagón / AMPK",
        entra_energia="- 1 ATP + HCO₃⁻",
        sale_energia="+ ADP + Pi",
        es_ganancia=False,
        altura=60
    ))

    # 4. Malonil-CoA (y=815)
    partes.append(crear_metabolito(
        x=x_metab, y=815,
        id_tag="m_malonil_coa",
        nombre="Malonil-CoA",
        carbonos="3 Carbonos (Unidad de Elongación)",
        detalle="Aporta unidades de 2C con descarboxilación impulsora",
        svg_estructura=MALONIL_COA
    ))

    # Señal reguladora cruzada de Malonil-CoA hacia Beta-Oxidación
    partes.append(f"""
    <!-- Conexión inhibitoria hacia CPT-I (curva amplia a la izquierda del texto) -->
    <path d="M 180 845 C 18 845, 18 670, 60 645" fill="none" stroke="#dc2626" stroke-width="2" stroke-dasharray="6 4" marker-end="url(#arrowRed)"/>
    <g transform="translate(68, 725)">
      <text x="0" y="0" fill="#dc2626" font-size="10" font-weight="900" font-family="'Inter', sans-serif">
        ⛔ Señal Cruzada:
      </text>
      <text x="0" y="14" fill="#b91c1c" font-size="9" font-weight="800" font-family="'Inter', sans-serif">
        Inhibe CPT-I en β-Oxidación
      </text>
    </g>
    """)

    # =========================================================================
    # FASE 3: EL COMPLEJO ÁCIDO GRASO SINTASA (FASN) • CICLO DE 4 PASOS
    # =========================================================================
    # Transición de carga al complejo FASN (y=895 a 930)
    partes.append(f"""
    <line x1="{x_eje}" y1="895" x2="{x_eje}" y2="930" stroke="#ea580c" stroke-width="2.6" marker-end="url(#arrowFlow)"/>
    
    <!-- Rótulo de cebado en la FASN -->
    <g transform="translate({x_eje + 20}, 913)">
      <text x="0" y="0" fill="#0f766e" font-size="12" font-weight="900" font-family="'Inter', sans-serif">Cebado de FASN (MAT):</text>
      <text x="0" y="14" fill="#64748b" font-size="10" font-family="'JetBrains Mono', monospace">Acetil-CoA (en KS) + Malonil-CoA (en ACP)</text>
    </g>
    """)

    # 5. Acetoacetil-ACP (Paso 1: Condensación por KS) (y=955)
    partes.append(crear_metabolito(
        x=x_metab, y=955,
        id_tag="m_acetoacetil_acp",
        nombre="Acetoacetil-ACP",
        carbonos="4 Carbonos (Condensación KS)",
        detalle="Unión de acilo + malonilo con liberación de CO₂",
        svg_estructura=ACETOACETIL_ACP
    ))

    # Reacción 3: 1ª Reducción - β-Cetoacil-ACP Reductasa (KR)
    partes.append(crear_reaccion(
        x=x_eje, y=1055,
        id_tag="rx_paso1_kr",
        enzima="1. β-Cetoacil-ACP Reductasa (KR)",
        ec="Dominio KR de FASN",
        regulacion="Reduce carbonilo β a alcohol D-β",
        entra_energia="- 1 NADPH + H⁺",
        sale_energia="+ NADP⁺",
        es_nadph=True,
        altura=60
    ))

    # 6. D-β-Hidroxiacil-ACP (y=1160)
    partes.append(crear_metabolito(
        x=x_metab, y=1160,
        id_tag="m_hidroxiacil_acp",
        nombre="D-β-Hidroxiacil-ACP",
        carbonos="4 Carbonos (Alcohol Secundario D)",
        detalle="Isómero D obligatorio característico de la síntesis",
        svg_estructura=D_BETA_HIDROXIACIL_ACP
    ))

    # Reacción 4: Deshidratación - β-Hidroxiacil-ACP Deshidratasa (DH)
    partes.append(crear_reaccion(
        x=x_eje, y=1260,
        id_tag="rx_paso2_dh",
        enzima="2. β-Hidroxiacil-ACP Deshidratasa (DH)",
        ec="Dominio DH de FASN",
        regulacion="Introduce doble enlace trans-Δ²",
        salida_agua=True,
        altura=60
    ))

    # 7. trans-Δ²-Enoil-ACP (y=1365)
    partes.append(crear_metabolito(
        x=x_metab, y=1365,
        id_tag="m_trans_enoil_acp",
        nombre="trans-Δ²-Enoil-ACP",
        carbonos="4 Carbonos (Alqueno conjugado trans)",
        detalle="Intermedio insaturado trans previo a la saturación",
        svg_estructura=TRANS_DELTA2_ENOIL_ACP
    ))

    # Reacción 5: 2ª Reducción - Enoil-ACP Reductasa (ER)
    partes.append(crear_reaccion(
        x=x_eje, y=1465,
        id_tag="rx_paso3_er",
        enzima="3. Enoil-ACP Reductasa (ER)",
        ec="Dominio ER de FASN",
        regulacion="Saturación completa del enlace a simple",
        entra_energia="- 1 NADPH + H⁺",
        sale_energia="+ NADP⁺",
        es_nadph=True,
        altura=60
    ))

    # 8. Butiril-ACP (y=1570)
    partes.append(crear_metabolito(
        x=x_metab, y=1570,
        id_tag="m_butiril_acp",
        nombre="Butiril-ACP (Ciclo 1)",
        carbonos="4 Carbonos (Acilo saturado elongado)",
        detalle="Se transfiere a KS para recibir otro Malonil-ACP",
        svg_estructura=BUTIRIL_ACP
    ))

    # Bucle de Elongación de la FASN (7 vueltas completas)
    partes.append(f"""
    <!-- Bucle de Reingreso y Elongación FASN (fill='none' estricto) -->
    <path d="M 60 1605 C -5 1605, -5 970, 230 970" fill="none" stroke="#0d9488" stroke-width="2.6" stroke-dasharray="8 6" marker-end="url(#arrowFlow)"/>
    
    <!-- Texto sobre el bucle FASN -->
    <g transform="translate(45, 1290)">
      <text x="0" y="0" fill="#0f766e" font-size="11.5" font-weight="900" font-family="'Inter', sans-serif" text-anchor="middle" transform="rotate(-90 0 0)">
        Elongación FASN: 7 Ciclos Completos (+2C por ciclo con Malonil-ACP)
      </text>
    </g>
    """)

    # =========================================================================
    # FASE 4: TERMINACIÓN POR TIOESTERASA (TE) Y PRODUCTO FINAL
    # =========================================================================
    # Reacción 6: Tioesterasa (TE)
    partes.append(crear_reaccion(
        x=x_eje, y=1675,
        id_tag="rx_tioesterasa",
        enzima="4. Tioesterasa (TE / Palmitoil Proteína Tioesterasa)",
        ec="Dominio TE de FASN • Clivaje esterolítico",
        regulacion="Específica para cadenas C16: libera Palmitato",
        entrada_agua=True,
        altura=60
    ))

    # 9. Producto Final: Palmitato Libre (y=1780)
    partes.append(crear_metabolito(
        x=x_metab, y=1780,
        id_tag="m_palmitato_prod",
        nombre="Palmitato (Ácido Palmítico)",
        carbonos="16 Carbonos (Ácido Graso Libre Saturado)",
        detalle="Producto neto liberado por la Ácido Graso Sintasa",
        svg_estructura=PALMITATO_LIBRE
    ))

    # Conexión elegante hacia la Gota Lipídica / Esterificación en TAGs
    partes.append(f"""
    <!-- Flecha hacia la Gota Lipídica que apunta limpiamente al texto sin cruzarlo -->
    <path d="M {x_eje} 1855 Q {x_eje} 1945 605 1945" fill="none" stroke="#ea580c" stroke-width="2.6" stroke-dasharray="6 4" marker-end="url(#arrowFlow)"/>
    <g transform="translate(615, 1940)">
      <text x="0" y="0" fill="#d97706" font-size="12" font-weight="900" font-family="'Inter', sans-serif">
        ➔ Incorporación a Triacilgliceroles (TAGs)
      </text>
      <text x="0" y="16" fill="#92400e" font-size="10" font-weight="700" font-family="'Inter', sans-serif">
        Acil-CoA Sintetasa + Glicerol-3-Fosfato (RE)
      </text>
    </g>
    """)

    # El oxalacetato liberado por ACLY vuelve a la matriz en forma de malato.
    # Se muestran las dos salidas posibles: lanzadera directa o vía de enzima málica.
    partes.append("""
    <g id="retorno_oxalacetato">
      <text x="45" y="2140" fill="#78350f" font-size="15" font-weight="900" font-family="'Inter', sans-serif">
        RETORNO DEL OXALACETATO CITOSÓLICO A LA MATRIZ
      </text>
      <text x="45" y="2160" fill="#64748b" font-size="10.5" font-weight="700" font-family="'Inter', sans-serif">
        El oxalacetato no atraviesa la MMI: se reduce a malato y desde ahí sigue una de dos rutas.
      </text>

      <!-- Reacción compartida: oxalacetato citosólico a malato -->
      <g transform="translate(85, 2200)">
        <text x="0" y="0" fill="#0f172a" font-size="12" font-weight="800" font-family="'Inter', sans-serif">Oxalacetato (citosol)</text>
        <text x="0" y="18" fill="#64748b" font-size="10" font-family="'JetBrains Mono', monospace">⁻OOC–C(=O)–CH₂–COO⁻</text>
      </g>
      <path d="M 285 2208 L 420 2208" fill="none" stroke="#ea580c" stroke-width="2.4" marker-end="url(#arrowFlow)"/>
      <text x="350" y="2193" fill="#0f172a" font-size="9.5" font-weight="800" font-family="'Inter', sans-serif" text-anchor="middle">MDH citosólica</text>
      <text x="350" y="2230" fill="#059669" font-size="9.5" font-weight="800" font-family="'Inter', sans-serif" text-anchor="middle">NADH + H⁺ → NAD⁺</text>
      <g transform="translate(440, 2200)">
        <text x="0" y="0" fill="#0f172a" font-size="12" font-weight="800" font-family="'Inter', sans-serif">Malato (citosol)</text>
        <text x="0" y="18" fill="#64748b" font-size="10" font-family="'JetBrains Mono', monospace">⁻OOC–CH(OH)–CH₂–COO⁻</text>
      </g>

      <!-- Ruta directa del malato -->
      <text x="85" y="2320" fill="#92400e" font-size="11" font-weight="900" font-family="'Inter', sans-serif">VÍA DIRECTA DEL MALATO</text>
      <g transform="translate(85, 2345)">
        <text x="0" y="0" fill="#0f172a" font-size="11.5" font-weight="800" font-family="'Inter', sans-serif">Malato citosólico</text>
      </g>
      <path d="M 230 2350 L 730 2350" fill="none" stroke="#0284c7" stroke-width="2.3" marker-end="url(#arrowBlue)"/>
      <text x="480" y="2337" fill="#0284c7" font-size="9.5" font-weight="800" font-family="'Inter', sans-serif" text-anchor="middle">SLC25A1 (antiporte citrato/malato) / transportador de dicarboxilatos</text>
      <text x="480" y="2370" fill="#64748b" font-size="9.5" font-weight="700" font-family="'Inter', sans-serif" text-anchor="middle">MDH mitocondrial: malato → oxalacetato</text>
      <text x="755" y="2350" fill="#0f172a" font-size="11.5" font-weight="800" font-family="'Inter', sans-serif">Oxalacetato (matriz)</text>

      <!-- Ruta de enzima málica, productora de NADPH -->
      <text x="85" y="2430" fill="#92400e" font-size="11" font-weight="900" font-family="'Inter', sans-serif">VÍA DE LA ENZIMA MÁLICA (GENERA NADPH)</text>
      <g transform="translate(85, 2460)">
        <text x="0" y="0" fill="#0f172a" font-size="11.5" font-weight="800" font-family="'Inter', sans-serif">Malato citosólico</text>
      </g>
      <path d="M 230 2465 L 430 2465" fill="none" stroke="#0d9488" stroke-width="2.3" marker-end="url(#arrowTeal)"/>
      <text x="330" y="2452" fill="#0f766e" font-size="9.5" font-weight="800" font-family="'Inter', sans-serif" text-anchor="middle">Enzima málica (ME1)</text>
      <text x="330" y="2485" fill="#059669" font-size="9.5" font-weight="800" font-family="'Inter', sans-serif" text-anchor="middle">NADP⁺ → NADPH + CO₂</text>
      <g transform="translate(450, 2460)">
        <text x="0" y="0" fill="#0f172a" font-size="11.5" font-weight="800" font-family="'Inter', sans-serif">Piruvato</text>
      </g>
      <path d="M 525 2465 L 735 2465" fill="none" stroke="#ea580c" stroke-width="2.3" marker-end="url(#arrowFlow)"/>
      <text x="630" y="2452" fill="#0f172a" font-size="9.5" font-weight="800" font-family="'Inter', sans-serif" text-anchor="middle">MPC → piruvato carboxilasa</text>
      <text x="630" y="2485" fill="#dc2626" font-size="9.5" font-weight="800" font-family="'Inter', sans-serif" text-anchor="middle">Entra a matriz • consume ATP + HCO₃⁻</text>
      <text x="755" y="2465" fill="#0f172a" font-size="11.5" font-weight="800" font-family="'Inter', sans-serif">Oxalacetato (matriz)</text>
    </g>
    """)

    return "\n".join(partes)

def main():
    contenido_svg = "\n".join(line.rstrip() for line in generar_svg_completo().splitlines())
    directorio = Path(__file__).resolve().parent

    # 1. Guardar SVG
    ruta_svg = directorio / "Lipogenesis.svg"
    svg_final = f'<svg width="1000" height="2650" viewBox="0 0 1000 2650" xmlns="http://www.w3.org/2000/svg">\n<defs>\n{DEFS_FLECHAS_SVG}\n{DEFS_ENTORNO_LIPOGENESIS}\n</defs>\n{contenido_svg}\n</svg>'
    svg_final = "\n".join(line.rstrip() for line in svg_final.splitlines()) + "\n"
    with open(ruta_svg, "w", encoding="utf-8") as f:
        f.write(svg_final)
    print(f"SVG generado en {ruta_svg}")

    # 2. Guardar HTML interactivo
    ruta_html = directorio / "Lipogenesis.html"
    html_final = CABECERA_HTML + contenido_svg + PIE_HTML
    html_final = "\n".join(line.rstrip() for line in html_final.splitlines()) + "\n"
    with open(ruta_html, "w", encoding="utf-8") as f:
        f.write(html_final)
    print(f"HTML generado en {ruta_html}")

if __name__ == "__main__":
    main()
