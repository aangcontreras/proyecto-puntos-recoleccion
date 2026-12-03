# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "marimo",
#     "polars>=1.0",
#     "osmnx>=2.0",
#     "geopandas>=1.0",
#     "networkx>=3.2",
#     "scipy",
#     "numpy",
#     "plotly>=5.24",
#     "charset-normalizer",
# ]
# ///

import marimo

__generated_with = "0.26.0"
app = marimo.App(
    width="medium",
    layout_file="layouts/puntos_recoleccion_seul_xalapa_completo.slides.json",
    css_file="estilo_claro.css",
    html_head_file="teclado.html",
)


@app.cell(hide_code=True)
def _():
    import datetime as dt
    import io
    from pathlib import Path

    import marimo as mo
    import networkx as nx
    import numpy as np
    import plotly.graph_objects as go
    import polars as pl
    from plotly.colors import qualitative
    from scipy.spatial import cKDTree

    return (
        Path,
        cKDTree,
        dt,
        go,
        io,
        mo,
        np,
        nx,
        pl,
        qualitative,
    )


@app.cell(hide_code=True)
def _(FUENTES, KR, MX, compacto, enlace):
    compacto(
        f"""
        # Recolección de residuos domiciliarios modelada con gráficas ponderadas
        ## Estudio comparativo: {KR} Songjeong-dong (Seúl, Corea del Sur) y {MX} Lomas Verdes (Xalapa, México)

        **Pregunta central:** ¿cómo cambia la ruta de recolección cuando se modifica la costumbre de depositar,
        separar y entregar los residuos?

        Cada barrio se modela como una **gráfica ponderada**. Las costumbres de cada lugar determinan qué elementos
        de la gráfica deben visitarse (aristas o vértices) y, con ello, el problema de ruteo que corresponde resolver.

        Es un **análisis exploratorio**: con datos públicos se describe cada red y se **proponen** rutas, que son soluciones
        **empíricas** (obtenidas por cómputo sobre esos datos, sin verificarlas en la calle).

        Método de referencia: {enlace("Vilchez-Torres, Ramos-Castillo y Bobadilla-Asto (LACCEI 2023)", FUENTES["articulo"])}.

        <small>Navegación con las flechas ← →. Los enlaces abren la fuente en una pestaña nueva.</small>
        """,
        1.0,
    )


@app.cell(hide_code=True)
def _(FUENTES, VKR, enlace, enunciado, imagen, mo):
    mo.vstack(
        [
            mo.md("## Contexto cultural: los residuos en Corea del Sur"),
            enunciado("sencillo", f"""
                * {VKR} **Separación en casa.** Hay áreas designadas con contenedores para latas, botellas, plástico, y papel o cartón;
                  en muchos lugares se separan más categorías.
                * {VKR} **Días y horas fijos,** avisados por el gobierno local. En la calle casi no hay basureros.
                * {VKR} **Bolsas oficiales por zona,** con nombre y color propios: una para basura general y otra para restos de comida.
                * {VKR} **Se paga por volumen** lo que no es reciclable; recoger lo reciclable es gratuito y mezclar se sanciona.
                * {VKR} **Disciplina ciudadana.** La autora atribuye el éxito al trabajo conjunto y al respeto de las normas.

                Fuente: {enlace("Paola Corpus, reportera honoraria mexicana de Korea.net (2021)", FUENTES["korea_net"])}. Es un testimonio
                sobre Corea en general; las fotos no son de Songjeong-dong.
                """, 0.9),
            mo.hstack(
                [
                    imagen("corea_contenedores_busan.jpg", "Contenedores en la playa Haeundae, Busan. Foto: Wikimedia Commons, vía Korea.net",
                           "Contenedores separados para botellas, plástico, latas y papel en Busan"),
                    imagen("corea_bolsas_seongbuk.jpg", "Bolsas oficiales de Seongbuk-gu, Seúl. Foto: Paola Corpus, Korea.net",
                           "Bolsa blanca de basura general y bolsa verde de restos de comida"),
                    imagen("corea_portada_articulo.jpg", "Imagen del artículo. Korea.net",
                           "Portada del artículo Conociendo el exitoso sistema de reciclaje en Corea del Sur"),
                ],
                justify="center", gap=1, align="start",
            ),
        ],
        gap=0.3,
    )
    return


@app.cell(hide_code=True)
def _(FUENTES, KR, MX, enlace, enunciado, mo):
    mo.vstack(
        [
            mo.md("## Contexto cultural: diferencias que importan al modelo"),
            enunciado("sencillo", f"""
                | | {KR} Corea del Sur ({enlace("Corpus, 2021", FUENTES["korea_net"])}) | {MX} Lomas Verdes, México | En la gráfica |
                |---|---|---|---|
                | **Qué se separa** | Al menos 4 categorías de reciclables, más basura general y restos de comida | Se considera una sola bolsa mezclada (supuesto del estudio) | Número de recorridos |
                | **Dónde se entrega** | Áreas designadas fuera de departamentos, escuelas y oficinas | Frente al domicilio ({enlace("Ayuntamiento", FUENTES["xalapa_ayto"])}) | Vértices o aristas con demanda |
                | **Cuándo** | Días y horas que fija el gobierno local | Al paso del camión, con campana ({enlace("campaña municipal", FUENTES["xalapa_campana"])}) | Momento en que se puede recorrer |
                | **Bolsas y pago** | Bolsas oficiales por zona; se paga por volumen no reciclable | El artículo no lo trata | No se modela |
                """, 0.88),
            enunciado("observacion", f"""
                {MX} **Una mirada mexicana.** La autora cuenta que «no vivía con la cultura del reciclaje»: durante la primera semana pidió
                ayuda para separar, y después no tuvo problema. También señala que las bolsas de tela, comunes en Corea, se ven cada vez más en
                México por las nuevas regulaciones.
                """, 0.85),
        ],
        gap=0.5,
    )
    return


@app.cell(hide_code=True)
def _(FUENTES, KR, MX, compacto, enlace):
    compacto(
        f"""
        ## Sistemas de recolección en cada barrio

        | | {KR} **Songjeong-dong (Seúl)** | {MX} **Lomas Verdes (Xalapa)** |
        |---|---|---|
        | Residuos generales | Puerta a puerta: bolsa de pago frente al domicilio, en días y horarios fijos ({enlace("reglas oficiales", FUENTES["reglas_localdata"])}) | Puerta a puerta: el camión recorre la calle y los habitantes entregan la bolsa al escuchar la campana ({enlace("Ayuntamiento", FUENTES["xalapa_ayto"])}, {enlace("campaña municipal", FUENTES["xalapa_campana"])}) |
        | Puntos fijos | Solo para reciclables: estaciones oficiales, jueves y domingo de 19:00 a 21:00 h ({enlace("data.go.kr", FUENTES["estaciones"])}) | No existen |
        | **Propuesta 1** | Seguir puerta a puerta, con otra ruta | Seguir puerta a puerta, con otra ruta |
        | **Propuesta 2** | Entrega de residuos generales en puntos fijos (esquinas) | Entrega de residuos generales en puntos fijos (esquinas) |
        | Datos de ubicación | Oficiales y georreferenciados | No publicados |

        Ambos barrios recogen los residuos generales **puerta a puerta**; por eso las dos propuestas se evalúan
        en los dos, con el mismo criterio. La diferencia relevante para el modelo es la **forma de la red vial**.
        """
    )


@app.cell(hide_code=True)
def _(Path, mo):
    import base64

    # ------------------------------------------------------------------ configuración
    try:
        CARPETA = Path(mo.notebook_dir())
    except Exception:
        CARPETA = Path.cwd()
    ARCHIVO_ESTACIONES = CARPETA / "datos" / "seongdong_estaciones_reciclaje.csv"  # generado con preparar_estaciones.py
    ARCHIVO_REGLAS = CARPETA / "datos" / "seongdong_reglas_basura.csv"  # opcional; mismo script
    DIR_INEGI = CARPETA / "datos" / "inegi"  # AGEB y manzanas de Lomas Verdes (contorno y población)
    DONG_SEUL = "송정동"
    MARGEN_M = 120  # solo para la ventana de respaldo: margen alrededor de la estación más alejada

    CASOS = {
        "seul": dict(
            nombre="송정동 (Songjeong-dong), Seongdong-gu, Seúl, Corea del Sur",
            corto="Songjeong-dong (Seúl)",
            consultas_limite=[
                "송정동, 성동구, 서울특별시, 대한민국",
                "Songjeong-dong, Seongdong-gu, Seoul, South Korea",
            ],
            sistema="oficial",
        ),
        "xalapa": dict(
            nombre="Lomas Verdes, Xalapa, Veracruz, México",
            corto="Lomas Verdes (Xalapa)",
            sistema="esquina",
        ),
    }
    # Avenidas que rodean Lomas Verdes: no se les asigna demanda (sus frentes se atribuyen a los tramos interiores)
    AVENIDAS_BORDE = ("Avenida Arco Sur", "Avenida Yanga")
    # Servidor de Overpass (None = el predeterminado de osmnx). Alternativa si va lento:
    # "https://overpass.kumi.systems/api"
    OVERPASS_URL = None

    # Población del censo 2020 en ambos países (vía citypopulation.de): KOSTAT para los dongs, INEGI para Lomas Verdes
    POBLACION_LOMAS_VERDES_2020 = 6502
    POBLACION_DONGS_2020 = {
        "응봉동": 14949, "금호1가동": 15058, "금호2-3가동": 22458, "금호4가동": 14190, "행당제1동": 13782,
        "행당제2동": 23064, "마장동": 22666, "옥수동": 25373, "사근동": 15030, "성수1가제1동": 16186,
        "성수1가제2동": 13564, "성수2가제1동": 16727, "성수2가제3동": 11235, "송정동": 11009,
        "왕십리제2동": 16744, "왕십리도선동": 26884, "용답동": 12999,
    }
    TAGS_RESIDUOS = {"amenity": ["recycling", "waste_disposal", "waste_basket", "waste_transfer_station"]}

    # Enlaces a cada fuente (se abren en una pestaña nueva)
    FUENTES = {
        "korea_net": "https://spanish.korea.net/NewsFocus/HonoraryReporters/view?articleId=202110",
        "twemoji": "https://github.com/jdecked/twemoji",
        "harju": "https://users.utu.fi/harju/graphtheory/graphtheory.pdf",
        "distancia_100": "https://www.miteco.gob.es/eu/calidad-y-evaluacion-ambiental/temas/prevencion-y-gestion-residuos/flujos/domesticos/gestion/sistema-recogida/consejos-tecnicos-diseno-servicio-recogida.html",
        "cartero": "https://doi.org/10.1007/BF01580113",
        "dos_opt": "https://doi.org/10.1287/opre.6.6.791",
        "kruskal": "https://doi.org/10.1090/S0002-9939-1956-0078686-7",
        "voraz": "https://doi.org/10.1287/moor.4.3.233",
        "agente": "https://doi.org/10.1137/0206041",
        "articulo": "https://dx.doi.org/10.18687/LACCEI2023.1.1.925",
        "estaciones": "https://www.data.go.kr/data/15089646/fileData.do",
        "estaciones_sd": "https://www.sd.go.kr/main/contents.do?key=4361",
        "reglas_localdata": "https://file.localdata.go.kr/file/household_waste_info/info",
        "reglas_datagokr": "https://www.data.go.kr/en/data/15025450/standard.do",
        "pob_seongdong": "https://www.citypopulation.de/en/southkorea/seoul/admin/11040__seongdong_gu",
        "pob_lomas": "https://citypopulation.de/en/mexico/veracruz/xalapa/300870087__lomas_verdes",
        "inegi_iter": "https://www.inegi.org.mx/app/scitel/default?ev=9",
        "inegi_manzana": "https://www.inegi.org.mx/app/scitel/Default?ev=10",
        "inegi_mg": "https://www.inegi.org.mx/temas/mg/default.html#Descargas",
        "inegi_ws": "https://www.inegi.org.mx/servicios/catalogounico.html",  # documentación del servicio web
        "inegi_ageb": "https://gaia.inegi.org.mx/wscatgeo/v2/geo/agebu/30/087/0087",  # consultas hechas (JSON)
        "inegi_mza": "https://gaia.inegi.org.mx/wscatgeo/v2/geo/mza/30/087/0087",
        "flor": "https://doi.org/10.4153/CJM-1965-045-4",
        "galil": "https://doi.org/10.1145/6462.6502",
        "nx_flor": "https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.matching.max_weight_matching.html",
        "xalapa_ayto": "https://elcongresista.mx/politica/veracruz/ayuntamiento-de-xalapa-intensifica-jornadas-de-limpieza-urbana",
        "xalapa_campana": "https://oem.com.mx/diariodexalapa/local/iniciara-programa-de-manejo-de-residuos-15523807",
        "osm": "https://www.openstreetmap.org/copyright",
        "osm_elementos": "https://wiki.openstreetmap.org/wiki/Elements",
        "osmnx": "https://osmnx.readthedocs.io/en/stable/user-reference.html",
        "carto": "https://carto.com/attributions",
        "cp_respaldo": "https://postalcodes.info/postal-codes/mexico/veracruz-de-ignacio-de-la-llave/xalapa/las-fuentes",
    }

    def compacto(texto, escala=0.86):
        """Texto en markdown con tipografía reducida, para que la diapositiva no se desborde."""
        return mo.Html(f'<div style="font-size:{escala}em; line-height:1.35">{mo.md(texto).text}</div>')

    # Banderas (imágenes definidas en estilo.css: los emojis de banderas no se ven en Windows)
    KR = '<span class="bandera kr" role="img" aria-label="Corea del Sur"></span>'
    MX = '<span class="bandera mx" role="img" aria-label="México"></span>'
    VKR = KR.replace("bandera", "vineta bandera", 1)  # como viñeta de lista
    VMX = MX.replace("bandera", "vineta bandera", 1)

    def imagen(archivo, pie, alt, alto=230):
        """Imagen de la carpeta imagenes/ con pie de foto."""
        datos = base64.b64encode((CARPETA / "imagenes" / archivo).read_bytes()).decode()
        return mo.Html(f'<figure class="foto"><img src="data:image/jpeg;base64,{datos}" alt="{alt}" style="--alto:{alto}px">'
                       f'<figcaption>{pie}</figcaption></figure>')

    def enunciado(clase, texto, escala=0.9):
        """Recuadro para definiciones, teoremas, etc. (estilos en estilo.css).
        clase: "definicion", "teorema", "observacion", "demostracion" o "sencillo"; escala 1 = texto normal de diapositiva."""
        return mo.Html(f'<div class="enunciado {clase}" style="--escala:{escala}">{mo.md(texto).text}</div>')

    def enlace(texto, url):
        return f'<a href="{url}" target="_blank" rel="noopener noreferrer">{texto}</a>'

    return (
        ARCHIVO_ESTACIONES,
        ARCHIVO_REGLAS,
        CARPETA,
        CASOS,
        AVENIDAS_BORDE,
        DIR_INEGI,
        DONG_SEUL,
        FUENTES,
        KR,
        MARGEN_M,
        MX,
        OVERPASS_URL,
        POBLACION_DONGS_2020,
        POBLACION_LOMAS_VERDES_2020,
        TAGS_RESIDUOS,
        VKR,
        VMX,
        compacto,
        enlace,
        enunciado,
        imagen,
    )


@app.cell(hide_code=True)
def _(ARCHIVO_ESTACIONES, DONG_SEUL, MARGEN_M, io, mo, np, pl):
    mo.stop(
        not ARCHIVO_ESTACIONES.exists(),
        mo.md(f"Falta `{ARCHIVO_ESTACIONES}`. Genéralo con `python preparar_estaciones.py ARCHIVO_ORIGINAL.csv`."),
    )

    def leer_csv_utf8(ruta):
        # El archivo está en UTF-8 con BOM (para Excel); se quita el BOM al decodificar y Polars recibe UTF-8 limpio.
        texto = ruta.read_bytes().decode("utf-8-sig")
        return pl.read_csv(io.BytesIO(texto.encode("utf-8")), schema_overrides={"telefono": pl.Utf8})

    ESTACIONES_TODAS = leer_csv_utf8(ARCHIVO_ESTACIONES)
    ESTACIONES = ESTACIONES_TODAS.filter(pl.col("dong_ko") == DONG_SEUL)

    def _haversine_m(lat1, lon1, lat2, lon2):
        p1, p2 = np.radians(lat1), np.radians(lat2)
        dp, dl = p2 - p1, np.radians(lon2 - lon1)
        a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
        return 2 * 6371000 * np.arcsin(np.sqrt(a))

    _lat, _lon = ESTACIONES["lat"].to_numpy(), ESTACIONES["lon"].to_numpy()
    CENTRO_SEUL = (float(_lat.mean()), float(_lon.mean()))
    # Ventana de respaldo (si OSM no tiene el límite del dong): círculo que contiene todas las estaciones + margen.
    RADIO_RESPALDO_M = int(np.ceil((_haversine_m(CENTRO_SEUL[0], CENTRO_SEUL[1], _lat, _lon).max() + MARGEN_M) / 50) * 50)
    return (
        CENTRO_SEUL,
        ESTACIONES,
        ESTACIONES_TODAS,
        RADIO_RESPALDO_M,
        leer_csv_utf8,
    )


@app.cell(hide_code=True)
def _(ARCHIVO_REGLAS, DONG_SEUL, leer_csv_utf8, pl):
    # Reglas oficiales de basura doméstica (생활쓰레기배출정보): fila de la zona que incluye al dong elegido
    REGLAS_SEUL = None
    if ARCHIVO_REGLAS.exists():
        _r = leer_csv_utf8(ARCHIVO_REGLAS).filter(
            pl.col("dongs_ko").str.split("+").list.contains(pl.lit(DONG_SEUL))
        )
        if _r.height:
            REGLAS_SEUL = _r.row(0, named=True)
    return (REGLAS_SEUL,)


@app.cell(hide_code=True)
def _(
    DONG_SEUL,
    ESTACIONES_TODAS,
    FUENTES,
    POBLACION_DONGS_2020,
    POBLACION_LOMAS_VERDES_2020,
    compacto,
    enlace,
    mo,
    pl,
):
    _est = ESTACIONES_TODAS.group_by("dong_ko", "dong").agg(
        pl.len().alias("estaciones"),
        (pl.col("estado") == "en operación").sum().alias("activas"),
    )
    _pob = pl.DataFrame({"dong_ko": list(POBLACION_DONGS_2020), "poblacion_2020": list(POBLACION_DONGS_2020.values())})
    _tabla = (
        _est.join(_pob, on="dong_ko", how="left")
        .with_columns((pl.col("poblacion_2020") - POBLACION_LOMAS_VERDES_2020).alias("diferencia_con_Lomas_Verdes"))
        .sort(pl.col("diferencia_con_Lomas_Verdes").abs())
        .select("dong", "poblacion_2020", "diferencia_con_Lomas_Verdes", "estaciones", "activas")
    )
    _e = _est.filter(pl.col("dong_ko") == DONG_SEUL).join(_pob, on="dong_ko").row(0, named=True)
    mo.vstack(
        [
            compacto(
                f"""
                ## Criterios de selección del distrito y del barrio

                1. **Distrito.** Se buscaron en data.go.kr conjuntos de datos de Seúl que fueran oficiales, que describieran
                   puntos de entrega de residuos domiciliarios y que incluyeran coordenadas. Seongdong-gu fue el único que cumplió
                   las tres condiciones ({enlace("data.go.kr n.º 15089646", FUENTES["estaciones"])}). La búsqueda no abarcó
                   de forma exhaustiva los 25 distritos.
                2. **Barrio.** Entre los 17 dongs con estaciones se eligió el de población más cercana a la de Lomas Verdes
                   ({POBLACION_LOMAS_VERDES_2020:,} hab.; {enlace("INEGI, ITER 2020", FUENTES["inegi_iter"])}), con datos del
                   mismo año censal ({enlace("censo 2020 de KOSTAT", FUENTES["pob_seongdong"])}). **{_e['dong']}** resulta
                   el más cercano en población y, además, el de mayor número de estaciones ({_e['estaciones']}).
                   Su población es {_e['poblacion_2020'] / POBLACION_LOMAS_VERDES_2020:.1f} veces la de Lomas Verdes.
                """
            ),
            mo.ui.table(_tabla, selection=None, page_size=6),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    forzar_descarga = mo.ui.checkbox(
        label="Volver a descargar de OpenStreetMap al ejecutar (ignora los datos guardados en datos/osm/)"
    )
    return (forzar_descarga,)


@app.cell(hide_code=True)
def _(
    AVENIDAS_BORDE,
    CARPETA,
    CASOS,
    CENTRO_SEUL,
    DIR_INEGI,
    ESTACIONES,
    OVERPASS_URL,
    RADIO_RESPALDO_M,
    TAGS_RESIDUOS,
    dt,
    forzar_descarga,
    mo,
    np,
):
    import json

    import geopandas as gpd
    import osmnx as ox
    import shapely
    from shapely.geometry import LineString as _Linea
    from shapely.geometry import Point as _Point

    ox.settings.use_cache = True
    ox.settings.log_console = True  # muestra cada consulta en la terminal donde se lanzó marimo
    if OVERPASS_URL:
        ox.settings.overpass_url = OVERPASS_URL
    DIR_OSM = CARPETA / "datos" / "osm"

    # ---------------------------------------------------------------- utilidades geométricas
    def _utm(lat, lon):
        return gpd.GeoSeries([_Point(lon, lat)], crs="EPSG:4326").estimate_utm_crs()

    def _a_xy(lat, lon, crs):
        s = gpd.GeoSeries(gpd.points_from_xy(lon, lat), crs="EPSG:4326").to_crs(crs)
        return np.column_stack([s.x, s.y])

    def _anillo(geom):
        return geom.exterior if geom.geom_type == "Polygon" else max(geom.geoms, key=lambda g: g.area).exterior

    def _circulo_ll(centro, radio):
        crs = _utm(*centro)
        c = _a_xy([centro[0]], [centro[1]], crs)[0]
        return gpd.GeoSeries([_Point(*c).buffer(radio, 128)], crs=crs).to_crs("EPSG:4326").iloc[0]

    # ---------------------------------------------------------------- 1. descarga cruda (lat/lon) desde OSM
    def _features(centro, tags, dist):
        try:
            return ox.features_from_point(centro, tags=tags, dist=dist)
        except Exception:  # osmnx lanza un error si no encuentra ningún elemento
            return gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")

    def _descargar(clave, ventana_ll, fuente_ventana, centro, fuente_centro, avisar, margen=150):
        corto = CASOS[clave]["corto"]
        crs = _utm(*centro)
        ventana = gpd.GeoSeries([ventana_ll], crs="EPSG:4326").to_crs(crs).iloc[0]
        cxy = _a_xy([centro[0]], [centro[1]], crs)[0]
        alcance = float(np.max(np.hypot(*(np.asarray(_anillo(ventana).coords) - cxy).T)))
        avisar(f"{corto}: red vial (calles para camión)")
        G = ox.graph_from_point(centro, dist=alcance + margen, network_type="drive", simplify=True)
        avisar(f"{corto}: edificios")
        edif = _features(centro, {"building": True}, alcance + 50)
        if len(edif):
            edif = edif[edif.geom_type.isin(["Polygon", "MultiPolygon"])].reset_index(drop=True)[["geometry"]]
        avisar(f"{corto}: elementos de residuos mapeados")
        res = _features(centro, TAGS_RESIDUOS, alcance + 50)
        if len(res):
            res = res.reset_index(drop=True)
            res = gpd.GeoDataFrame(
                {"amenity": res["amenity"].astype(str).tolist() if "amenity" in res else ["?"] * len(res)},
                geometry=res.geometry.representative_point(), crs="EPSG:4326",
            )
        meta = dict(
            clave=clave, centro=list(centro), fuente_centro=fuente_centro,
            ventana_wkt=shapely.to_wkt(ventana_ll), fuente_ventana=fuente_ventana,
            consulta=dt.datetime.now().strftime("%Y-%m-%d %H:%M"), osmnx=ox.__version__,
            overpass=ox.settings.overpass_url,
        )
        return dict(G=G, edificios=edif, residuos=res, meta=meta)

    # ---------------------------------------------------------------- 2. guardar / cargar (formatos abiertos)
    def _guardar(crudo):
        carpeta = DIR_OSM / crudo["meta"]["clave"]
        carpeta.mkdir(parents=True, exist_ok=True)
        ox.save_graphml(crudo["G"], filepath=carpeta / "red_vial.graphml")
        for nombre in ("edificios", "residuos"):
            ruta = carpeta / f"{nombre}.geojson"
            ruta.unlink(missing_ok=True)
            if len(crudo[nombre]):
                crudo[nombre].to_file(ruta, driver="GeoJSON")
        (carpeta / "meta.json").write_text(json.dumps(crudo["meta"], ensure_ascii=False, indent=2), encoding="utf-8")
        return crudo

    def _cargar(clave):
        carpeta = DIR_OSM / clave
        if not (carpeta / "meta.json").exists() or not (carpeta / "red_vial.graphml").exists():
            return None
        crudo = dict(
            G=ox.load_graphml(carpeta / "red_vial.graphml"),
            meta=json.loads((carpeta / "meta.json").read_text(encoding="utf-8")),
        )
        for nombre in ("edificios", "residuos"):
            ruta = carpeta / f"{nombre}.geojson"
            crudo[nombre] = gpd.read_file(ruta) if ruta.exists() else gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")
        return crudo

    # ---------------------------------------------------------------- datos de INEGI (Lomas Verdes)
    def _inegi(nombre):
        return gpd.read_file(DIR_INEGI / f"lomas_verdes_{nombre}.geojson").set_crs("EPSG:4326", allow_override=True)

    def _sin_camion(d):
        """Andadores y escaleras: tramos por los que no pasa un camión."""
        nombres = d.get("name") if isinstance(d.get("name"), list) else [d.get("name")]
        return all(str(n).startswith("Andador") for n in nombres) or "ladder" in str(d.get("highway"))

    def _tipos(Gu, H):
        """Separa los tramos de H en calles (pasa el camión) y peatonales. Las partes de calle que quedan separadas de la mayor
        se unen a ella con el camino más corto por calles de fuera del área; si no existe, se tratan como peatonales."""
        calles = nx.MultiGraph([(u, v, k, d) for u, v, k, d in Gu.edges(keys=True, data=True) if not _sin_camion(d)])
        tipo = {(u, v, k): "peatonal" if _sin_camion(d) else "calle" for u, v, k, d in H.edges(keys=True, data=True)}
        partes = nx.Graph([(u, v) for (u, v, _), t in tipo.items() if t == "calle"])
        partes = sorted(nx.connected_components(partes), key=len, reverse=True)
        conexion = []
        for parte in partes[1:]:
            dist, caminos = nx.multi_source_dijkstra(calles, partes[0], weight="length")
            destino = min(parte, key=lambda n: dist.get(n, np.inf))
            if destino in dist:
                c = caminos[destino]
                conexion += [(a, b, min(calles[a][b], key=lambda k: calles[a][b][k]["length"])) for a, b in zip(c[:-1], c[1:])]
            else:
                tipo.update({e: "peatonal" for e, t in tipo.items() if t == "calle" and e[0] in parte})
        return tipo, conexion

    def _demanda_manzanas(aristas, ventana, crs, paso=2, alcance=20):
        """Reparte la población de cada manzana entre los tramos que la rodean: se toman puntos del contorno cada `paso`
        metros y cada uno se asigna al tramo más cercano, si está a `alcance` metros o menos."""
        lineas = [_Linea(a["coords"]) for a in aristas]
        sirve = [j for j, (a, g) in enumerate(zip(aristas, lineas))
                 if a["tipo"] != "conexion" and "link" not in a["highway"] and a["name"] not in AVENIDAS_BORDE
                 and g.intersection(ventana).length >= g.length / 2]
        arbol, h, detalle = shapely.STRtree([lineas[j] for j in sirve]), np.zeros(len(aristas)), []
        mz = _inegi("manzanas").to_crs(crs)
        for clave, geom, pob in zip(mz["cvegeo"], mz.geometry, mz["pob_total"]):
            pob = float(pob) if str(pob).isdigit() else 0.0
            if pob == 0:
                continue
            borde = _anillo(geom)
            n = max(int(borde.length // paso), 1)
            pts = [borde.interpolate((q + 0.5) / n, normalized=True) for q in range(n)]
            cerca = arbol.nearest(pts)
            d = np.array([p.distance(lineas[sirve[j]]) for p, j in zip(pts, cerca)])
            ok = d <= max(alcance, d.min())
            np.add.at(h, [sirve[j] for j in cerca[ok]], pob / ok.sum())
            detalle.append(dict(clave=clave, pob=pob, borde=np.asarray(borde.coords), puntos=np.array([[p.x, p.y] for p in pts])[ok],
                                tramo=np.array([sirve[j] for j in cerca[ok]])))
        return h, detalle

    # ---------------------------------------------------------------- 3. procesar: proyectar y recortar a la ventana
    def _dentro(gdf, ventana, crs):
        if len(gdf) == 0:
            return gpd.GeoDataFrame(geometry=[], crs=crs), np.empty((0, 2))
        gdf = gdf.to_crs(crs)
        c = gdf.geometry.centroid
        xy = np.column_stack([c.x, c.y])
        m = shapely.contains_xy(ventana, xy[:, 0], xy[:, 1])
        return gdf[m], xy[m]

    def _procesar(crudo, origen):
        meta = crudo["meta"]
        clave, centro = meta["clave"], tuple(meta["centro"])
        crs = _utm(*centro)
        cxy = _a_xy([centro[0]], [centro[1]], crs)[0]
        ventana = gpd.GeoSeries([shapely.from_wkt(meta["ventana_wkt"])], crs="EPSG:4326").to_crs(crs).iloc[0]

        G = ox.project_graph(crudo["G"], to_crs=crs)
        Gu = ox.convert.to_undirected(G) if hasattr(ox, "convert") else ox.utils_graph.get_undirected(G)
        xy_nodos = {n: np.array([float(d["x"]), float(d["y"])]) for n, d in Gu.nodes(data=True)}
        ids = list(xy_nodos)
        P = np.array([xy_nodos[n] for n in ids])
        ok = shapely.contains_xy(ventana.buffer(25), P[:, 0], P[:, 1])
        H = Gu.subgraph([n for n, k in zip(ids, ok) if k]).copy()
        H.remove_nodes_from([n for n in list(H.nodes) if H.degree(n) == 0])

        tipo, conexion = _tipos(Gu, H)
        tramos = [(u, v, d, tipo[u, v, k]) for u, v, k, d in H.edges(keys=True, data=True)]
        tramos += [(u, v, Gu[u][v][k], "conexion") for u, v, k in conexion]
        aristas = []
        for u, v, d, t in tramos:
            coords = np.asarray(d["geometry"].coords) if "geometry" in d else np.array([xy_nodos[u], xy_nodos[v]])
            nombre = d.get("name", "")
            nombre = nombre[0] if isinstance(nombre, list) else (nombre if isinstance(nombre, str) else "")
            hw = d.get("highway", "")
            hw = hw[0] if isinstance(hw, list) else str(hw)
            aristas.append(dict(u=u, v=v, coords=coords, length=float(d.get("length", 0.0)), name=nombre, highway=hw,
                                tipo=t))
        reparto = []
        if clave == "xalapa":
            _h, reparto = _demanda_manzanas(aristas, ventana, crs)
            for a, h in zip(aristas, _h):
                a["h"] = float(h)

        edif, edif_xy = _dentro(crudo["edificios"], ventana, crs)
        res, res_xy = _dentro(crudo["residuos"], ventana, crs)
        oficiales = None
        if clave == "seul":
            oficiales = dict(xy=_a_xy(ESTACIONES["lat"].to_list(), ESTACIONES["lon"].to_list(), crs),
                             filas=ESTACIONES.to_dicts())
        return dict(
            clave=clave, caso=CASOS[clave], centro=centro, fuente_centro=meta["fuente_centro"], crs=crs, cxy=cxy,
            ventana=ventana, fuente_ventana=meta["fuente_ventana"], area_km2=round(ventana.area / 1e6, 3),
            nodos={n: xy_nodos[n] for n in list(H.nodes) + [x for u, v, _ in conexion for x in (u, v)]}, aristas=aristas,
            edificios=edif, edif_xy=edif_xy, residuos=res, residuos_xy=res_xy, oficiales=oficiales,
            consulta=meta["consulta"], osmnx=meta["osmnx"], origen=origen, reparto=reparto,
            conteos=dict(descargados=len(ids), dentro=int(ok.sum()), vertices=H.number_of_nodes(),
                         **{t: sum(a["tipo"] == t for a in aristas) for t in ("calle", "peatonal", "conexion")}),
        )

    # ---------------------------------------------------------------- 4. flujo: primero disco, si no OSM
    def _ventana_seul(avisar):
        avisar("Seúl: límite administrativo del dong")
        for _q in CASOS["seul"]["consultas_limite"]:
            try:
                g = ox.geocode_to_gdf(_q)
                geom = g.geometry.iloc[0]
                if geom.geom_type in ("Polygon", "MultiPolygon"):
                    c = geom.centroid
                    return (geom, f"límite administrativo de OSM («{_q}»)", (c.y, c.x),
                            "centroide del límite administrativo del dong (OSM)")
            except Exception:
                continue
        return (_circulo_ll(CENTRO_SEUL, RADIO_RESPALDO_M),
                f"círculo de respaldo de {RADIO_RESPALDO_M} m (OSM no devolvió el límite del dong)",
                CENTRO_SEUL, "promedio de las coordenadas oficiales de las estaciones del dong")

    def _obtener(clave, forzar, avisar):
        if not forzar:
            crudo = _cargar(clave)
            if crudo is not None:
                avisar(f"{CASOS[clave]['corto']}: leyendo datos guardados")
                return _procesar(crudo, f"leído de `datos/osm/{clave}/` (consulta original: {crudo['meta']['consulta']})")
        if clave == "seul":
            ventana_ll, fv, centro, fc = _ventana_seul(avisar)
        else:
            ventana_ll = _inegi("ageb").union_all()
            centro, fc = (ventana_ll.centroid.y, ventana_ll.centroid.x), "centroide de la unión de las AGEB (INEGI)"
            fv = "unión de las AGEB de la localidad (INEGI, Marco Geoestadístico)"
        # en Lomas Verdes se descargan también las calles de alrededor: el camión las usa para llegar a todas las partes
        crudo = _guardar(_descargar(clave, ventana_ll, fv, centro, fc, avisar, margen=1000 if clave == "xalapa" else 150))
        return _procesar(crudo, f"descargado de OSM el {crudo['meta']['consulta']} y guardado en `datos/osm/{clave}/`")

    with mo.status.spinner(title="Preparando datos de OpenStreetMap…") as _sp:
        def _avisar(txt):
            _sp.update(title=txt)

        _seul = _obtener("seul", forzar_descarga.value, _avisar)
        _xal = _obtener("xalapa", forzar_descarga.value, _avisar)
        DATOS = {"seul": _seul, "xalapa": _xal}
    return DATOS, gpd


@app.cell(hide_code=True)
def _(cKDTree, np, nx):
    # ------------------------------------------------------------------ grafo ponderado y modelos (numpy / networkx / scipy)
    def es_via_rapida(hw):
        return any(t in str(hw) for t in ("motorway", "trunk"))

    def _simple(G):
        """Gráfica simple para caminos más cortos (se queda el tramo más corto entre dos vértices)."""
        S = nx.Graph()
        S.add_nodes_from(G.nodes(data=True))
        for u, v, a in G.edges(data=True):
            if u != v and (not S.has_edge(u, v) or a["length"] < S[u][v]["length"]):
                S.add_edge(u, v, length=a["length"])
        return S

    def grafo_ponderado(d, poblacion):
        """G = (V, E, w, h): w(e) = longitud del tramo (m); h(e) = habitantes estimados en el tramo. h(e) viene de las manzanas
        si se conocen (a["h"]); si no, la población se reparte de forma uniforme por metro (sin vías rápidas).
        G: por donde caminan los habitantes. Gc: por donde pasa el camión (sin tramos peatonales)."""
        G = nx.MultiGraph()
        for n, p in d["nodos"].items():
            G.add_node(n, x=float(p[0]), y=float(p[1]))
        L = sum(a["length"] for a in d["aristas"] if not es_via_rapida(a["highway"])) or 1.0
        for i, a in enumerate(d["aristas"]):
            dem = a["h"] if "h" in a else 0.0 if es_via_rapida(a["highway"]) else poblacion * a["length"] / L
            G.add_edge(a["u"], a["v"], key=i, length=a["length"], demanda=dem, name=a["name"], highway=a["highway"], tipo=a["tipo"])
        Gc = nx.MultiGraph(G.edge_subgraph([(u, v, k) for u, v, k, a in G.edges(keys=True, data=True) if a["tipo"] != "peatonal"]))
        # vértices donde puede haber un punto: los del área a los que llega el camión
        cand = [n for n in Gc if any(a["tipo"] == "calle" for *_, a in Gc.edges(n, data=True))]
        con_h = [a["length"] for *_, a in G.edges(data=True) if a["demanda"] > 0]
        # a pie no se usa la conexión exterior
        Ga = nx.MultiGraph(G.edge_subgraph([(u, v, k) for u, v, k, a in G.edges(keys=True, data=True) if a["tipo"] != "conexion"]))
        return dict(G=G, S=_simple(Ga), Gc=Gc, Sc=_simple(Gc), cand=cand, poblacion=poblacion, km_con_demanda=sum(con_h) / 1000)

    def estructura(w):
        """Indicadores de forma de la red: explican qué modelo de recolección le conviene."""
        # multigráfica (dos tramos entre los mismos vértices cuentan por separado), sin la conexión exterior
        G = w["G"].edge_subgraph([(u, v, k) for u, v, k, a in w["G"].edges(keys=True, data=True) if a["tipo"] != "conexion"])
        V, E, C = G.number_of_nodes(), G.number_of_edges(), nx.number_connected_components(G)
        g = np.array([k for _, k in G.degree()])
        impares = len(vertices_impares(w))
        return {
            "Vértices |V|": V,
            "Aristas |E|": E,
            "Km de red vial (suma de w)": round(sum(a["length"] for *_, a in G.edges(data=True)) / 1000, 2),
            "Longitud media de tramo (m)": round(float(np.mean([a["length"] for *_, a in G.edges(data=True)])), 0),
            "Grado medio": round(2 * E / V, 2),
            "Callejones sin salida (grado 1)": f"{int((g == 1).sum())} ({100 * (g == 1).mean():.0f} %)",
            "Cruces (grado ≥ 3)": f"{int((g >= 3).sum())} ({100 * (g >= 3).mean():.0f} %)",
            "Aristas de más respecto a un árbol: |E| − |V| + C": E - V + C,
            "Vértices de grado impar (tramos con demanda)": impares,
            "Habitantes por km de tramos con demanda": round(w["poblacion"] / w["km_con_demanda"], 0),
        }

    def agregar_camino(H, w, camino):
        """Añade a H, como tramos repetidos, las aristas del camino (lista de vértices). Devuelve los metros añadidos."""
        G, S, total = w["Gc"], w["Sc"], 0.0
        for a, b in zip(camino[:-1], camino[1:]):
            k = min(G[a][b], key=lambda q: G[a][b][q]["length"])
            L = S[a][b]["length"]
            H.add_edge(a, b, length=L, orig=k, repetida=True)
            total += L
        return total

    def emparejamiento_minimo(S, impares):
        """Emparejamiento perfecto de peso mínimo entre los vértices impares: algoritmo de la flor (blossom) de Edmonds, en la
        implementación de networkx, sobre la gráfica completa con distancias de camino más corto."""
        K = nx.Graph()
        for i, a in enumerate(impares):
            dist = nx.single_source_dijkstra_path_length(S, a, weight="length")
            K.add_weighted_edges_from((a, b, dist[b]) for b in impares[i + 1:])
        return list(nx.min_weight_matching(K))

    def unir_partes(S, H):
        """Caminos que unen las partes de H: árbol de expansión mínima sobre las partes, con la distancia entre dos partes
        (la menor entre un vértice de una y uno de la otra) como peso."""
        partes = list(nx.connected_components(H))
        C = nx.Graph()
        for i, p in enumerate(partes):
            dist, caminos = nx.multi_source_dijkstra(S, p, weight="length")
            for j in range(i + 1, len(partes)):
                n = min(partes[j], key=lambda q: dist.get(q, np.inf))
                C.add_edge(i, j, weight=dist[n], camino=caminos[n])
        return [a["camino"] for *_, a in nx.minimum_spanning_tree(C).edges(data=True)]

    def cartero_chino(w, inicio=None):
        """Ruta puerta a puerta: recorrer todas las aristas con demanda.
        1) Se emparejan los vértices de grado impar con peso mínimo y se duplican esos caminos: todos los grados quedan pares.
        2) Si quedan partes separadas, se unen con un árbol de expansión mínima cuyos caminos se recorren de ida y vuelta.
        3) La gráfica resultante es conexa y tiene todos sus grados pares: se obtiene un tour de Euler.
        Si la subgráfica con demanda es conexa, la ruta es mínima (teorema 2); si no, es una solución empírica."""
        G, S = w["Gc"], w["Sc"]
        H = nx.MultiGraph()
        for u, v, k, a in G.edges(keys=True, data=True):
            if a["demanda"] > 0 and u != v:
                H.add_edge(u, v, length=a["length"], orig=k, repetida=False)
        km_req = sum(a["length"] for *_, a in H.edges(data=True)) / 1000
        vacio = dict(km_requeridos=0.0, km_repetidos=0.0, km_total=0.0, componentes=0, pasos=[], inicio=None, pares=[], km_pares=0.0, partes=0)
        if H.number_of_edges() == 0:
            return vacio
        # componentes conexas de la red del camión dentro del área (sin la conexión exterior)
        dentro = nx.Graph([(u, v) for u, v, a in G.edges(data=True) if a["tipo"] != "conexion"])
        componentes = nx.number_connected_components(dentro)
        m_rep, pares = 0.0, []
        impares = [n for n, k in H.degree() if k % 2]
        for a, b in emparejamiento_minimo(S, impares):
            camino = nx.dijkstra_path(S, a, b, weight="length")
            metros = agregar_camino(H, w, camino)
            pares.append((camino, metros))
            m_rep += metros
        km_pares = m_rep / 1000
        partes = nx.number_connected_components(H)
        for camino in unir_partes(S, H):
            for _ in range(2):  # ida y vuelta: los grados siguen siendo pares
                m_rep += agregar_camino(H, w, camino)
        if not nx.is_eulerian(H):
            raise RuntimeError("La gráfica aumentada no resultó euleriana")
        if inicio not in H:
            if inicio is not None and inicio in S:
                dd = nx.single_source_dijkstra_path_length(S, inicio, weight="length")
                inicio = min(H.nodes, key=lambda n: dd.get(n, np.inf))
            else:
                inicio = next(iter(H.nodes))
        pasos = [dict(u=u, v=v, orig=H[u][v][k]["orig"], length=H[u][v][k]["length"], repetida=H[u][v][k]["repetida"])
                 for u, v, k in nx.eulerian_circuit(H, source=inicio, keys=True)]
        # Un tour de Euler puede leerse desde cualquiera de sus pasos por el inicio y en ambos sentidos: se elige la lectura que
        # empieza por un tramo con servicio, el de mayor demanda (en Lomas Verdes, la subida desde Arco Sur).
        inverso = [dict(p, u=p["v"], v=p["u"]) for p in reversed(pasos)]
        lecturas = [t[q:] + t[:q] for t in (pasos, inverso) for q, p in enumerate(t) if p["u"] == inicio]
        pasos = max(lecturas, key=lambda t: (not t[0]["repetida"], G[t[0]["u"]][t[0]["v"]][t[0]["orig"]]["demanda"]))
        return dict(km_requeridos=km_req, km_repetidos=m_rep / 1000, km_total=km_req + m_rep / 1000, componentes=componentes, pasos=pasos, inicio=inicio, pares=pares,
                    km_pares=km_pares, partes=partes)

    def nodos_cercanos(d, xy):
        ids = list(d["nodos"])
        P = np.array([d["nodos"][n] for n in ids])
        dist, j = cKDTree(P).query(xy)
        return [ids[k] for k in j], dist

    def distancias(S, fuentes, cutoff=None):
        return {f: nx.single_source_dijkstra_path_length(S, f, cutoff=cutoff, weight="length") for f in set(fuentes)}

    def asignar(w, nodos_punto):
        """Cada tramo con demanda va al punto más cercano POR CALLE (desde la mitad del tramo).
        Devuelve la caminata ponderada por habitantes y la carga (habitantes) de cada punto."""
        S, G = w["S"], w["G"]
        D = distancias(S, nodos_punto)
        tramos = [(i, u, v, a["length"], a["demanda"]) for u, v, i, a in G.edges(keys=True, data=True) if a["demanda"] > 0]
        carga = np.zeros(len(nodos_punto))
        cam, pesos, arista_punto = [], [], {}
        for i, u, v, L, dem in tramos:
            mejores = [min(D[p].get(u, np.inf), D[p].get(v, np.inf)) + L / 2 for p in nodos_punto]
            k = int(np.argmin(mejores))
            carga[k] += dem
            arista_punto[i] = k  # zona de la arista = punto al que va
            cam.append(mejores[k])
            pesos.append(dem)
        cam, pesos = np.array(cam), np.array(pesos)
        ok = np.isfinite(cam)
        return dict(carga=carga, arista_punto=arista_punto,
                    caminata_media=float(np.average(cam[ok], weights=pesos[ok])) if ok.any() else None,
                    caminata_max=float(cam[ok].max()) if ok.any() else None)

    def cobertura_esquinas(w, radio):
        """Cobertura de conjuntos: vértices con paso de camión tales que cada tramo con demanda tenga alguno a ≤ max(radio, m)
        metros a pie, medidos desde la mitad del tramo. m es la distancia al más cercano (L/2 si el camión llega al tramo).
        Algoritmo voraz (solución empírica): se elige cada vez el vértice que cubre más tramos aún sin cubrir; al final se quitan
        los que sobran."""
        S, G, cand = w["S"], w["G"], w["cand"]
        tramos = [(u, v, a["length"]) for u, v, a in G.edges(data=True) if a["demanda"] > 0]
        D = distancias(S, cand)
        dist = np.array([[min(D[c].get(u, np.inf), D[c].get(v, np.inf)) + L / 2 for c in cand] for u, v, L in tramos])
        minima = dist.min(axis=1)  # distancia al vértice con paso de camión más cercano
        cubre = dist <= np.maximum(radio, minima)[:, None] + 1e-6  # cubre[i, j]: el vértice j sirve al tramo i
        elegidos, faltan = [], np.ones(len(tramos), bool)
        while faltan.any():
            j = int(cubre[faltan].sum(axis=0).argmax())
            elegidos.append(j)
            faltan &= ~cubre[:, j]
        for j in list(elegidos):
            resto = [q for q in elegidos if q != j]
            if cubre[:, resto].any(axis=1).all():
                elegidos = resto
        return dict(nodos=[cand[j] for j in elegidos], tramos_largos=int((minima > radio).sum()))

    def porcentaje_a_pie(w, nodos_punto, limite, n=200):
        """% de habitantes a ≤ limite metros (por la calle) del punto más cercano, repartidos de forma uniforme en su tramo."""
        S, G = w["S"], w["G"]
        if not nodos_punto:
            return 0.0
        D = nx.multi_source_dijkstra_path_length(S, set(nodos_punto), weight="length")
        cerca = total = 0.0
        for u, v, a in G.edges(data=True):
            if a["demanda"] > 0:
                x = (np.arange(n) + 0.5) / n * a["length"]
                z = np.minimum(D.get(u, np.inf) + x, D.get(v, np.inf) + a["length"] - x)
                cerca += a["demanda"] * float((z <= limite).mean())
                total += a["demanda"]
        return 100 * cerca / total if total else 0.0

    def acceso_peatonal(w):
        """Puerta a puerta: los habitantes de tramos sin paso de camión caminan al vértice más cercano de un tramo atendido."""
        G = w["G"]
        pasa = {n for u, v, a in w["Gc"].edges(data=True) if a["demanda"] > 0 for n in (u, v)}
        D = nx.multi_source_dijkstra_path_length(w["S"], pasa, weight="length")
        t = [(min(D[u], D[v]) + a["length"] / 2, a["demanda"], a["length"]) for u, v, a in G.edges(data=True)
             if a["tipo"] == "peatonal" and a["demanda"] > 0]
        hab = sum(h for _, h, _ in t)
        return dict(tramos=sum(a["tipo"] == "peatonal" for *_, a in G.edges(data=True)), hab=hab,
                    km=sum(a["length"] for *_, a in G.edges(data=True) if a["tipo"] == "peatonal") / 1000,
                    media=sum(d * h for d, h, _ in t) / hab if hab else 0.0, maxima=max((d for d, *_ in t), default=0.0),
                    media_total=sum(d * h for d, h, _ in t) / w["poblacion"])

    def vertices_impares(w):
        """Vértices de grado impar en la subgráfica de aristas con demanda (teorema de Euler: un tour que pase
        una sola vez por cada arista existe solo si no hay vértices impares)."""
        req = nx.MultiGraph([(u, v) for u, v, a in w["Gc"].edges(data=True) if a["demanda"] > 0 and u != v])
        return [n for n, k in req.degree() if k % 2]

    def matriz(w, nodos_punto):
        D = distancias(w["Sc"], nodos_punto)
        return np.array([[D[a].get(b, np.nan) for b in nodos_punto] for a in nodos_punto])

    def ruta_puntos(w, nodos_punto, inicio=None):
        """Ruta cerrada que visita los puntos fijos.
        1) Árbol de expansión mínima (AEM) sobre la matriz de distancias por la red: su peso es una cota inferior.
        2) Recorrido en preorden del AEM desde el vértice de entrada (aproximación de factor 2 del agente viajero).
        3) Mejora local 2-opt: se invierten tramos del recorrido mientras se reduzca la longitud."""
        pts = list(dict.fromkeys(nodos_punto))
        if inicio is not None and inicio not in pts:
            pts = [inicio] + pts
        i0 = pts.index(inicio) if inicio in pts else 0
        n = len(pts)
        vacio = dict(puntos=pts, orden=pts, km=0.0, km_aem=0.0, km_preorden=0.0, aem=[], caminos=[], inicio=pts[i0] if pts else None)
        if n < 2:
            return vacio
        D = matriz(w, pts)
        D = np.where(np.isfinite(D), D, 1e7)
        K = nx.Graph()
        for a in range(n):
            for b in range(a + 1, n):
                K.add_edge(a, b, weight=float(D[a, b]))
        T = nx.minimum_spanning_tree(K)
        orden = list(nx.dfs_preorder_nodes(T, source=i0))

        def largo(o):
            return float(sum(D[o[k], o[(k + 1) % n]] for k in range(n)))

        km_pre = largo(orden) / 1000
        mejora = True
        while mejora:
            mejora = False
            for a in range(1, n - 1):
                for b in range(a + 1, n):
                    p, q, r, t = orden[a - 1], orden[a], orden[b], orden[(b + 1) % n]
                    if D[p, r] + D[q, t] < D[p, q] + D[r, t] - 1e-9:
                        orden[a:b + 1] = orden[a:b + 1][::-1]
                        mejora = True
        caminos = [nx.dijkstra_path(w["Sc"], pts[orden[k]], pts[orden[(k + 1) % n]], weight="length") for k in range(n)]
        return dict(puntos=pts, orden=[pts[k] for k in orden], km=largo(orden) / 1000, km_aem=T.size(weight="weight") / 1000,
                    km_preorden=km_pre, aem=[(pts[a], pts[b]) for a, b in T.edges()], caminos=caminos, inicio=pts[i0])

    return (
        acceso_peatonal,
        asignar,
        cartero_chino,
        cobertura_esquinas,
        es_via_rapida,
        estructura,
        grafo_ponderado,
        nodos_cercanos,
        porcentaje_a_pie,
        ruta_puntos,
        vertices_impares,
    )


@app.cell(hide_code=True)
def _():
    # Vértice (identificador de OSM) en el que empieza y termina la ruta del camión.
    # Lomas Verdes: la entrada desde la avenida Arco Sur, donde arranca la subida a la glorieta de la colonia.
    # Songjeong-dong: no se tiene una entrada verificable (None = el primero de la lista).
    INICIO = {"seul": None, "xalapa": 1700579224}
    return (INICIO,)


@app.cell(hide_code=True)
def _(
    DATOS,
    DONG_SEUL,
    INICIO,
    POBLACION_DONGS_2020,
    POBLACION_LOMAS_VERDES_2020,
    acceso_peatonal,
    asignar,
    cartero_chino,
    estructura,
    grafo_ponderado,
    nodos_cercanos,
    ruta_puntos,
):
    POBLACION = {"seul": POBLACION_DONGS_2020[DONG_SEUL], "xalapa": POBLACION_LOMAS_VERDES_2020}
    REDES = {_k: grafo_ponderado(DATOS[_k], POBLACION[_k]) for _k in DATOS}
    ESTRUCTURA = {_k: estructura(REDES[_k]) for _k in REDES}
    CARTERO = {_k: cartero_chino(REDES[_k], INICIO[_k]) for _k in REDES}
    ACCESO = {_k: acceso_peatonal(REDES[_k]) for _k in REDES}

    _of = DATOS["seul"]["oficiales"]
    _nodos, _snap = nodos_cercanos(DATOS["seul"], _of["xy"])
    _act = [i for i, f in enumerate(_of["filas"]) if f["estado"] == "en operación"]
    ESTACIONES_M = dict(
        filas=_of["filas"], xy=_of["xy"], nodos=_nodos, snap=_snap, activas=_act,
        nodos_activos=[_nodos[i] for i in _act], etiquetas=[_of["filas"][i]["id_estacion"] for i in _act],
    )
    ESTACIONES_M["asig"] = asignar(REDES["seul"], ESTACIONES_M["nodos_activos"])
    ESTACIONES_M["ruta"] = ruta_puntos(REDES["seul"], ESTACIONES_M["nodos_activos"], INICIO["seul"])
    ESTACIONES_M["km_ruta"] = ESTACIONES_M["ruta"]["km"]
    return ACCESO, CARTERO, ESTACIONES_M, ESTRUCTURA, POBLACION, REDES


@app.cell(hide_code=True)
def _(mo):
    radio_cobertura = mo.ui.slider(
        start=0, stop=200, step=25, value=75, include_input=True,
        label="R: cuánto se acepta caminar hasta el punto (m)",
    )
    return (radio_cobertura,)


@app.cell(hide_code=True)
def _(
    INICIO,
    REDES,
    asignar,
    cobertura_esquinas,
    radio_cobertura,
    ruta_puntos,
):
    # Propuesta de entrega en esquinas para AMBOS barrios, con el mismo radio R (comparación en igualdad de condiciones)
    def _esquinas(k):
        p = cobertura_esquinas(REDES[k], radio_cobertura.value)
        S = REDES[k]["S"]
        p["nodos"] = sorted(p["nodos"], key=lambda n: (-S.nodes[n]["y"], S.nodes[n]["x"]))  # norte → sur
        p["ruta"] = ruta_puntos(REDES[k], p["nodos"], INICIO[k])
        p["nodos"] = [n for n in p["ruta"]["orden"] if n in p["nodos"]]  # cada punto se numera según el orden de visita
        p["etiquetas"] = [str(i + 1) for i in range(len(p["nodos"]))]
        p["asig"] = asignar(REDES[k], p["nodos"]) if p["nodos"] else None
        p["km_ruta"] = p["ruta"]["km"]
        p["radio"] = radio_cobertura.value
        return p

    PROPUESTA = {_k: _esquinas(_k) for _k in REDES}
    return (PROPUESTA,)


@app.cell(hide_code=True)
def _(
    INICIO,
    REDES,
    cobertura_esquinas,
    porcentaje_a_pie,
    ruta_puntos,
):
    # Barrido de R (no depende del control): justifica el valor inicial del control deslizante
    def _caso(k, r):
        w = REDES[k]
        S = w["S"]
        ns = sorted(cobertura_esquinas(w, r)["nodos"], key=lambda n: (-S.nodes[n]["y"], S.nodes[n]["x"]))
        return dict(R=r, puntos=len(ns), a_pie=porcentaje_a_pie(w, ns, 100), km=ruta_puntos(w, ns, INICIO[k])["km"])

    BARRIDO_R = {_k: [_caso(_k, _r) for _r in range(0, 201, 25)] for _k in REDES}
    # mayor R del barrido que, en ambos barrios, baja a lo más TOLERANCIA puntos porcentuales el % de habitantes a 100 m o menos
    TOLERANCIA = 2
    R_ELEGIDO = max(
        [c["R"] for c in BARRIDO_R["seul"]
         if all(b[0]["a_pie"] - x["a_pie"] <= TOLERANCIA for b in BARRIDO_R.values() for x in b if x["R"] <= c["R"])], default=0)
    return BARRIDO_R, R_ELEGIDO, TOLERANCIA


@app.cell(hide_code=True)
def _(es_via_rapida, go, gpd, np, nx, qualitative):
    # ------------------------------------------------------------------ visualización
    # Convención en TODAS las figuras:
    #   color de arista  = zona (tramos que atiende la misma estación o esquina); azul si no hay zonas
    #   grosor de arista = peso de demanda h(e), en 3 clases
    #   etiqueta         = la misma en el mapa y en la gráfica (número de estación o E1, E2…)
    PALETA = qualitative.Bold + qualitative.Safe + qualitative.Vivid
    GRIS, VERDE = "#d0d0d0", "#2e9e6b"
    ANCHOS = (1.6, 3.4, 6.0)
    ANCHO_FIG = 612  # px: dos figuras lado a lado caben en la diapositiva sin desbordarse
    LEYENDA_ABAJO = dict(orientation="h", x=0, y=-0.02, yanchor="top", font=dict(size=9), bgcolor="rgba(255,255,255,0)")

    def vista_mapa(d, ancho, alto):
        """Centro y zoom que encuadran toda la ventana de estudio (MapLibre: el mundo mide 512 px en zoom 0).
        El 0.85 deja margen lateral: en pantallas angostas la figura mide menos que `ancho`."""
        try:
            caja = d["ventana"].bounds
            _n = np.array(list(d["nodos"].values()))  # incluye la conexión exterior, si la hay
            caja = (*np.minimum(caja[:2], _n.min(0)), *np.maximum(caja[2:], _n.max(0)))
        except AttributeError:  # respaldo: extensión de los vértices
            _v = np.array(list(d["nodos"].values()))
            caja = (*_v.min(0), *_v.max(0))
        b = lonlat(np.array(caja).reshape(2, 2), d["crs"])
        (x0, y0), (x1, y1) = b.min(0), b.max(0)
        latc = (y0 + y1) / 2
        merc = lambda y: np.degrees(np.log(np.tan(np.pi / 4 + np.radians(y) / 2)))
        zx = np.log2(0.85 * ancho * 360 / (512 * max(x1 - x0, 1e-6)))
        zy = np.log2(alto * 360 / (512 * max(merc(y1) - merc(y0), 1e-6)))
        return dict(lat=float(latc), lon=float((x0 + x1) / 2)), float(min(zx, zy) - 0.15)

    def paleta(n):
        return [PALETA[i % len(PALETA)] for i in range(n)]

    def clases_demanda(w):
        """Cortes de las 3 clases de grosor (terciles de h(e) > 0)."""
        dem = np.array([a["demanda"] for *_, a in w["G"].edges(data=True) if a["demanda"] > 0])
        return tuple(np.quantile(dem, [1 / 3, 2 / 3])) if len(dem) else (0.0, 0.0)

    def clase(dem, cortes):
        return 0 if dem <= cortes[0] else (1 if dem <= cortes[1] else 2)

    def lonlat(xy, crs):
        if len(xy) == 0:
            return np.empty((0, 2))
        s = gpd.GeoSeries(gpd.points_from_xy(xy[:, 0], xy[:, 1]), crs=crs).to_crs("EPSG:4326")
        return np.column_stack([s.x, s.y])

    def trazos_aristas(cls, ejes, segs, info, Z, cortes, resaltar):
        """Agrupa las aristas por (zona, clase de grosor): una traza por grupo."""
        grupos = {}
        for s, (i, dem, tipo) in zip(segs, info):
            z = Z["arista_zona"].get(i)
            if tipo == "peatonal":
                clave = ("peatonal", clase(dem, cortes))
            elif dem <= 0:
                clave = ("sin", 0)
            elif z is None:
                clave = ("base", clase(dem, cortes))
            elif resaltar and z not in resaltar:
                clave = ("apagada", clase(dem, cortes))
            else:
                clave = (z, clase(dem, cortes))
            grupos.setdefault(clave, []).append(s)
        trazos = []
        for (z, c), lista in sorted(grupos.items(), key=lambda kv: (isinstance(kv[0][0], str), str(kv[0]))):
            a, b = [], []
            for s in lista:
                a += list(s[:, 0]) + [None]
                b += list(s[:, 1]) + [None]
            if z == "sin":
                col, ancho = "#9e9e9e", 1.0
            elif z == "peatonal":
                col, ancho = VERDE, ANCHOS[c]
            elif z == "base":
                col, ancho = "#3969AC", ANCHOS[c]
            elif z == "apagada":
                col, ancho = GRIS, ANCHOS[c]
            else:
                col, ancho = Z["zonas"][z]["color"], ANCHOS[c]
            trazos.append(cls(**{ejes[0]: a, ejes[1]: b}, mode="lines", line=dict(color=col, width=ancho),
                              hoverinfo="skip", showlegend=False))
        return trazos

    def color_tramo(a):
        """Color de la etiqueta emergente: el mismo con que se dibuja el tramo."""
        return VERDE if a["tipo"] == "peatonal" else ("#3969AC" if a["demanda"] > 0 else "#757575")

    def globo(colores):
        return dict(bgcolor=colores, bordercolor="white", font=dict(color="white", size=14))

    def leyenda_grosor(fig, cortes, peatonal=False):
        nombres = [f"h(e) ≤ {cortes[0]:.0f} hab.", f"{cortes[0]:.0f}–{cortes[1]:.0f} hab.", f"> {cortes[1]:.0f} hab."]
        for ancho, nom in zip(ANCHOS, nombres):
            fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color="#555", width=ancho),
                                     name=nom))
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color="#9e9e9e", width=1),
                                 name="sin demanda"))
        if peatonal:
            fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color=VERDE, width=3),
                                     name="andador (sin paso de camión)"))

    def texto_tramo(a):
        return (f"{a['name'] or 'calle sin nombre'}<br>w(e) = {a['length']:.0f} m · h(e) ≈ {a['demanda']:.0f} hab."
                + (" · vía rápida (sin demanda)" if es_via_rapida(a["highway"]) else "")
                + {"peatonal": " · sin paso de camión", "conexion": " · conexión fuera del área"}.get(a["tipo"], ""))

    def texto_estacion(f, hab=None):
        ref = f.get("referencia_es") or ""
        return (f"<b>Estación {f['id_estacion']}</b> · {f['estado']}<br>{f['direccion_romanizada_aprox']}"
                + (f"<br><i>{ref}</i>" if ref else "") + f"<br>{f['dias']}, {f['hora_inicio']}–{f['hora_fin']} h"
                )

    def figura_mapa(d, w, Z, resaltar=None, alto=400, ancho=ANCHO_FIG):
        """Mapa con la gráfica ponderada encima. Mismos colores, grosores y etiquetas que figura_grafo."""
        crs, fig, G = d["crs"], go.Figure(), w["G"]
        cortes = clases_demanda(w)
        v = d["ventana"]
        anillo = v.exterior if v.geom_type == "Polygon" else max(v.geoms, key=lambda g: g.area).exterior
        c = lonlat(np.asarray(anillo.coords), crs)
        fig.add_trace(go.Scattermap(lon=c[:, 0], lat=c[:, 1], mode="lines", line=dict(color="#333", width=2),
                                    name=f"Área de estudio ({d['area_km2']} km²)", hoverinfo="skip"))
        ar = d["aristas"]
        if ar:
            ll = lonlat(np.vstack([a["coords"] for a in ar]), crs)
            segs = np.split(ll, np.cumsum([len(a["coords"]) for a in ar])[:-1])
            info = [(i, G.edges[a["u"], a["v"], i]["demanda"], a["tipo"]) for i, a in enumerate(ar)]
            for t in trazos_aristas(go.Scattermap, ("lon", "lat"), segs, info, Z, cortes, resaltar):
                fig.add_trace(t)
            mid = np.array([s[len(s) // 2] for s in segs])
            datos = [dict(a, demanda=dem) for (_, dem, _), a in zip(info, ar)]
            txt = [texto_tramo(a) for a in datos]
            fig.add_trace(go.Scattermap(lon=mid[:, 0], lat=mid[:, 1], mode="markers", marker=dict(size=10, opacity=0),
                                        text=txt, hoverinfo="text", showlegend=False, hoverlabel=globo([color_tramo(a) for a in datos])))
        if d["nodos"]:
            P = lonlat(np.array(list(d["nodos"].values())), crs)
            fig.add_trace(go.Scattermap(lon=P[:, 0], lat=P[:, 1], mode="markers", marker=dict(size=4, color="#444"),
                                        name="Vértices (esquinas y finales de calle)", hoverinfo="skip"))
        anclas_mapa(fig, d, Z, resaltar)
        if Z.get("marcados"):
            M = lonlat(np.array([d["nodos"][n] for n in Z["marcados"]["nodos"]]), crs)
            fig.add_trace(go.Scattermap(lon=M[:, 0], lat=M[:, 1], mode="markers", marker=dict(size=9, color="#d62728"),
                                        name=Z["marcados"]["nombre"], hoverinfo="skip"))
        centro, zoom = vista_mapa(d, ancho, alto - 60)  # la leyenda ocupa la parte inferior
        fig.update_layout(map=dict(style="carto-positron", center=centro, zoom=zoom), height=alto,
                          margin=dict(l=0, r=0, t=0, b=0), legend=LEYENDA_ABAJO)
        return fig

    def anclas_mapa(fig, d, Z, resaltar):
        crs = d["crs"]
        zs = Z["zonas"]
        if zs:
            A = lonlat(np.array([z["xy_mapa"] for z in zs]), crs)
            cols = [z["color"] if not resaltar or k in resaltar else GRIS for k, z in enumerate(zs)]
            if zs[0]["es_punto"]:
                tam = np.full(len(zs), 15.0)
                fig.add_trace(go.Scattermap(lon=A[:, 0], lat=A[:, 1], mode="markers", marker=dict(size=tam + 4, color="#111"),
                                            hoverinfo="skip", showlegend=False))
                fig.add_trace(go.Scattermap(lon=A[:, 0], lat=A[:, 1], mode="markers", marker=dict(size=tam, color=cols),
                                            hovertext=[z["texto"] for z in zs], hoverinfo="text", name=Z["nombre_puntos"]))
                # lon/lat → coordenadas aproximadamente isótropas para medir choques entre etiquetas
                _xy = np.column_stack([A[:, 0] * np.cos(np.radians(A[:, 1].mean())), A[:, 1]])
                for k, (z, tp) in enumerate(zip(zs, colocar_etiquetas(_xy, [z["etiqueta"] for z in zs], tam))):
                    fig.add_trace(go.Scattermap(lon=[A[k, 0]], lat=[A[k, 1]], mode="text", text=[z["etiqueta"]],
                                                textposition=tp, textfont=dict(size=12, color="#111"),
                                                hoverinfo="skip", showlegend=False))
            else:
                # en Scattermap el color del texto es uno por traza: una traza por sector
                for k, z in enumerate(zs):
                    fig.add_trace(go.Scattermap(lon=[A[k, 0]], lat=[A[k, 1]], mode="markers+text",
                                                marker=dict(size=22, color="white", opacity=0.85),
                                                text=[z["etiqueta"]], textfont=dict(size=16, color=cols[k]),
                                                hovertext=[z["texto"]], hoverinfo="text", name="Sectores (etiqueta)",
                                                legendgroup="sectores", showlegend=k == 0))
        if Z.get("extras"):
            B = lonlat(np.array([x["xy_mapa"] for x in Z["extras"]]), crs)
            fig.add_trace(go.Scattermap(lon=B[:, 0], lat=B[:, 1], mode="markers+text", marker=dict(size=12, color="#777"),
                                        text=[x["etiqueta"] for x in Z["extras"]], textposition="top right",
                                        textfont=dict(size=11, color="#777"), hovertext=[x["texto"] for x in Z["extras"]],
                                        hoverinfo="text", name="Estaciones suspendidas"))

    DISPOSICIONES = {
        "Resortes (separa los vértices)": "resortes",
        "Árbol por niveles desde el vértice central": "arbol",
        "Geográfica (posiciones reales)": "geografica",
    }

    def norm_geo(S):
        geo = {n: np.array([a["x"], a["y"]]) for n, a in S.nodes(data=True)}
        G0 = np.array(list(geo.values()))
        c, esc = G0.mean(0), max(np.ptp(G0, axis=0).max(), 1.0)
        return {n: (p - c) / esc for n, p in geo.items()}

    def arbol_bfs(S, geo):
        """Árbol de búsqueda en anchura desde el vértice central de cada componente: profundidad en el eje vertical,
        hojas repartidas en el horizontal (cada vértice centrado sobre sus hijos)."""
        pos, x0 = {}, 0.0
        comps = sorted(nx.connected_components(S), key=len, reverse=True)
        for comp in comps:
            H = S.subgraph(comp)
            raiz = nx.center(H)[0] if len(comp) > 1 else next(iter(comp))
            T = nx.bfs_tree(H, raiz)
            prof = nx.single_source_shortest_path_length(T, raiz)
            xs, cont = {}, [0]
            pila = [(raiz, False)]
            while pila:  # recorrido en profundidad iterativo (sin límite de recursión)
                n, visto = pila.pop()
                hijos = sorted(T.successors(n), key=lambda h: np.arctan2(*(geo[h] - geo[n])[::-1]))
                if not hijos:
                    xs[n] = cont[0]
                    cont[0] += 1
                elif visto:
                    xs[n] = float(np.mean([xs[h] for h in hijos]))
                else:
                    pila.append((n, True))
                    pila.extend((h, False) for h in reversed(hijos))
            ancho = max(cont[0] - 1, 1)
            dmax = max(max(prof.values()), 1)
            for n in comp:
                pos[n] = np.array([x0 + xs[n] / ancho * 1.4, -prof[n] / dmax])
            x0 += 1.6
        return pos

    def posiciones(w, metodo="resortes", factor=1.0):
        """Disposición de la vista abstracta. Las posiciones no tienen significado métrico: solo se conserva
        qué vértice se conecta con cuál."""
        S = w["S"]
        geo = norm_geo(S)
        if metodo == "geografica":
            return geo
        if metodo == "arbol":
            return arbol_bfs(S, geo)
        if metodo == "resortes":
            return nx.spring_layout(S, pos=geo, iterations=200, seed=1, k=factor * 1.2 / np.sqrt(S.number_of_nodes()))
        pos = {}
        for comp in nx.connected_components(S):  # Kamada-Kawai por componente conexa
            comp = list(comp)
            if len(comp) <= 2:
                pos.update({n: geo[n] for n in comp})
                continue
            p = nx.kamada_kawai_layout(S.subgraph(comp), pos={n: geo[n] for n in comp}, weight=None)
            P = np.array([p[n] for n in comp])
            Q = np.array([geo[n] for n in comp])
            f = max(np.ptp(Q, axis=0).max(), 0.05) / max(np.ptp(P, axis=0).max(), 1e-9)
            pos.update({n: (p[n] - P.mean(0)) * f + Q.mean(0) for n in comp})
        return pos

    POSICIONES_TEXTO = {
        "top right": (1, 1), "top left": (-1, 1), "bottom right": (1, -1), "bottom left": (-1, -1),
        "middle right": (1, 0), "middle left": (-1, 0), "top center": (0, 1), "bottom center": (0, -1),
    }

    def colocar_etiquetas(xy, etiquetas, tamanos):
        """Elige para cada etiqueta la posición (de 8 posibles) que menos choca con las etiquetas ya colocadas
        y con los marcadores. Escala aproximada: rango de los datos."""
        xy = np.asarray(xy, float)
        if len(xy) == 0:
            return []
        R = max(np.ptp(xy, axis=0).max(), 1e-9)
        alto, ancho_car, sep = 0.035 * R, 0.017 * R, 0.02 * R
        cajas = [(x - 0.01 * R * t / 10, y - 0.01 * R * t / 10, x + 0.01 * R * t / 10, y + 0.01 * R * t / 10)
                 for (x, y), t in zip(xy, np.broadcast_to(np.asarray(tamanos, float), (len(xy),)))]
        elegidas = []
        orden = np.argsort(-np.asarray(np.broadcast_to(np.asarray(tamanos, float), (len(xy),))))
        res = [None] * len(xy)
        for i in orden:
            (x, y), et = xy[i], etiquetas[i]
            w = ancho_car * len(et)
            mejor, mejor_c = None, np.inf
            for nombre, (dx, dy) in POSICIONES_TEXTO.items():
                cx = x + dx * (sep + w / 2)
                cy = y + dy * (sep + alto / 2)
                caja = (cx - w / 2, cy - alto / 2, cx + w / 2, cy + alto / 2)
                costo = 0.0
                for b in elegidas + [c for j, c in enumerate(cajas) if j != i]:
                    sx = max(0.0, min(caja[2], b[2]) - max(caja[0], b[0]))
                    sy = max(0.0, min(caja[3], b[3]) - max(caja[1], b[1]))
                    costo += sx * sy
                if costo < mejor_c - 1e-12:
                    mejor, mejor_c, mejor_caja = nombre, costo, caja
            res[i] = mejor
            elegidas.append(mejor_caja)
        return res

    def figura_grafo(w, Z, titulo, resaltar=None, alto=400, metodo_disp="resortes", factor=1.0):
        """La misma gráfica ponderada, sin mapa. Mismos colores (zona), grosores (h(e)) y etiquetas que el mapa."""
        S, G = w["S"], w["G"]
        Ga = nx.MultiGraph([(u, v) for u, v, a in G.edges(data=True) if a["tipo"] != "conexion"])
        fig = go.Figure()
        if S.number_of_edges() == 0:
            fig.update_layout(title=dict(text=titulo + " (sin calles)"), height=alto)
            return fig
        pos = posiciones(w, metodo_disp, factor)
        cortes = clases_demanda(w)
        segs, info = [], []
        for u, v, i, a in G.edges(keys=True, data=True):
            if u != v and a["tipo"] != "conexion":
                segs.append(np.array([pos[u], pos[v]]))
                info.append((i, a["demanda"], a["tipo"]))
        for t in trazos_aristas(go.Scatter, ("x", "y"), segs, info, Z, cortes, resaltar):
            fig.add_trace(t)
        # información al pasar el cursor: tramos (en su punto medio) y vértices
        med, txt, cols = [], [], []
        for u, v, i, a in G.edges(keys=True, data=True):
            if u != v and a["tipo"] != "conexion":
                for t in (0.3, 0.5, 0.7):
                    med.append((1 - t) * np.asarray(pos[u]) + t * np.asarray(pos[v]))
                    txt.append(texto_tramo(a))
                    cols.append(color_tramo(a))
        med = np.array(med)
        fig.add_trace(go.Scatter(x=med[:, 0], y=med[:, 1], mode="markers", marker=dict(size=10, color="rgba(0,0,0,0)"),
                                 hovertext=txt, hoverinfo="text", showlegend=False, hoverlabel=globo(cols)))
        P = np.array([pos[n] for n in S.nodes()])
        fig.add_trace(go.Scatter(x=P[:, 0], y=P[:, 1], mode="markers", name="Vértices", marker=dict(size=5, color="#444"),
                                 hovertext=[f"Vértice: inciden {Ga.degree(n)} tramos" for n in S.nodes()], hoverinfo="text",
                                 hoverlabel=globo("#444")))
        zs = Z["zonas"]
        if zs:
            Q = np.array([pos[z["nodo"]] for z in zs])
            # puntos que comparten vértice: se separan en círculo alrededor de él para que no se encimen
            R = max(np.ptp(np.array(list(pos.values())), axis=0).max(), 1e-9)
            for n in {z["nodo"] for z in zs}:
                idx = [k for k, z in enumerate(zs) if z["nodo"] == n]
                if len(idx) > 1:
                    for j, k in enumerate(idx):
                        ang = 2 * np.pi * j / len(idx)
                        Q[k] = Q[k] + 0.025 * R * np.array([np.cos(ang), np.sin(ang)])
            if zs[0]["es_punto"]:
                tam = np.full(len(zs), 12.0)
            else:
                tam = np.full(len(zs), 20.0)
            posic = colocar_etiquetas(Q, [z["etiqueta"] for z in zs], tam) if zs[0]["es_punto"] else ["middle center"] * len(zs)
            for k, z in enumerate(zs):
                col = z["color"] if not resaltar or k in resaltar else GRIS
                fig.add_trace(go.Scatter(
                    x=[Q[k, 0]], y=[Q[k, 1]], mode="markers+text",
                    marker=dict(size=tam[k], color=col if z["es_punto"] else "white",
                                line=dict(color="#111" if z["es_punto"] else col, width=1.2 if z["es_punto"] else 3)),
                    text=[z["etiqueta"]], textposition=posic[k],
                    textfont=dict(size=11 if z["es_punto"] else 14, color="#111" if z["es_punto"] else col),
                    hovertext=[z["texto"]], hoverinfo="text", showlegend=False,
                ))
        _ocupados = {z["nodo"] for z in Z["zonas"]}
        _R = max(np.ptp(np.array(list(pos.values())), axis=0).max(), 1e-9)
        for x in Z.get("extras", []):
            q = np.asarray(pos[x["nodo"]]) + (0.03 * _R * np.array([-0.7, -0.7]) if x["nodo"] in _ocupados else 0)
            fig.add_trace(go.Scatter(x=[q[0]], y=[q[1]], mode="markers+text", marker=dict(size=12, color="#777", symbol="x"),
                                     text=[x["etiqueta"]], textposition="top right", textfont=dict(size=10, color="#777"),
                                     hovertext=[x["texto"]], hoverinfo="text", showlegend=False))
        if Z.get("marcados"):
            M = np.array([pos[n] for n in Z["marcados"]["nodos"]])
            fig.add_trace(go.Scatter(x=M[:, 0], y=M[:, 1], mode="markers", marker=dict(size=8, color="#d62728"),
                                     name=Z["marcados"]["nombre"],
                                     hovertext=[f"Vértice de grado impar: inciden {Ga.degree(n)} tramos" for n in Z["marcados"]["nodos"]],
                                     hoverinfo="text", hoverlabel=globo("#d62728")))
        leyenda_grosor(fig, cortes, any(a["tipo"] == "peatonal" for *_, a in G.edges(data=True)))
        fig.update_layout(title=dict(text=titulo, font=dict(size=13)), height=alto,
                          margin=dict(l=5, r=5, t=35, b=5), plot_bgcolor="white", xaxis=dict(visible=False),
                          legend=LEYENDA_ABAJO, hoverlabel=dict(font=dict(size=14)),
                          # solo la disposición geográfica conserva las proporciones; las demás llenan el cuadro
                          yaxis=dict(visible=False, scaleanchor="x" if metodo_disp == "geografica" else None))
        return fig

    def figura_grados(redes, nombres):
        fig = go.Figure()
        for k, w in redes.items():
            g = np.array([x for _, x in w["G"].degree()])
            g = np.where(g >= 5, 5, g)
            fig.add_trace(go.Bar(x=["1 (sin salida)", "2", "3", "4", "5+"], y=[100 * (g == x).mean() for x in (1, 2, 3, 4, 5)],
                                 name=nombres[k]))
        fig.update_layout(barmode="group", height=290, margin=dict(l=10, r=10, t=40, b=10),
                          title=dict(text="Distribución de grados de los vértices"),
                          yaxis=dict(title=dict(text="% de vértices")), xaxis=dict(title=dict(text="grado (tramos que inciden)")))
        return fig

    return (
        ANCHO_FIG,
        DISPOSICIONES,
        LEYENDA_ABAJO,
        figura_grados,
        figura_grafo,
        figura_mapa,
        lonlat,
        texto_estacion,
        vista_mapa,
    )


@app.cell(hide_code=True)
def _(ANCHO_FIG, LEYENDA_ABAJO, go, lonlat, np, vista_mapa):
    # ------------------------------------------------------------------ figuras de rutas
    def segmentos_lonlat(d, cache={}):
        """Geometría de cada arista en lon/lat (índice = posición en d['aristas'] = clave de la arista en G)."""
        clave = id(d)
        if clave not in cache:
            ar = d["aristas"]
            ll = lonlat(np.vstack([a["coords"] for a in ar]), d["crs"])
            cache[clave] = np.split(ll, np.cumsum([len(a["coords"]) for a in ar])[:-1])
        return cache[clave]

    def lineas(segs):
        a, b = [], []
        for s in segs:
            a += list(s[:, 0]) + [None]
            b += list(s[:, 1]) + [None]
        return a, b

    def base_mapa(d, fig):
        v = d["ventana"]
        anillo = v.exterior if v.geom_type == "Polygon" else max(v.geoms, key=lambda g: g.area).exterior
        c = lonlat(np.asarray(anillo.coords), d["crs"])
        fig.add_trace(go.Scattermap(lon=c[:, 0], lat=c[:, 1], mode="lines", line=dict(color="#333", width=1.5),
                                    name="Área de estudio", hoverinfo="skip"))
        segs = segmentos_lonlat(d)
        x, y = lineas([s for s, a in zip(segs, d["aristas"]) if a["tipo"] == "peatonal"])
        if x:
            fig.add_trace(go.Scattermap(lon=x, lat=y, mode="lines", line=dict(color=VERDE, width=1.5),
                                        name="Andadores (sin paso de camión)", hoverinfo="skip"))
        x, y = lineas([s for s, a in zip(segs, d["aristas"]) if a["tipo"] != "peatonal"])
        fig.add_trace(go.Scattermap(lon=x, lat=y, mode="lines", line=dict(color="#bdbdbd", width=1.5),
                                    name="Calles (no recorridas aún)", hoverinfo="skip"))

    def marcar_vertice(fig, d, n, nombre, color, tam=14):
        P = lonlat(np.array([d["nodos"][n]]), d["crs"])
        fig.add_trace(go.Scattermap(lon=P[:, 0], lat=P[:, 1], mode="markers", marker=dict(size=tam + 4, color="#111"),
                                    hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scattermap(lon=P[:, 0], lat=P[:, 1], mode="markers", marker=dict(size=tam, color=color),
                                    name=nombre, hovertext=[nombre], hoverinfo="text"))

    def disenio_mapa(fig, d, alto, ancho=ANCHO_FIG):
        centro, zoom = vista_mapa(d, ancho, alto - 95)  # la leyenda ocupa la parte inferior
        fig.update_layout(map=dict(style="carto-positron", center=centro, zoom=zoom), height=alto,
                          margin=dict(l=0, r=0, t=0, b=0), legend=LEYENDA_ABAJO)
        return fig

    def figura_circuito(d, C, pct=100, alto=380, nombre_inicio="Vértice de inicio y fin"):
        """Tour de Euler de la gráfica aumentada. Azul: tramo atendido (primera pasada);
        rojo: tramo repetido (traslado sin servicio). Solo se dibujan los primeros `pct` % de los pasos."""
        fig = go.Figure()
        base_mapa(d, fig)
        P = C["pasos"]
        if not P:
            return disenio_mapa(fig, d, alto)
        segs = segmentos_lonlat(d)
        m = int(round(len(P) * pct / 100))
        hechos = P[:m]
        km_s = sum(p["length"] for p in hechos if not p["repetida"]) / 1000
        km_r = sum(p["length"] for p in hechos if p["repetida"]) / 1000
        # el rojo (más ancho) va debajo: un tramo atendido y además repetido se ve azul con borde rojo
        for rep, col, ancho, nom in ((True, "#d62728", 7.0, f"Tramo sin servicio: repetido o de paso ({km_r:.1f} km)"),
                                     (False, "#1f5fbf", 3.0, f"Tramo atendido ({km_s:.1f} km)")):
            x, y = lineas([segs[p["orig"]] for p in hechos if p["repetida"] == rep])
            fig.add_trace(go.Scattermap(lon=x or [None], lat=y or [None], mode="lines",
                                        line=dict(color=col, width=ancho), name=nom, hoverinfo="skip"))
        marcar_vertice(fig, d, C["inicio"], nombre_inicio, "#ffd600", 15)
        marcar_vertice(fig, d, hechos[-1]["v"] if m else C["inicio"], f"Camión en el paso {m} de {len(P)}", "#ff7f0e", 9)
        return disenio_mapa(fig, d, alto)

    def figura_ruta_puntos(d, w, R, etiquetas, alto=380, color="#b15928", nombre_inicio=None):
        """Ruta cerrada por la calle entre puntos fijos; el número indica el orden de visita. Con `nombre_inicio` se marca el inicio."""
        fig = go.Figure()
        base_mapa(d, fig)
        if not R["caminos"]:
            return disenio_mapa(fig, d, alto)
        G, segs = w["Gc"], segmentos_lonlat(d)
        tramos = []
        for cam in R["caminos"]:
            for a, b in zip(cam[:-1], cam[1:]):
                tramos.append(segs[min(G[a][b], key=lambda q: G[a][b][q]["length"])])
        x, y = lineas(tramos)
        fig.add_trace(go.Scattermap(lon=x, lat=y, mode="lines", line=dict(color=color, width=3.5),
                                    name=f"Ruta por la calle ({R['km']:.1f} km)", hoverinfo="skip"))
        et = dict(etiquetas)
        if nombre_inicio or R["inicio"] not in et:
            marcar_vertice(fig, d, R["inicio"], nombre_inicio or "Vértice de inicio y fin", "#ffd600", 19)
        orden = [n for n in R["orden"] if n in et]
        Q = lonlat(np.array([d["nodos"][n] for n in orden]), d["crs"])
        textos = [f"{k + 1}" for k in range(len(orden))]
        fig.add_trace(go.Scattermap(lon=Q[:, 0], lat=Q[:, 1], mode="markers", marker=dict(size=13, color="#111"),
                                    hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scattermap(lon=Q[:, 0], lat=Q[:, 1], mode="markers+text", marker=dict(size=10, color="white"),
                                    text=textos, textposition="top right", textfont=dict(size=12, color="#111"),
                                    hovertext=[f"Parada {k + 1}: {et[n]}" for k, n in enumerate(orden)], hoverinfo="text",
                                    name="Parada propuesta (número = orden de visita)"))
        return disenio_mapa(fig, d, alto)

    def figura_cotas(rutas, alto=270):
        """Recta numérica por barrio: w(T), w(C) y 2w(T); la franja es el intervalo que contiene a la longitud óptima."""
        fig = go.Figure()
        nombres = list(rutas)[::-1]  # el primero queda arriba
        for k, b in enumerate(nombres):
            r, inicio = rutas[b], k == 0
            t, c = r["km_aem"], r["km"]
            fig.add_trace(go.Scatter(x=[0, 2 * t], y=[k, k], mode="lines", line=dict(color="#c3ccd6", width=2),
                                     hoverinfo="skip", showlegend=False))
            fig.add_trace(go.Scatter(x=[t, c], y=[k, k], mode="lines", line=dict(color="#a9c4e6", width=22),
                                     hoverinfo="skip", legendgroup="i", showlegend=inicio,
                                     name="Intervalo que contiene a ℓ<sub>opt</sub>"))
            for v, txt, nom, col, sim, dy in (
                (t, "w(T)", "Cota inferior: árbol T", "#2ca02c", "circle", 24),
                (c, "w(C)", "Ruta obtenida C", "#6a3d9a", "diamond", -24),
                (2 * t, "2w(T)", "Cota superior garantizada", "#ffffff", "circle", 24),
            ):
                fig.add_trace(go.Scatter(
                    x=[v], y=[k], mode="markers", name=nom, legendgroup=nom, showlegend=inicio,
                    marker=dict(size=16, color=col, symbol=sim, line=dict(width=2, color="#24303d")),
                    hovertemplate=f"{b}<br>{nom}: {v:.2f} km<extra></extra>"))
                fig.add_annotation(x=v, y=k, yshift=dy, text=f"{txt} = {v:.2f}", showarrow=False,
                                   font=dict(size=16, color="#24303d"))
            fig.add_annotation(x=(t + c) / 2, y=k, text="ℓ<sub>opt</sub>", showarrow=False, font=dict(size=17, color="#24303d"))
        tope = max([2 * r["km_aem"] for r in rutas.values()] + [1.0])
        fig.update_layout(height=alto, margin=dict(l=155, r=20, t=10, b=10), plot_bgcolor="white",
                          xaxis=dict(range=[0, tope * 1.1], ticksuffix=" km", gridcolor="#e8edf2", tickfont=dict(size=14),
                                     zeroline=False),
                          yaxis=dict(tickvals=list(range(len(nombres))), ticktext=[f"<b>{b}</b>" for b in nombres],
                                     range=[-0.65, len(nombres) - 0.35], tickfont=dict(size=17), showgrid=False, zeroline=False),
                          legend=dict(orientation="h", x=0, y=-0.16, yanchor="top", font=dict(size=14)))
        return fig

    def figura_barrido(barrido, r_elegido, alto=235):
        """Efecto de R: tres paneles (puntos, habitantes cerca, km de ruta), una línea por barrio."""
        from plotly.subplots import make_subplots

        paneles = [("puntos", "Puntos de recolección", ""), ("a_pie", "Habitantes a 100 m o menos (%)", " %"),
                   ("km", "Longitud de la ruta (km)", " km")]
        fig = make_subplots(rows=1, cols=3, subplot_titles=[t for _, t, _ in paneles], horizontal_spacing=0.06)
        estilos = {"seul": ("Songjeong-dong", "#3969ac", "circle"), "xalapa": ("Lomas Verdes", "#b15928", "diamond")}
        for c, (clave, titulo, uni) in enumerate(paneles, start=1):
            for k, (nom, col, sim) in estilos.items():
                fig.add_trace(go.Scatter(
                    x=[p["R"] for p in barrido[k]], y=[p[clave] for p in barrido[k]], mode="lines+markers", name=nom,
                    legendgroup=nom, showlegend=c == 1, line=dict(color=col, width=2), marker=dict(size=9, symbol=sim),
                    hovertemplate=f"{nom}, R = %{{x}} m: %{{y:.1f}}{uni}<extra></extra>"), row=1, col=c)
            fig.add_vline(x=r_elegido, line=dict(color="#24303d", width=1.5, dash="dash"), row=1, col=c)
        fig.update_xaxes(dtick=50, ticksuffix=" m", showgrid=False, tickfont=dict(size=13))
        fig.update_yaxes(rangemode="tozero", gridcolor="#e8edf2", tickfont=dict(size=13))
        fig.update_layout(height=alto, margin=dict(l=40, r=20, t=32, b=8), plot_bgcolor="white",
                          legend=dict(orientation="h", x=0.7, y=0.04, yanchor="bottom", font=dict(size=14),
                                      bgcolor="rgba(255,255,255,0.8)"))
        return fig

    return (
        figura_barrido,
        figura_circuito,
        figura_cotas,
        figura_ruta_puntos,
    )


@app.cell(hide_code=True)
def _(DATOS, ESTACIONES_M, PROPUESTA, REDES, texto_estacion, vertices_impares):
    # ------------------------------------------------------------------ elementos que se dibujan sobre la gráfica
    # Sin zonas: todas las aristas con demanda se dibujan en azul (grosor = h(e)); los puntos se marcan con un solo color.
    def _puntos(nodos, etiquetas, xy_mapa, textos, color, nombre, extras=(), marcados=None):
        zonas = [dict(etiqueta=e, color=color, xy_mapa=xy, nodo=n, es_punto=True, texto=t, carga=1.0)
                 for e, xy, n, t in zip(etiquetas, xy_mapa, nodos, textos)]
        return dict(arista_zona={}, zonas=zonas, extras=list(extras), nombre_puntos=nombre, marcados=marcados)

    def _impares(k):
        return dict(nodos=vertices_impares(REDES[k]), nombre="Vértices de grado impar")

    _f, _act = ESTACIONES_M["filas"], ESTACIONES_M["activas"]
    Z_SEUL = _puntos(
        nodos=ESTACIONES_M["nodos_activos"], etiquetas=[_f[i]["id_estacion"].split("-")[-1] for i in _act],
        xy_mapa=[ESTACIONES_M["xy"][i] for i in _act], textos=[texto_estacion(_f[i]) for i in _act],
        color="#6a3d9a", nombre="Estaciones de reciclables (número oficial)",
        extras=[dict(xy_mapa=ESTACIONES_M["xy"][i], nodo=ESTACIONES_M["nodos"][i], etiqueta=_f[i]["id_estacion"].split("-")[-1],
                     texto=texto_estacion(_f[i])) for i in range(len(_f)) if i not in _act],
        marcados=_impares("seul"),
    )
    Z_XAL = _puntos([], [], [], [], "#000", "", marcados=_impares("xalapa"))

    def _z_prop(k):
        p = PROPUESTA[k]
        return _puntos(nodos=p["nodos"], etiquetas=p["etiquetas"], xy_mapa=[DATOS[k]["nodos"][n] for n in p["nodos"]],
                       textos=[f"Parada propuesta {e}<br>recibe a {c:.0f} hab." for e, c in zip(p["etiquetas"], p["asig"]["carga"])], color="#b15928", nombre="Paradas propuestas")

    Z_PROP = {_k: _z_prop(_k) for _k in PROPUESTA}
    Z_VACIA = _puntos([], [], [], [], "#000", "")
    return Z_PROP, Z_SEUL, Z_VACIA, Z_XAL


@app.cell(hide_code=True)
def _(DISPOSICIONES, mo):
    disposicion = mo.ui.dropdown(options=DISPOSICIONES, value="Resortes (separa los vértices)",
                                 label="Disposición de la gráfica")
    separacion = mo.ui.slider(start=0.5, stop=4.0, step=0.25, value=1.5, include_input=True,
                              label="Separación (solo resortes)")
    avance = mo.ui.slider(start=0, stop=100, step=1, value=0, include_input=True, full_width=True,
                          label="Avance del recorrido (% de los pasos)")
    return avance, disposicion, separacion


@app.cell(hide_code=True)
def _(enunciado, mo):
    mo.vstack([mo.md("## Modelo: gráfica ponderada $G = (V, E, w, h)$"), enunciado("sencillo",
        r"""
        * $V$: vértices, es decir, intersecciones y extremos de la red vial.
        * $E$: aristas. Cada arista $e = uv$ es un **tramo**: la parte de una calle entre dos vértices consecutivos.
        * $w(e)$: **longitud** del tramo, en metros (costo de recorrerlo).
        * $h(e)$: **habitantes** estimados en el tramo (demanda).
        * $G_c$: parte de $G$ por la que **pasa el camión** (sin andadores).

        Sobre la misma gráfica, la demanda puede asignarse de dos formas:

        | | **Puerta a puerta** | **Puntos fijos** |
        |---|---|---|
        | Ubicación de la demanda | En las aristas: $h(e)$ | En un subconjunto de vértices: cada punto acumula la demanda de los tramos que atiende |
        | Recorrido del camión | Todas las aristas de $G_c$ con $h(e) > 0$ | Únicamente los vértices-punto |
        | Problema clásico asociado | Cartero chino (tour de Euler) | Cobertura (dónde poner los puntos) y agente viajero (en qué orden visitarlos) |
        | Desplazamiento del habitante | Ninguno, salvo en los andadores | Hasta el punto asignado |
        """, 0.86)], gap=0.3)


@app.cell(hide_code=True)
def _(POBLACION, REDES, compacto, enunciado, mo):
    def _ejemplo(k, calle, nombre):
        _ls = sorted((a["length"], a["demanda"]) for *_, a in REDES[k]["G"].edges(data=True) if a["name"] == calle)
        return (f"| {nombre} | {len(_ls)} | {_ls[0][0]:.1f} m | {_ls[0][1]:.1f} hab. | {_ls[-1][0]:.1f} m | {_ls[-1][1]:.1f} hab. "
                f"| {sum(x for x, _ in _ls):.0f} m | {sum(y for _, y in _ls):.0f} hab. |")

    _rho = POBLACION["seul"] / (1000 * REDES["seul"]["km_con_demanda"])
    # dos tramos con nombre, de longitud parecida (a lo más 1 m de diferencia) y demandas muy distintas
    _cs = [a for *_, a in REDES["xalapa"]["G"].edges(data=True) if a["demanda"] > 5 and a["name"] and a["tipo"] == "calle"]
    _a, _b = max(((a, b) for a in _cs for b in _cs if abs(a["length"] - b["length"]) <= 1 and a["length"] > 60 and a["name"] != b["name"]),
                 key=lambda t: t[1]["demanda"] / t[0]["demanda"])
    _par = " y ".join(f"{x['name']} ($w = {x['length']:.0f}$ m, $h = {x['demanda']:.0f}$)" for x in (_a, _b))
    mo.vstack(
        [
            mo.md("## Tramo y calle; longitud $w(e)$ y habitantes $h(e)$"),
            enunciado("definicion", r"""
                **Tramo** = arista $e = uv$: la parte de una calle entre dos vértices consecutivos. **Calle** = vía con nombre
                en el mapa; la forman **uno o más tramos**. El modelo trabaja con tramos: tanto $w$ como $h$ se definen en cada tramo.
                """, 0.8),
            enunciado("sencillo",
                r"""
                | | $w(e)$: longitud | $h(e)$: demanda |
                |---|---|---|
                | **Qué mide** | Cuánto mide el tramo, en metros | Cuántos habitantes se estima que viven en el tramo |
                | **Origen** | Coordenadas de OpenStreetMap | Censo 2020: manzanas (Lomas Verdes) o total del barrio (Songjeong-dong) |
                | **Cálculo** | Suma de distancias entre puntos consecutivos del tramo | Lomas Verdes: cada manzana reparte su población entre los tramos que la rodean. Songjeong-dong: reparto uniforme por metro |
                | **Uso** | Longitud de las rutas y caminatas | Qué tramos requieren recolección y cuántas personas atiende cada punto |
                """,
                0.72,
            ),
            enunciado("sencillo",
                "| Ejemplo de calle | Tramos | $w$ del menor | $h$ del menor | $w$ del mayor | $h$ del mayor | Suma de $w$ | Suma de $h$ |\n"
                "|---|---|---|---|---|---|---|---|\n"
                + _ejemplo("seul", "송정길", "송정길 (Songjeong-gil), Songjeong-dong") + "\n"
                + _ejemplo("xalapa", "Circuito Loma Alta", "Circuito Loma Alta, Lomas Verdes"),
                0.72,
            ),
            enunciado("observacion", rf"""
                **No son lo mismo.** En Lomas Verdes, dos tramos de casi la misma longitud tienen demandas distintas: {_par}. En Songjeong-dong
                no se usó población por manzana; ahí $h$ es proporcional a $w$ **por el supuesto de reparto uniforme** ({100 * _rho:.0f} hab. por cada 100 m).
                """, 0.8),
        ],
        gap=0.4,
    )
    return


@app.cell(hide_code=True)
def _(
    ACCESO,
    CARTERO,
    DATOS,
    POBLACION,
    REDES,
    Z_VACIA,
    enunciado,
    figura_mapa,
    mo,
):
    _ac, _w = ACCESO["xalapa"], REDES["xalapa"]
    _con = sum(a["length"] for *_, a in _w["G"].edges(data=True) if a["tipo"] == "conexion") / 1000
    mo.vstack(
        [
            mo.md("## Andadores: la red de las personas y la red del camión"),
            mo.hstack(
                [
                    mo.vstack([
                        enunciado("definicion", r"""
                            **$G$**: todos los tramos; por ella **caminan** los habitantes. **$G_c \subseteq G$**: los tramos por los que **pasa el camión**.
                            Los andadores (verde en el mapa) están en $G$, pero no en $G_c$.
                            """, 0.78),
                        enunciado("sencillo", f"""
                            * **Lomas Verdes:** {_ac['tramos']} tramos peatonales ({_ac['km']:.1f} km), con {_ac['hab']:,.0f} habitantes
                              ({100 * _ac['hab'] / POBLACION['xalapa']:.0f} %). OSM los etiqueta como calle residencial: se identificaron por su nombre.
                              En **Songjeong-dong** ninguno cumple el criterio.
                            * **Puerta a puerta,** sus habitantes caminan hasta el vértice más cercano por el que pasa el camión:
                              {_ac['media']:.0f} m en promedio, {_ac['maxima']:.0f} m como máximo (desde la mitad del tramo).
                            * **Puntos:** solo en vértices de $G_c$. Las personas caminan por $G$.
                            """, 0.78),
                        enunciado("observacion", f"""
                            **Un solo problema.** Sin los andadores, la parte sureste (Antorcha Popular) queda separada. Se incluyen en $G_c$ las calles
                            de fuera que la unen: {_con:.2f} km con $h(e) = 0$, por Avenida Yanga y Boulevard Fuente de Tláloc. Como son puentes
                            de $G_c$, el camión las recorre al menos dos veces. La ruta es **una**: {CARTERO['xalapa']['km_total']:.1f} km.
                            """, 0.78),
                    ], gap=0.4),
                    figura_mapa(DATOS["xalapa"], _w, Z_VACIA, alto=470, ancho=560),
                ],
                widths=[1.1, 1], gap=1, align="start",
            ),
        ],
        gap=0.4,
    )
    return


@app.cell(hide_code=True)
def _(
    ACCESO,
    DATOS,
    DIR_INEGI,
    ESTACIONES_M,
    ESTRUCTURA,
    FUENTES,
    POBLACION,
    PROPUESTA,
    REDES,
    compacto,
    enlace,
    gpd,
    mo,
    np,
):
    _s, _x = DATOS["seul"], DATOS["xalapa"]
    _es, _ex = ESTRUCTURA["seul"], ESTRUCTURA["xalapa"]
    _snap = np.asarray(ESTACIONES_M["snap"])[ESTACIONES_M["activas"]] if ESTACIONES_M["activas"] else np.array([0.0])
    _lim_seul = ("polígono del límite administrativo de Songjeong-dong registrado en OpenStreetMap"
                 if "límite administrativo" in _s["fuente_ventana"] else _s["fuente_ventana"])
    _R = PROPUESTA["seul"]["radio"]
    _hs = {_k: [a["demanda"] for *_, a in REDES[_k]["G"].edges(data=True)] for _k in REDES}
    _hm = {_k: POBLACION[_k] / sum(h > 0 for h in _hs[_k]) for _k in _hs}
    _cx = sum(a["length"] for *_, a in REDES["xalapa"]["G"].edges(data=True) if a["tipo"] == "conexion") / 1000
    _h0 = {_k: sum(a["demanda"] == 0 and a["tipo"] != "conexion" for *_, a in REDES[_k]["G"].edges(data=True)) for _k in REDES}
    _nag = len(gpd.read_file(DIR_INEGI / "lomas_verdes_ageb.geojson"))
    _nmz = len(gpd.read_file(DIR_INEGI / "lomas_verdes_manzanas.geojson"))
    _e = 0.76

    _tabs = {
        "1 · Área de estudio": compacto(
            f"""
            Cada barrio se delimita con su **contorno oficial**; las áreas son parecidas, así que las gráficas son comparables.

            | Dato | Cómo se obtiene | Songjeong-dong | Lomas Verdes |
            |---|---|---|---|
            | Contorno | Songjeong-dong: {_lim_seul}. Lomas Verdes: unión de las {_nag} AGEB de la localidad (INEGI: {enlace("AGEB descargadas", FUENTES["inegi_ageb"])}, {enlace("documentación del servicio", FUENTES["inegi_ws"])}) | límite del dong | límite de la localidad |
            | Área $A$ | Área del polígono, medida en metros (coordenadas UTM) | {_s['area_km2']:.2f} km² | {_x['area_km2']:.2f} km² |
            | Población $N$ | La que corresponde a ese mismo contorno (Censo 2020) | {POBLACION['seul']:,} | {POBLACION['xalapa']:,} |
            """, _e),
        "2 · Tramos: w(e)": compacto(
            f"""
            OpenStreetMap guarda **coordenadas**, no distancias. La biblioteca `osmnx` descarga las vías que OSM clasifica como
            transitables en automóvil y calcula las longitudes. El código está en la diapositiva siguiente.

            | Dato | Cómo se obtiene | Songjeong-dong | Lomas Verdes |
            |---|---|---|---|
            | Vértices $V$ | Puntos de la red donde se cruzan vías o donde una vía termina, dentro del área (con 25 m de margen). **No representan casas** | {_es['Vértices |V|']} | {_ex['Vértices |V|']} |
            | Aristas $E$ | **Tramos**: partes de calle entre dos vértices consecutivos | {_es['Aristas |E|']} | {_ex['Aristas |E|']} |
            | Longitud $w(e)$ | **Metros** del tramo $e$: suma de las distancias entre los puntos consecutivos que lo dibujan en OSM | media {_es['Longitud media de tramo (m)']:.0f} m | media {_ex['Longitud media de tramo (m)']:.0f} m |
            | Longitud total | $\\sum_{{e \\in E}} w(e)$ | {_es['Km de red vial (suma de w)']:.2f} km | {_ex['Km de red vial (suma de w)']:.2f} km |
            | Andadores | Tramos sin paso de camión: nombre «Andador…», etiqueta `ladder` (escalera) o sin acceso por calle | {ACCESO['seul']['tramos']} | {ACCESO['xalapa']['tramos']} ({ACCESO['xalapa']['km']:.2f} km) |
            | Conexión exterior | Calles fuera del área que unen las partes de $G_c$; $h(e) = 0$ | no hace falta | {_cx:.2f} km |
            """, _e),
        "3 · Habitantes: h(e)": compacto(
            f"""
            OpenStreetMap **no tiene habitantes ni el número de casas**: registra {len(_s['edificios'])} edificios en Songjeong-dong y
            {len(_x['edificios'])} en Lomas Verdes. Por eso se usa el Censo 2020.

            | Dato | Cómo se obtiene | Songjeong-dong | Lomas Verdes |
            |---|---|---|---|
            | Población $N$ | {enlace("KOSTAT", FUENTES["pob_seongdong"])} (dong) e INEGI ({enlace("manzanas descargadas", FUENTES["inegi_mza"])}; su suma) | {POBLACION['seul']:,} | {POBLACION['xalapa']:,} |
            | Nivel de detalle | Unidad más pequeña con población que se usó | el barrio completo | {_nmz} manzanas |
            | Demanda $h(e)$ | Songjeong-dong: $h(e) = N \\, w(e) / w(E_h)$. Lomas Verdes: puntos cada 2 m del contorno de la manzana, asignados al tramo más cercano (a 20 m o menos) | media {_hm['seul']:.0f} hab. | media {_hm['xalapa']:.0f} hab. |
            | Tramos con $h(e) = 0$ | Songjeong-dong: vías rápidas (`motorway`, `trunk`). Lomas Verdes: sin manzana habitada al lado; además, por supuesto del estudio, enlaces y avenidas Arco Sur y Yanga, que rodean la localidad | {_h0['seul']} | {_h0['xalapa']} |
            """, _e),
        "4 · Puntos de recolección": compacto(
            f"""
            | Puntos | Cómo se obtienen | Songjeong-dong | Lomas Verdes |
            |---|---|---|---|
            | Estaciones de reciclables | Coordenadas oficiales ({enlace("data.go.kr", FUENTES["estaciones"])}). Cada una se asigna al **vértice más cercano en línea recta** | {len(_snap)} en operación; a {_snap.mean():.0f} m en promedio de su vértice (máx. {_snap.max():.0f} m) | no existen |
            | Esquinas propuestas | Se eligen **entre los vértices con paso de camión**, con un **algoritmo voraz** (cada vez, el que cubre más tramos pendientes), hasta que cada tramo con demanda tenga uno a distancia máxima $R$ **desde la mitad del tramo**, a pie. Si ninguno está a esa distancia, el más cercano con paso de camión. Problema de **cobertura** | {len(PROPUESTA['seul']['nodos'])} | {len(PROPUESTA['xalapa']['nodos'])} |
            | Distancia máxima $R$ | **No es un dato**: es un parámetro del estudio, igual en ambos barrios. Se explica en «¿Qué es R?» y su valor inicial se justifica en «Elección de R» | {_R} m | {_R} m |
            """, _e),
        "5 · Vértices impares y rutas": compacto(
            f"""
            * **Grado** de un vértice: número de aristas de $G_c$ con demanda que inciden en él.
            * **Para qué se cuentan los vértices de grado impar.** El camión que recoge puerta a puerta debe recorrer todas las
              aristas con demanda. Por el teorema de Euler, existe un **tour de Euler** (paseo cerrado que contiene todas las
              aristas) solo si todos los grados son pares. Hay **{_es['Vértices de grado impar (tramos con demanda)']} vértices
              de grado impar en Songjeong-dong** y **{_ex['Vértices de grado impar (tramos con demanda)']} en Lomas Verdes**: en ambos casos es
              necesario repetir aristas (**problema del cartero chino**).
            * **Ruta puerta a puerta:** se emparejan los vértices impares y se duplican sus caminos; en Lomas Verdes se unen además las
              componentes que quedan. La gráfica **aumentada** tiene todos sus grados pares, y la ruta es un tour de Euler de ella.
            * **Ruta por puntos:** ciclo que visita todos los puntos, construido a partir de un **árbol de expansión mínima**
              y mejorado localmente. El teorema 4 acota su longitud.
            """, _e),
    }
    mo.vstack(
        [
            mo.md("## Metodología: de dónde sale cada número"),
            mo.ui.tabs(_tabs),
        ],
        gap=0.4,
    )


@app.cell(hide_code=True)
def _(DATOS, FUENTES, POBLACION, REDES, enlace, enunciado, go, gpd, mo, np):
    def _doc(f):
        return enlace(f"osmnx.{f}", f"{FUENTES['osmnx']}#osmnx.{f}")

    # Ejemplo: se repite el cálculo de w(e) con las coordenadas de un tramo de Lomas Verdes
    # (el de 4 puntos, con nombre, cuyos segmentos sean todos más largos)
    _a = max((a for a in DATOS["xalapa"]["aristas"] if a["name"] and a["tipo"] == "calle" and len(a["coords"]) == 4 and a["length"] < 200),
             key=lambda a: np.linalg.norm(np.diff(a["coords"], axis=0), axis=1).min())
    _p = gpd.GeoSeries(gpd.points_from_xy(*_a["coords"].T), crs=DATOS["xalapa"]["crs"]).to_crs("EPSG:4326")
    _la, _lo = np.radians(_p.y.to_numpy()), np.radians(_p.x.to_numpy())
    _hv = np.sin(np.diff(_la) / 2) ** 2 + np.cos(_la[:-1]) * np.cos(_la[1:]) * np.sin(np.diff(_lo) / 2) ** 2
    _d = 2 * 6_371_009 * np.arcsin(np.sqrt(_hv))
    _s, _x = DATOS["seul"]["conteos"], DATOS["xalapa"]["conteos"]

    def _lienzo(fig, alto):
        fig.update_layout(height=alto, margin=dict(l=5, r=5, t=5, b=5), plot_bgcolor="white", showlegend=False,
                          xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor="x"))
        return fig

    _c = _a["coords"]
    _med = (_c[:-1] + _c[1:]) / 2
    _fig_tramo = go.Figure(go.Scatter(x=_c[:, 0], y=_c[:, 1], mode="lines+markers+text", line=dict(color="#3969ac", width=4),
                                      marker=dict(size=13, color="#1f3b63"), text=[f"<b>{q + 1}</b>" for q in range(len(_c))],
                                      textposition="top center", textfont=dict(size=16), hoverinfo="skip"))
    _fig_tramo.add_trace(go.Scatter(x=_med[:, 0], y=_med[:, 1], mode="text", text=[f"{q:.1f} m" for q in _d],
                                    textposition="bottom right", textfont=dict(size=15, color="#b15928"), hoverinfo="skip"))
    _fig_tramo = _lienzo(_fig_tramo, 215)
    _fig_tramo.update_xaxes(range=[_c[:, 0].min() - 25, _c[:, 0].max() + 35])
    _fig_tramo.update_yaxes(range=[_c[:, 1].min() - 8, _c[:, 1].max() + 14])

    # Ejemplo de reparto: manzana con 4 tramos con nombre, con el mayor aporte a un tramo que recibe de dos manzanas
    _ar, _rp = DATOS["xalapa"]["aristas"], DATOS["xalapa"]["reparto"]
    _reciben = {}
    for _q in _rp:
        for _t in np.unique(_q["tramo"]):
            _reciben.setdefault(int(_t), []).append(_q["pob"] * float((_q["tramo"] == _t).mean()))
    _m, _ia = max(((q, int(t)) for q in _rp for t in np.unique(q["tramo"])
                   if len(np.unique(q["tramo"])) == 4 and all(_ar[z]["name"] for z in np.unique(q["tramo"]))
                   and len(_reciben[int(t)]) == 2 and min(_reciben[int(t)]) > 5),
                  key=lambda z: min(_reciben[z[1]]))
    _sumandos = " + ".join(f"{v:.1f}" for v in sorted(_reciben[_ia], key=lambda v: abs(v - _m["pob"] * float((_m["tramo"] == _ia).mean()))))
    _ids, _cs = np.unique(_m["tramo"], return_counts=True)
    _cuenta = sorted(((int(t), int(n)) for t, n in zip(_ids, _cs)), key=lambda t: -t[1])

    def _nom(t):
        _rep = [q for q, _ in _cuenta if _ar[q]["name"] == _ar[t]["name"]]
        _n = _ar[t]["name"] or "sin nombre"
        return _n if len(_rep) < 2 else f"{_n} ({'abcdefgh'[_rep.index(t)]})"

    _col = ["#3969ac", "#b15928", "#2e9e6b", "#6a3d9a", "#d62728", "#e6a700", "#17a2b8", "#7f7f7f"]
    _fig_manzana = go.Figure(go.Scatter(x=_m["borde"][:, 0], y=_m["borde"][:, 1], mode="lines", fill="toself", fillcolor="#eef2f7",
                                        line=dict(color="#9aa7b4", width=1), hoverinfo="skip"))
    for _q, (_t, _n) in enumerate(_cuenta):
        _g, _pt = _ar[_t]["coords"], _m["puntos"][_m["tramo"] == _t]
        _fig_manzana.add_trace(go.Scatter(x=_g[:, 0], y=_g[:, 1], mode="lines", line=dict(color=_col[_q % 8], width=5),
                                          hovertext=_nom(_t), hoverinfo="text"))
        _fig_manzana.add_trace(go.Scatter(x=_pt[:, 0], y=_pt[:, 1], mode="markers", marker=dict(color=_col[_q % 8], size=5),
                                          hovertext=_nom(_t), hoverinfo="text"))
    _fig_manzana = _lienzo(_fig_manzana, 220)
    _Ls = 1000 * REDES["seul"]["km_con_demanda"]

    _tabs = {
        "1 · Descarga": mo.vstack([
            enunciado("sencillo",
                f"""
                OSM describe cada vía como una lista ordenada de {enlace("nodos", FUENTES["osm_elementos"])} (latitud y longitud) con
                etiquetas: `highway` (tipo) y `name` (nombre). `osmnx` {DATOS['xalapa']['osmnx']} las pide al servidor Overpass
                (consultas: {DATOS['seul']['consulta']} y {DATOS['xalapa']['consulta']}) y el resultado se guarda en `datos/osm/`.
                """, 0.78),
            mo.md("""
```python
# función _descargar
G = ox.graph_from_point(centro, dist=alcance + margen, network_type="drive", simplify=True)
# función _guardar
ox.save_graphml(crudo["G"], filepath=carpeta / "red_vial.graphml")
```
"""),
            enunciado("sencillo",
                f"""
                * `network_type="drive"`: solo vías que OSM clasifica como transitables en automóvil ({_doc("graph.graph_from_point")}).
                * `simplify=True`: los nodos que solo dan forma a la vía dejan de ser vértices; sus segmentos se unen en **un tramo** y
                  sus longitudes se **suman** ({_doc("simplification.simplify_graph")}).
                """, 0.78),
        ], gap=0.3),
        "2 · Longitud w(e)": mo.vstack([
            enunciado("sencillo",
                f"""
                **Qué se quiere:** cuántos metros mide cada tramo. **Qué da OSM:** no la longitud, sino los puntos por los que pasa la calle
                (latitud y longitud). Un tramo es una línea quebrada: **su longitud es la suma de sus segmentos**.
                """, 0.72),
            mo.hstack(
                [
                    _fig_tramo,
                    enunciado("sencillo", "\n".join([
                        f"**Ejemplo:** un tramo de {_a['name']} (Lomas Verdes), con {len(_p)} puntos.\n",
                        "| Punto | Latitud | Longitud | Metros al siguiente |", "|---|---|---|---|",
                        *[f"| {q + 1} | {y:.5f} | {x:.5f} | {f'{_d[q]:.1f}' if q < len(_d) else '—'} |" for q, (x, y) in enumerate(zip(_p.x, _p.y))],
                        f"| | | **$w(e)$ = suma** | **{_d.sum():.1f} m** |",
                    ]), 0.7),
                ],
                widths=[1, 1.5], gap=1, align="center",
            ),
            enunciado("sencillo",
                f"""
                1. Al descargar, `osmnx` mide cada segmento con las coordenadas de sus extremos ({_doc("distance.add_edge_lengths")}).
                2. Suma los segmentos de cada tramo y guarda el resultado con el nombre `length`.
                3. El cuaderno **solo lee** ese valor: es $w(e)$. La tabla repite la cuenta y coincide con lo guardado ({_a['length']:.1f} m).
                """, 0.7),
            mo.md("""
```python
# osmnx guarda los metros de cada segmento (pasos 1 y 2)
nx.set_edge_attributes(G, values=dict(zip(uvk, dists, strict=True)), name="length")
# este cuaderno los lee (paso 3)
length=float(d.get("length", 0.0))
```
"""),
        ], gap=0.1),
        "3 · Recorte al área": mo.vstack([
            enunciado("sencillo",
                f"""
                La descarga es un cuadrado más grande que el barrio. Estos pasos dejan solo lo que corresponde al modelo:

                | Paso | Qué se hace | Por qué | Songjeong-dong | Lomas Verdes |
                |---|---|---|---|---|
                | 1 | Contar lo descargado | Punto de partida | {_s['descargados']:,} vértices | {_x['descargados']:,} vértices |
                | 2 | Pasar las coordenadas a metros y conservar los vértices dentro del contorno, con 25 m de margen | El margen evita perder esquinas del borde; $w(e)$ no cambia | {_s['dentro']} | {_x['dentro']} |
                | 3 | Conservar los tramos entre esos vértices y quitar vértices sin tramos | No aportan a ninguna ruta | {_s['vertices']} | {_x['vertices']} |
                | 4 | Clasificar cada tramo | El camión no pasa por andadores | {_s['calle']} de calle, {_s['peatonal']} peatonales | {_x['calle']} de calle, {_x['peatonal']} peatonales |
                | 5 | Si las calles quedan en partes, añadir el camino más corto por fuera que las une | Una sola red para el camión | no hace falta | {_x['conexion']} tramos exteriores |
                """, 0.72),
            mo.md("""
```python
G = ox.project_graph(crudo["G"], to_crs=crs)                            # paso 2: metros
ok = shapely.contains_xy(ventana.buffer(25), P[:, 0], P[:, 1])          # paso 2: ¿está dentro?
H = Gu.subgraph([n for n, k in zip(ids, ok) if k]).copy()               # paso 3
H.remove_nodes_from([n for n in list(H.nodes) if H.degree(n) == 0])     # paso 3
tipo, conexion = _tipos(Gu, H)                                          # pasos 4 y 5
```
"""),
        ], gap=0.1),
        "4 · Habitantes h(e)": mo.vstack([
            enunciado("sencillo",
                f"""
                **Qué se quiere:** cuántos habitantes viven en cada tramo. **OSM no lo tiene**; INEGI da los habitantes de cada **manzana**. Cada manzana
                reparte los suyos entre los tramos que la rodean, según cuánto de su contorno da a cada uno. (Songjeong-dong: sin manzanas; reparto
                uniforme, {POBLACION['seul']:,} hab. ÷ {_Ls:,.0f} m = {POBLACION['seul'] / _Ls:.2f} hab. por metro.)
                """, 0.72),
            mo.hstack(
                [
                    _fig_manzana,
                    enunciado("sencillo", "\n".join([
                        f"**Ejemplo:** la manzana {_m['clave'][-3:]} tiene **{_m['pob']:.0f} habitantes** y {len(_m['tramo'])} puntos en su contorno.\n",
                        "| Tramo | Puntos | Habitantes que le tocan |", "|---|---|---|",
                        *[f"| {_nom(t)} | {n} | {_m['pob']:.0f} × {n} ÷ {len(_m['tramo'])} = {_m['pob'] * n / len(_m['tramo']):.1f} |" for t, n in _cuenta],
                        "",
                        f"{_nom(_ia)} recibe también de otra manzana: {_sumandos} = **{_ar[_ia]['h']:.1f}**. Eso es su $h(e)$.",
                    ]), 0.72),
                ],
                widths=[1, 1.6], gap=1, align="center",
            ),
            mo.md("""
```python
pts = [borde.interpolate((q + 0.5) / n, normalized=True) for q in range(n)]  # puntos del contorno, uno cada 2 m
cerca = arbol.nearest(pts)                                                   # tramo más cercano a cada punto
ok = d <= max(alcance, d.min())                                              # solo si está a 20 m o menos
np.add.at(h, [sirve[j] for j in cerca[ok]], pob / ok.sum())                  # cada punto aporta la misma fracción
```
"""),
        ], gap=0.1),
        "5 · Distancia entre vértices": mo.vstack([
            enunciado("sencillo",
                r"""
                $\mathrm{dist}_G(u,v)$ es el menor peso $w$ de un camino de $u$ a $v$ en $G$ (algoritmo de Dijkstra), no la línea recta: lo que camina
                una persona. $\mathrm{dist}_{G_c}(u,v)$ es lo mismo en $G_c$: lo que recorre el camión.
                """, 0.78),
            mo.md("""
```python
# función distancias
return {f: nx.single_source_dijkstra_path_length(S, f, cutoff=cutoff, weight="length") for f in set(fuentes)}
```
"""),
            enunciado("sencillo",
                """
                `S` es $G$ (o $G_c$, si se trata del camión) con un solo tramo, el más corto, entre cada par de vértices: un camino mínimo nunca usa el más largo.
                """, 0.78),
        ], gap=0.3),
    }
    mo.vstack([mo.md("## De OpenStreetMap a la gráfica: el código"), mo.ui.tabs(_tabs)], gap=0.4)
    return


@app.cell(hide_code=True)
def _(
    CARTERO,
    ESTACIONES,
    ESTRUCTURA,
    FUENTES,
    KR,
    POBLACION,
    REGLAS_SEUL,
    compacto,
    enlace,
    pl,
):
    _e, _c, _g = ESTRUCTURA["seul"], CARTERO["seul"], REGLAS_SEUL
    _basura = (
        f"{_g['basura_dias']}, de {_g['basura_inicio']} a {_g['basura_fin']} h ({_g['zona']}); sin recolección: {_g['sin_recoleccion']}"
        if _g else "días y horarios fijos por zona"
    )
    compacto(
        f"""
        ## {KR} Songjeong-dong (Seúl): dos sistemas en el mismo barrio

        * **Residuos generales, puerta a puerta.** Bolsa de pago frente al domicilio: {_basura}.
          Fuente: {enlace("reglas de Seongdong", FUENTES["reglas_localdata"])}, {enlace("estándar nacional", FUENTES["reglas_datagokr"])}.
        * **Reciclables, puntos fijos.** {ESTACIONES.height} estaciones oficiales, de las cuales
          {ESTACIONES.filter(pl.col('estado') == 'en operación').height} se encuentran en operación.
          Fuente: {enlace("data.go.kr n.º 15089646", FUENTES["estaciones"])}, {enlace("sitio del distrito", FUENTES["estaciones_sd"])}.
        * **Población:** {POBLACION['seul']:,} habitantes (censo 2020, {enlace("KOSTAT", FUENTES["pob_seongdong"])}).

        | Indicador | Valor |
        |---|---|
        | Vértices / aristas | {_e['Vértices |V|']} / {_e['Aristas |E|']} |
        | Longitud total de los tramos, $\\sum w(e)$ | {_e['Km de red vial (suma de w)']:.2f} km |
        | Habitantes por km de tramos con demanda | {_e['Habitantes por km de tramos con demanda']:,.0f} |
        | Vértices de grado 1 (calles cerradas) | {_e['Callejones sin salida (grado 1)']} |
        | Puerta a puerta: km con demanda + km sin servicio | {_c['km_requeridos']:.1f} + {_c['km_repetidos']:.1f} |
        """
    )


@app.cell(hide_code=True)
def _(
    CARTERO,
    DATOS,
    KR,
    REDES,
    Z_SEUL,
    disposicion,
    enunciado,
    figura_grafo,
    figura_mapa,
    mo,
    separacion,
):
    _n = len(Z_SEUL["marcados"]["nodos"])
    mo.vstack(
        [
            mo.md(f"### {KR} Songjeong-dong: gráfica ponderada sobre el mapa y en vista abstracta"),
            mo.hstack([disposicion, separacion], justify="start", gap=1.5, wrap=True),
            mo.hstack(
                [
                    figura_mapa(DATOS["seul"], REDES["seul"], Z_SEUL, alto=500),
                    figura_grafo(REDES["seul"], Z_SEUL, "Songjeong-dong: aristas con demanda, vértices impares y estaciones",
                                 alto=500, metodo_disp=disposicion.value, factor=separacion.value),
                ],
                widths="equal", gap=1, align="start",
            ),
            enunciado(
                "sencillo",
                f"**Lectura.** Grosor: habitantes $h(e)$. Rojo: los **{_n} vértices de grado impar**, donde el camión debe repetir algún tramo "
                f"({CARTERO['seul']['km_repetidos']:.1f} km repetidos en puerta a puerta). Morado: estaciones de reciclables en operación; gris: suspendidas. "
                "Pasa el cursor sobre un tramo o un vértice para ver sus datos.",
                0.74,
            ),
        ],
        gap=0.3,
    )


@app.cell(hide_code=True)
def _(ACCESO, CARTERO, ESTRUCTURA, FUENTES, MX, POBLACION, compacto, enlace):
    _e, _c = ESTRUCTURA["xalapa"], CARTERO["xalapa"]
    _ac = ACCESO["xalapa"]
    compacto(
        f"""
        ## {MX} Lomas Verdes (Xalapa): puerta a puerta «al toque de campana»

        * **Sistema.** El camión recorre las calles y los habitantes entregan la bolsa frente a su domicilio al escuchar
          la campana; el Ayuntamiento solicita depositar los residuos únicamente al paso del camión.
          Fuente: {enlace("Ayuntamiento de Xalapa", FUENTES["xalapa_ayto"])}, {enlace("campaña municipal", FUENTES["xalapa_campana"])}.
        * **Modelo.** Puerta a puerta: la demanda se ubica en las aristas; en los {_ac['tramos']} andadores no entra el camión.
          No existen puntos fijos ni rutas publicadas.
        * **Población:** {POBLACION['xalapa']:,} habitantes (Censo 2020, {enlace("INEGI, ITER", FUENTES["inegi_iter"])};
          {enlace("ficha de la localidad", FUENTES["pob_lomas"])}). El contorno y la población
          corresponden a la misma localidad.

        | Indicador | Valor |
        |---|---|
        | Vértices / aristas | {_e['Vértices |V|']} / {_e['Aristas |E|']} |
        | Longitud total de los tramos, $\\sum w(e)$ | {_e['Km de red vial (suma de w)']:.2f} km |
        | Habitantes por km de tramos con demanda | {_e['Habitantes por km de tramos con demanda']:,.0f} |
        | Vértices de grado 1 (calles cerradas) | {_e['Callejones sin salida (grado 1)']} |
        | Puerta a puerta: km con demanda + km sin servicio | {_c['km_requeridos']:.1f} + {_c['km_repetidos']:.1f} |
        """
    )


@app.cell(hide_code=True)
def _(
    CARTERO,
    DATOS,
    MX,
    REDES,
    Z_XAL,
    disposicion,
    enunciado,
    figura_grafo,
    figura_mapa,
    mo,
    separacion,
):
    _n = len(Z_XAL["marcados"]["nodos"])
    mo.vstack(
        [
            mo.md(f"### {MX} Lomas Verdes: gráfica ponderada sobre el mapa y en vista abstracta"),
            mo.hstack([disposicion, separacion], justify="start", gap=1.5, wrap=True),
            mo.hstack(
                [
                    figura_mapa(DATOS["xalapa"], REDES["xalapa"], Z_XAL, alto=500),
                    figura_grafo(REDES["xalapa"], Z_XAL, "Lomas Verdes: aristas con demanda y vértices impares",
                                 alto=500, metodo_disp=disposicion.value, factor=separacion.value),
                ],
                widths="equal", gap=1, align="start",
            ),
            enunciado(
                "sencillo",
                f"**Lectura.** Grosor: habitantes $h(e)$. Rojo: los **{_n} vértices de grado impar**, donde el camión debe repetir algún tramo. Verde: "
                f"andadores, por donde no pasa. Sin ellos, la red del camión queda en 2 componentes que hay que unir: en total, {CARTERO['xalapa']['km_repetidos']:.1f} km sin servicio. "
                "Pasa el cursor sobre un tramo o un vértice para ver sus datos.",
                0.74,
            ),
        ],
        gap=0.3,
    )


@app.cell(hide_code=True)
def _(
    CARTERO,
    ESTRUCTURA,
    FUENTES,
    REDES,
    enlace,
    enunciado,
    figura_grados,
    mo,
    pl,
):
    _s, _x = ESTRUCTURA["seul"], ESTRUCTURA["xalapa"]
    _t = pl.DataFrame({
        "Indicador": list(_s),
        "Songjeong-dong": [str(v) for v in _s.values()],
        "Lomas Verdes": [str(v) for v in _x.values()],
    })
    _rep = {k: 100 * c["km_repetidos"] / max(c["km_requeridos"], 1e-9) for k, c in CARTERO.items()}
    mo.vstack(
        [
            mo.md("## Estructura de las redes"),
            enunciado("sencillo",
                f"""
                * **Teorema 1 (Euler, 1736; Hierholzer, 1873).** Una gráfica conexa tiene un **tour de Euler** (recorrido cerrado que usa cada
                  arista exactamente una vez) si y solo si todos sus vértices tienen grado par ({enlace("Harju", FUENTES["harju"])}, teo. 3.1, p. 29).
                * $G_h$ son las aristas de $G_c$ con $h(e) > 0$: las que el camión debe atender. Sus **vértices de grado impar** obligan a repetir
                  aristas; cada repetición se representa con una **arista paralela** y resulta la *gráfica aumentada* $G^*$.
                * Un **árbol** con $|V|$ vértices tiene exactamente $|V| - 1$ aristas. Cada arista de más crea un ciclo
                  (una «vuelta a la manzana»). En un árbol, cada hoja (grado 1) es un vértice impar.
                * En el recorrido puerta a puerta, los km sin servicio equivalen al **{_rep['seul']:.0f} %** de la longitud
                  que se atiende en Songjeong-dong y al **{_rep['xalapa']:.0f} %** en Lomas Verdes.
                """,
                0.74,
            ),
            mo.hstack(
                [mo.ui.table(_t, selection=None, pagination=False),
                 figura_grados(REDES, {"seul": "Songjeong-dong (Seúl)", "xalapa": "Lomas Verdes (Xalapa)"})],
                widths=[1.1, 1],
            ),
        ],
        gap=0.4,
    )


@app.cell(hide_code=True)
def _(CARTERO, FUENTES, KR, MX, PROPUESTA, enlace, enunciado, mo):
    _rx = PROPUESTA["xalapa"]["ruta"]
    _flor = enlace("Edmonds, 1965", FUENTES["flor"])
    mo.vstack(
        [
            mo.md("## Qué se explora y qué se propone"),
            enunciado("sencillo", f"""
                | Pregunta | Qué se hace | Resultado | Alcance |
                |---|---|---|---|
                | **Propuesta 1** {KR}: ¿cómo recorrer todos los tramos repitiendo poco? (cartero chino) | Dijkstra + emparejamiento de vértices impares (**algoritmo de la flor**, {_flor}) + tour de Euler | {CARTERO['seul']['km_total']:.1f} km | Mínima en el modelo (teorema 2) |
                | **Propuesta 1** {MX}: lo mismo, con la red del camión en {CARTERO['xalapa']['componentes']} componentes conexas | Lo mismo y, además, las componentes que quedan se unen con un **árbol de expansión mínima**, de ida y vuelta | {CARTERO['xalapa']['km_total']:.1f} km | Empírica |
                | **Propuesta 2**: ¿dónde poner los puntos, dado $R$? | **Algoritmo voraz**: se elige cada vez la esquina que cubre más tramos pendientes | {len(PROPUESTA['seul']['nodos'])} y {len(PROPUESTA['xalapa']['nodos'])} puntos | Empírica |
                | **Propuesta 2**: ¿en qué orden visitarlos? (agente viajero) | Árbol de expansión mínima + preorden + 2-opt | {PROPUESTA['seul']['ruta']['km']:.1f} y {_rx['km']:.1f} km | Empírica, a lo más $2\\,w(T)$ (teorema 4) |
                """, 0.78),
            enunciado("observacion", r"""
                **¿Qué papel tiene $R$?** Es un parámetro que se explora: para **cada** $R$ se recalculan los puntos y su ruta, y se
                observa cómo cambian. La ruta puerta a puerta no depende de $R$.
                """, 0.8),
            enunciado("sencillo", r"""
                **Empírica** significa obtenida por cómputo con estos datos. Aquí no se demuestra que sea la mejor posible; se propone como alternativa
                y se compara entre barrios.
                """, 0.8),
        ],
        gap=0.4,
    )
    return


@app.cell(hide_code=True)
def _(CARTERO, FUENTES, enlace, enunciado, mo):
    _ejemplo = mo.Html(
        """
<svg viewBox="0 0 520 190" width="100%" style="max-width:400px" role="img" aria-label="Ejemplo: gráfica con dos vértices impares y su gráfica aumentada">
  <g fill="none" stroke="#3969ac" stroke-width="3">
    <path d="M40 40H200V150H40Z"/><path d="M40 40L200 150"/>
    <path d="M320 40H480V150H320Z"/><path d="M320 40L480 150"/>
  </g>
  <path d="M320 40Q420 60 480 150" fill="none" stroke="#d62728" stroke-width="3" stroke-dasharray="7 5"/>
  <g stroke="#24303d" stroke-width="2">
    <circle cx="40" cy="40" r="8" fill="#d62728"/><circle cx="200" cy="40" r="8" fill="#fff"/>
    <circle cx="200" cy="150" r="8" fill="#d62728"/><circle cx="40" cy="150" r="8" fill="#fff"/>
    <circle cx="320" cy="40" r="8" fill="#fff"/><circle cx="480" cy="40" r="8" fill="#fff"/>
    <circle cx="480" cy="150" r="8" fill="#fff"/><circle cx="320" cy="150" r="8" fill="#fff"/>
  </g>
  <g font-size="17" fill="#24303d" text-anchor="middle">
    <text x="18" y="40">a</text><text x="222" y="40">b</text><text x="222" y="160">c</text><text x="18" y="160">d</text>
    <text x="298" y="40">a</text><text x="502" y="40">b</text><text x="502" y="160">c</text><text x="298" y="160">d</text>
    <text x="120" y="30">4</text><text x="214" y="100">3</text><text x="120" y="172">4</text><text x="28" y="100">3</text><text x="106" y="112">5</text>
    <text x="400" y="30">4</text><text x="494" y="100">3</text><text x="400" y="172">4</text><text x="308" y="100">3</text><text x="386" y="112">5</text>
    <text x="424" y="72" fill="#d62728">5</text><text x="260" y="102" font-size="24">→</text>
  </g>
</svg>
        """
    )
    mo.vstack(
        [
            mo.md("## Problema del cartero chino"),
            enunciado("definicion", r"""
                **Definición 1.** $G_c$ es la gráfica de las calles por las que pasa el camión. $E_h$ son sus aristas **con habitantes** ($h(e) > 0$), y
                $G_h$ es la subgráfica de $G_c$ formada por las aristas de $E_h$ y sus extremos: **lo que hay que atender**.
                """, 0.66),
            enunciado("definicion", r"""
                **Definición 2 (cartero chino).** Hallar un recorrido cerrado $W^*$ en $G_c$, de **peso mínimo**, que pase por cada arista de $E_h$ **al menos
                una vez**. (Harju, pp. 30–31, con todas las aristas; si no son todas, se llama *cartero rural*.)
                """, 0.66),
            enunciado("sencillo", r"""
                **De la definición al teorema.** Sea $G_h$ conexa.
                1. **Si todos los grados de $G_h$ son pares,** hay un tour de Euler (teorema 1): pasa una vez por cada arista, así que $w(W^*) = w(E_h)$.
                2. **Si no,** hay que repetir calles. Sea $I$ el conjunto de vértices de **grado impar**; $|I|$ es par. Repetir un camino de $u$ a $v$ cambia
                   la paridad **solo de $u$ y de $v$**. Por eso los vértices de $I$ se arreglan **por parejas**.
                3. Repartir $I$ en parejas es un **emparejamiento perfecto** $M$: cada vértice de $I$ está en exactamente una pareja. Cada pareja $\{u,v\}$
                   cuesta la distancia más corta, $\mathrm{dist}_{G_c}(u,v)$. Se busca el $M$ **más barato**, y Edmonds y Johnson prueban que no hay nada mejor:
                """, 0.66),
            enunciado("teorema", rf"""
                **Teorema 2** ({enlace("Edmonds y Johnson, 1973", FUENTES["cartero"])}). Si $G_h$ es conexa,
                $\displaystyle\; w(W^*) = w(E_h) + \min_M \sum_{{\{{u,v\}} \in M}} \mathrm{{dist}}_{{G_c}}(u,v)$, con $M$ entre los emparejamientos perfectos de $I$.
                El $M$ mínimo se obtiene con el **algoritmo de la flor** ({enlace("Edmonds, 1965", FUENTES["flor"])}).
                """, 0.66),
            enunciado("observacion", rf"""
                **Lomas Verdes.** Dentro de la colonia, la red del camión tiene **{CARTERO["xalapa"]["componentes"]} componentes conexas**; por eso $G_h$ no es conexa, el
                teorema no se aplica y la propuesta es **empírica**.
                """, 0.66),
            mo.accordion({
                "Ejemplo": mo.hstack(
                [
                    _ejemplo,
                    enunciado("sencillo", r"""
                        **Ejemplo.** Los vértices de grado impar son $a$ y $c$, con $\mathrm{dist}(a,c) = 5$. Se duplica $ac$ (en rojo)
                        y $G^*$ tiene el tour de Euler $a\,b\,c\,d\,a\,c\,a$, de longitud $19 + 5 = 24$.
                        """, 0.78),
                ],
                widths=[1, 1], gap=1, align="center",
            ),
                "Demostración": enunciado("sencillo", r"""
                    **(Existe $M$)** La suma de los grados es $2|E_h|$; por tanto, $|I|$ es par.
                    **(≤)** Al añadir a $G_h$ los caminos más cortos de $M$, todos los grados resultan pares y la gráfica sigue
                    conexa; por el teorema 1 tiene un tour de Euler. **(≥)** Sea $J$ el conjunto de aristas que un recorrido
                    óptimo usa de más. En $G_h + J$ todos los grados son pares, así que los vértices de grado impar de $J$ son los de
                    $I$. Entonces $J$ contiene caminos sin aristas en común que emparejan $I$, y $w(J)$ es al menos el mínimo del
                    enunciado. $\blacksquare$
                    """, 0.78),
            }),
        ],
        gap=0.1,
    )
    return


@app.cell(hide_code=True)
def _(CARTERO, ESTRUCTURA, FUENTES, KR, MX, enlace, enunciado, mo):
    _cs, _cx = CARTERO["seul"], CARTERO["xalapa"]
    _imp = {_k: ESTRUCTURA[_k]["Vértices de grado impar (tramos con demanda)"] for _k in ESTRUCTURA}
    mo.vstack(
        [
            mo.md("## Cómo se calcula la propuesta 1"),
            enunciado("sencillo", rf"""
                | Paso | Qué se hace | {KR} Songjeong-dong | {MX} Lomas Verdes |
                |---|---|---|---|
                | **1. Atender** | Se toman los tramos con habitantes por los que pasa el camión: $G_h$ | {_cs['km_requeridos']:.2f} km | {_cx['km_requeridos']:.2f} km |
                | **2. Revisar** | Se cuentan los vértices de grado impar de $G_h$ y las componentes conexas de la red del camión dentro del área | {_imp['seul']} impares, {_cs['componentes']} componente | {_imp['xalapa']} impares, {_cx['componentes']} componentes |
                | **3. Emparejar** | **Dijkstra** entre vértices impares y **algoritmo de la flor** ({enlace("Edmonds, 1965", FUENTES["flor"])}); el camino de cada pareja se duplica | {len(_cs['pares'])} parejas, + {_cs['km_pares']:.2f} km | {len(_cx['pares'])} parejas, + {_cx['km_pares']:.2f} km |
                | **4. Unir** | Si quedan componentes separadas, se unen con un **árbol de expansión mínima**, de ida y vuelta: resulta $G^*$ | no hace falta | quedan {_cx['partes']} componentes, + {_cx['km_repetidos'] - _cx['km_pares']:.2f} km |
                | **5. Recorrer** | Se obtiene un **tour de Euler** de $G^*$: la ruta propuesta | **{_cs['km_total']:.2f} km** | **{_cx['km_total']:.2f} km** |
                """, 0.82),
            enunciado("observacion", r"""
                **Alcance.** En Songjeong-dong el paso 3 añade el mínimo (teorema 2) y la ruta es la más corta del modelo. En Lomas Verdes, donde hay
                que unir componentes, la ruta es una propuesta **empírica**. La diapositiva siguiente muestra el código.
                """, 0.82),
        ],
        gap=0.5,
    )
    return


@app.cell(hide_code=True)
def _(CARTERO, FUENTES, REDES, enlace, enunciado, go, mo, np, vertices_impares):
    _c, _S = CARTERO["seul"], REDES["seul"]["Sc"]
    _I = vertices_impares(REDES["seul"])
    _n, _pares = len(_I), _c["pares"]
    _ej = sorted(_pares, key=lambda p: -p[1])[:3]
    _muestra = "; ".join(f"{m:.0f} m ({len(q) - 1} tramo{'s' if len(q) > 2 else ''})" for q, m in _ej)
    _xy = {v: np.array([a["x"], a["y"]]) for v, a in REDES["seul"]["S"].nodes(data=True)}
    _o = np.mean(list(_xy.values()), axis=0)

    def _lineas(pares):
        xs, ys = [], []
        for u, v in pares:
            for q in (u, v):
                xs.append(_xy[q][0] - _o[0])
                ys.append(_xy[q][1] - _o[1])
            xs.append(None)
            ys.append(None)
        return dict(x=xs, y=ys, mode="lines")

    _fig = go.Figure()
    _fig.add_trace(go.Scatter(**_lineas(_S.edges()), line=dict(color="#c3ccd6", width=1.5), name="Calles", hoverinfo="skip"))
    _fig.add_trace(go.Scatter(**_lineas([t for q, _ in _pares for t in zip(q[:-1], q[1:])]), line=dict(color="#d62728", width=4),
                              name=f"Caminos de las {len(_pares)} parejas", hoverinfo="skip"))
    _fig.add_trace(go.Scatter(x=[_xy[v][0] - _o[0] for v in _I], y=[_xy[v][1] - _o[1] for v in _I], mode="markers", name="Vértices impares",
                              marker=dict(size=6, color="#24303d"), hoverinfo="skip"))
    _fig.update_layout(height=390, margin=dict(l=5, r=5, t=5, b=5), plot_bgcolor="white", xaxis=dict(visible=False),
                       yaxis=dict(visible=False, scaleanchor="x"), legend=dict(orientation="h", x=0, y=-0.02, yanchor="top", font=dict(size=12)))

    def _paso(texto, codigo, salida, barrio="Songjeong-dong"):
        return mo.vstack([
            enunciado("sencillo", texto, 0.8),
            mo.md("```python\n" + codigo.strip("\n") + "\n```"),
            enunciado("observacion", f"**Resultado en {barrio}:** " + salida, 0.8),
        ], gap=0.4)

    _tabs = {
        "1 · Vértices impares": _paso(
            "Se forma $G_h$ (en el código, `H`) con los tramos que tienen demanda. El **grado** de un vértice es el número de aristas que inciden en él; "
            "`k % 2` vale 1 si el grado `k` es impar.", """
# función cartero_chino
H = nx.MultiGraph()
for u, v, k, a in G.edges(keys=True, data=True):      # G es la red del camión
    if a["demanda"] > 0 and u != v:
        H.add_edge(u, v, length=a["length"], orig=k, repetida=False)
impares = [n for n, k in H.degree() if k % 2]
""", f"$|I| = {_n}$ vértices impares. Siempre es un número par, porque la suma de los grados es $2|E_h|$. En Lomas Verdes son {2 * len(CARTERO['xalapa']['pares'])}."),
        "2 · Dijkstra": _paso(
            "Para cada vértice impar `a`, **Dijkstra** calcula la distancia más corta por calle a todos los demás. Con ellas se forma la gráfica completa "
            "$K_I$: una arista por cada par de vértices impares, cuyo peso es esa distancia.", """
# función emparejamiento_minimo
K = nx.Graph()
for i, a in enumerate(impares):
    dist = nx.single_source_dijkstra_path_length(S, a, weight="length")
    K.add_weighted_edges_from((a, b, dist[b]) for b in impares[i + 1:])
""", f"{_n} ejecuciones de Dijkstra; $K_I$ tiene $\\binom{{{_n}}}{{2}} = {_n * (_n - 1) // 2:,}$ aristas.".replace(",", "{,}")),
        "3 · Flor: emparejamiento": mo.hstack([
            mo.vstack([
                enunciado("sencillo", f"El algoritmo de la flor **no se programó de nuevo**: se usa el de la biblioteca `networkx` ({enlace('documentación', FUENTES['nx_flor'])}), "
                          f"que sigue a {enlace('Galil, 1986', FUENTES['galil'])}. Esa función maximiza; por eso primero cambia cada peso por (máximo + 1 − peso).", 0.76),
                mo.md("""
```python
# función emparejamiento_minimo
return list(nx.min_weight_matching(K))

# dentro de nx.min_weight_matching
edges = ((u, v, max_weight - w) for u, v, w in G_edges)
InvG.add_weighted_edges_from(edges, weight=weight)
return max_weight_matching(InvG, maxcardinality=True, weight=weight)
```
"""),
            ], gap=0.3),
            mo.vstack([_fig, enunciado("observacion", f"**Resultado.** {len(_pares)} parejas, que cubren los {_n} vértices. Suma: **{_c['km_repetidos']:.3f} km**, la mínima.", 0.76)], gap=0.3),
        ], widths=[1.5, 1], gap=1, align="start"),
        "4 · Duplicar caminos": _paso(
            "Para cada pareja `a`, `b` se recupera el **camino más corto** y se añade a `H` una copia de cada uno de sus tramos. El camión pasa por ellos sin dar "
            "servicio. Los extremos cambian de grado impar a par; los vértices intermedios suman 2.", """
# función cartero_chino
for a, b in emparejamiento_minimo(S, impares):
    camino = nx.dijkstra_path(S, a, b, weight="length")
    metros = agregar_camino(H, w, camino)

# función agregar_camino
H.add_edge(a, b, length=L, orig=k, repetida=True)
""", f"Se repiten {_c['km_repetidos']:.2f} km. Los tres caminos más largos miden {_muestra}."),
        "5 · Unir componentes": _paso(
            f"Solo en Lomas Verdes: después de emparejar quedan {CARTERO['xalapa']['partes']} componentes separadas. La distancia entre dos componentes es la menor entre un vértice de una y "
            "uno de la otra. Un **árbol de expansión mínima** las une y cada camino se añade dos veces, así los grados siguen siendo pares.", """
# función unir_partes
dist, caminos = nx.multi_source_dijkstra(S, p, weight="length")
n = min(partes[j], key=lambda q: dist.get(q, np.inf))
C.add_edge(i, j, weight=dist[n], camino=caminos[n])
return [a["camino"] for *_, a in nx.minimum_spanning_tree(C).edges(data=True)]

# función cartero_chino
for camino in unir_partes(S, H):
    for _ in range(2):      # ida y vuelta
        m_rep += agregar_camino(H, w, camino)
""", f"se añaden {CARTERO['xalapa']['km_repetidos'] - CARTERO['xalapa']['km_pares']:.2f} km, en parte por fuera del área.", "Lomas Verdes"),
        "6 · Tour de Euler": _paso(
            "Ahora todos los grados son pares. Se comprueba y se extrae el **tour de Euler**, que es la ruta del camión.", """
# función cartero_chino
if not nx.is_eulerian(H):
    raise RuntimeError("La gráfica aumentada no resultó euleriana")
pasos = [... for u, v, k in nx.eulerian_circuit(H, source=inicio, keys=True)]
""", f"Ruta de {len(_c['pasos'])} tramos: ${_c['km_requeridos']:.2f} + {_c['km_repetidos']:.2f} = {_c['km_total']:.2f}$ km. En Lomas Verdes, {len(CARTERO['xalapa']['pasos'])} tramos y {CARTERO['xalapa']['km_total']:.2f} km."),
    }
    mo.vstack([mo.md("## La propuesta 1 en el código"), mo.ui.tabs(_tabs)], gap=0.3)
    return


@app.cell(hide_code=True)
def _(CARTERO, DATOS, KR, MX, avance, compacto, enunciado, figura_circuito, mo):
    _cs, _cx = CARTERO["seul"], CARTERO["xalapa"]

    def _pie(c, nombre):
        return f"**{nombre}: {c['km_total']:.1f} km** ({c['km_requeridos']:.1f} + {c['km_repetidos']:.1f} sin servicio)"

    mo.vstack(
        [
            mo.md("## Propuesta 1: puerta a puerta, con una nueva ruta"),
            enunciado("teorema", """
                **Se propone** conservar el método actual, **puerta a puerta**, y que el camión siga **esta ruta**, calculada en este estudio.
                **No es la ruta que el camión sigue hoy,** que no se conoce. Azul: tramos con demanda, todos atendidos. Rojo: paso sin
                servicio. En Lomas Verdes empieza y termina en la **entrada por Arco Sur**, y sale del área para llegar al sureste.
                """, 0.74),
            avance,
            mo.hstack(
                [
                    mo.vstack([enunciado("sencillo", KR + " " + _pie(_cs, "Songjeong-dong"), 0.8), figura_circuito(DATOS["seul"], _cs, avance.value, alto=390)]),
                    mo.vstack([enunciado("sencillo", MX + " " + _pie(_cx, "Lomas Verdes"), 0.8),
                               figura_circuito(DATOS["xalapa"], _cx, avance.value, alto=390,
                                               nombre_inicio="Entrada por Arco Sur: inicio y fin")]),
                ],
                widths="equal", gap=1,
            ),
            mo.accordion({
                "Justificación (teoremas 1 y 2)": compacto(
                    "En Songjeong-dong $G_h$ es conexa y, por el teorema 2, la ruta es mínima en el modelo. En Lomas Verdes no lo es y la ruta es "
                    "una propuesta empírica: emparejamiento más unión de las componentes. En ambos, al añadir a $G_h$ las aristas sin servicio, todos los grados de $G^*$ son pares y el teorema 1 "
                    "garantiza el tour de Euler ($G^*$ es conexa). Su longitud no depende del vértice inicial, pues es la suma de los pesos de "
                    "todas las aristas de $G^*$. Supuesto: los tramos se recorren en ambos sentidos.",
                    0.8,
                )
            }),
        ],
        gap=0.3,
    )


@app.cell(hide_code=True)
def _(BARRIDO_R, R_ELEGIDO, enunciado, mo):
    def _n(k, r):
        return next(p["puntos"] for p in BARRIDO_R[k] if p["R"] == r)

    def _casa(x, y):
        return (f'<path d="M{x - 13} {y}v-15l13 -11l13 11v15z" fill="#fff3d6" stroke="#24303d" stroke-width="2"/>'
                f'<rect x="{x - 4}" y="{y - 10}" width="8" height="10" fill="#24303d"/>')

    def _calle(y, titulo, paradas, viajes):
        """Una calle con 4 tramos de 40 m. viajes: (mitad del tramo de donde salen, parada a la que llegan, metros, altura de la flecha)."""
        xs = dict(zip("abcde", (60, 210, 360, 510, 660)))
        t = f'<text x="360" y="{y - 72}" font-weight="700">{titulo}</text><path d="M60 {y}H660" stroke="#3969ac" stroke-width="5"/>'
        for tramo, p, metros, alto in viajes:
            x0, x1 = (xs[tramo[0]] + xs[tramo[1]]) / 2, xs[p]
            sg = 1 if x1 > x0 else -1
            xf = x1 - sg * (9 if alto else 16)
            t += (f'<path d="M{x0} {y + 9}V{y + 22 + alto}H{xf}" fill="none" stroke="#d62728" stroke-width="2.5"/>'
                  f'<path d="M{xf + sg * 8} {y + 22 + alto}l{-9 * sg} -6v12z" fill="#d62728"/>'
                  f'<text x="{(x0 + xf) / 2}" y="{y + 39 + alto}" font-size="14" fill="#d62728" font-weight="700">{metros} m</text>')
        for a, b in ("ab", "bc", "cd", "de"):
            x = (xs[a] + xs[b]) / 2
            t += _casa(x, y - 6) + f'<text x="{x}" y="{y - 42}" font-size="13" fill="#5c6b7a">tramo {a}{b}, 40 m</text>'
        for n, x in xs.items():
            es = n in paradas
            if es:
                t += f'<path d="M{x} {y}V{y + 24 + max(v[3] for v in viajes)}" stroke="#b15928" stroke-width="2" stroke-dasharray="4 3"/>'
            t += (f'<circle cx="{x}" cy="{y}" r="{13 if es else 8}" fill="{"#b15928" if es else "#fff"}" stroke="#24303d" stroke-width="2"/>'
                  f'<text x="{x}" y="{y - 19}" font-weight="700">{n}</text>')
        return t

    _ley = ('<g font-size="14" text-anchor="start">' + _casa(34, 30) + '<text x="56" y="24">habitantes de ese tramo</text>'
            '<circle cx="262" cy="19" r="8" fill="#fff" stroke="#24303d" stroke-width="2"/><text x="277" y="24">esquina</text>'
            '<circle cx="364" cy="19" r="12" fill="#b15928" stroke="#24303d" stroke-width="2"/><text x="383" y="24">parada del camión</text>'
            '<path d="M532 19H560" stroke="#d62728" stroke-width="2.5"/><path d="M568 19l-9 -6v12z" fill="#d62728"/><text x="576" y="24">caminata con la bolsa</text></g>')
    _svg = mo.Html(
        '<svg viewBox="0 0 720 390" width="100%" style="max-width:690px" role="img" aria-label="Una calle de cuatro tramos: de qué tramo sale cada habitante y a qué parada llega, con R = 0 y con R = 60">'
        '<g font-size="17" fill="#24303d" text-anchor="middle">' + _ley
        + _calle(146, "R = 0: paradas en b y d; todos caminan 20 m", "bd", [("ab", "b", 20, 0), ("bc", "b", 20, 0), ("cd", "d", 20, 0), ("de", "d", 20, 0)])
        + _calle(302, "R = 60 m: una sola parada, en c; se camina 20 o 60 m", "c", [("ab", "c", 60, 22), ("bc", "c", 20, 0), ("cd", "c", 20, 0), ("de", "c", 60, 22)])
        + "</g></svg>"
    )
    mo.vstack(
        [
            mo.md("## ¿Qué es R?"),
            enunciado("definicion", r"""
                **$R$ es cuánto se acepta que camine un habitante** con su bolsa, en metros: **sale** de la mitad de su tramo y **llega** a la parada
                más cercana. No es un dato: se elige. A mayor $R$, menos paradas y una ruta generalmente más corta, pero se camina más.
                """, 0.8),
            mo.hstack(
                [
                    _svg,
                    enunciado("observacion", f"""
                        **Cómo leer el dibujo.** Cada casa representa a **todos los habitantes de un tramo**, como si salieran de su mitad. La flecha
                        va de la casa a su parada.

                        **$R = 0$ no es caminar 0 m:** es no caminar **más de lo inevitable**, es decir, llegar a uno de los **dos extremos** del
                        propio tramo. Todo tramo tiene parada en un extremo: **cubierta por vértices** ({_n('seul', 0)} paradas en Songjeong-dong).

                        **$R = {R_ELEGIDO}$ m** (el valor elegido): varios tramos comparten parada ({_n('seul', R_ELEGIDO)}). Si ningún vértice con paso de camión está a
                        esa distancia, como en algunos andadores, se usa el más cercano.
                        """, 0.76),
                ],
                widths=[1.25, 1], gap=1, align="center",
            ),
            enunciado("teorema", r"""
                **Formalmente.** Para $e = uv$, $\;\mathrm{dist}(e,p) = \tfrac{1}{2} w(e) + \min\{\mathrm{dist}_G(u,p),\, \mathrm{dist}_G(v,p)\}$. Sea $m(e)$ la menor
                distancia de $e$ a un vértice con paso de camión: **lo inevitable**. Se propone un conjunto $P$ de esos vértices, elegido con un **algoritmo voraz**, tal que cada $e$
                con $h(e) > 0$ tenga algún $p \in P$ con $\mathrm{dist}(e,p) \le \max\{R,\, m(e)\}$.
                """, 0.8),
        ],
        gap=0.4,
    )
    return


@app.cell(hide_code=True)
def _(
    BARRIDO_R,
    FUENTES,
    R_ELEGIDO,
    TOLERANCIA,
    enlace,
    enunciado,
    figura_barrido,
    mo,
):
    def _en(k, r, clave):
        return next(p[clave] for p in BARRIDO_R[k] if p["R"] == r)

    _sig = R_ELEGIDO + 25
    _hay_sig = any(p["R"] == _sig for p in BARRIDO_R["seul"])
    _siguiente = (
        f"Con $R = {_sig}$ m bajaría a {_en('seul', _sig, 'a_pie'):.0f} % y {_en('xalapa', _sig, 'a_pie'):.0f} %. " if _hay_sig else ""
    )
    mo.vstack(
        [
            mo.md("## Elección de R"),
            figura_barrido(BARRIDO_R, R_ELEGIDO),
            enunciado("teorema", rf"""
                **Criterio.** El mayor $R$ (de 25 en 25 m) que, frente a $R = 0$, reduce a lo más {TOLERANCIA} puntos porcentuales los habitantes
                a 100 m o menos, en ambos barrios: **$R = {R_ELEGIDO}$ m** (de {_en('seul', 0, 'a_pie'):.1f} a {_en('seul', R_ELEGIDO, 'a_pie'):.1f} % en Songjeong-dong; de
                {_en('xalapa', 0, 'a_pie'):.1f} a {_en('xalapa', R_ELEGIDO, 'a_pie'):.1f} % en Lomas Verdes). {_siguiente}Los puntos pasan de {_en('seul', 0, 'puntos')} a **{_en('seul', R_ELEGIDO, 'puntos')}**
                y de {_en('xalapa', 0, 'puntos')} a **{_en('xalapa', R_ELEGIDO, 'puntos')}**. Los 100 m son la {enlace("recomendación de MITECO, España", FUENTES["distancia_100"])};
                los {TOLERANCIA} puntos son una decisión de este estudio.
                """, 0.75),
        ],
        gap=0.2,
    )
    return


@app.cell(hide_code=True)
def _(FUENTES, KR, MX, PROPUESTA, enlace, enunciado, mo):
    _ps, _px = PROPUESTA["seul"], PROPUESTA["xalapa"]
    _rs, _rx = _ps["ruta"], _px["ruta"]
    _Q = [(173, 99), (62, 34), (105, 18), (129, 99), (89, 94), (27, 87), (130, 53)]
    _pre, _fin = [0, 3, 4, 5, 6, 2, 1], [0, 3, 4, 5, 1, 2, 6]

    def _dibujo(x, titulo, aristas, quitar=(), agregar=()):
        t = f'<g transform="translate({x} 0)"><text x="0" y="14" font-weight="700" fill="#1f3b63">{titulo}</text><g transform="translate(0 14)">'
        for lista, estilo in ((aristas[0], aristas[1]), (quitar, 'stroke="#d62728" stroke-width="3" stroke-dasharray="6 4"'),
                              (agregar, 'stroke="#2ca02c" stroke-width="4"')):
            for a, b in lista:
                t += f'<path d="M{_Q[a][0]} {_Q[a][1]}L{_Q[b][0]} {_Q[b][1]}" {estilo}/>'
        for n, v in enumerate(_pre):
            t += (f'<circle cx="{_Q[v][0]}" cy="{_Q[v][1]}" r="9.5" fill="#fff" stroke="#24303d" stroke-width="1.8"/>'
                  f'<text x="{_Q[v][0]}" y="{_Q[v][1] + 4.5}" text-anchor="middle" font-size="12">{n + 1}</text>')
        return t + "</g></g>"

    def _ciclo(o):
        return [tuple(sorted((o[q], o[(q + 1) % len(o)]))) for q in range(len(o))]

    _morado, _verde = 'stroke="#6a3d9a" stroke-width="2.5"', 'stroke="#8fd08f" stroke-width="7"'
    _arbol = [(1, 2), (0, 3), (2, 6), (3, 4), (3, 6), (4, 5)]
    _sale = [e for e in _ciclo(_pre) if e not in _ciclo(_fin)]
    _entra = [e for e in _ciclo(_fin) if e not in _ciclo(_pre)]
    _svg = mo.Html(
        '<svg viewBox="0 0 1130 128" width="100%" role="img" aria-label="Ejemplo: árbol, preorden y un intercambio 2-opt"><g font-size="14.5" fill="#24303d" stroke-linecap="round">'
        + _dibujo(10, "Árbol T (ejemplo)", (_arbol, _verde))
        + _dibujo(310, "Preorden: 1, 2, …, 7 y volver a 1", (_ciclo(_pre), _morado))
        + _dibujo(620, "2-opt: salen las rojas", ([e for e in _ciclo(_pre) if e not in _sale], _morado), _sale)
        + _dibujo(900, "y entran las verdes", ([e for e in _ciclo(_fin) if e not in _entra], _morado), (), _entra)
        + "</g></svg>"
    )
    mo.vstack(
        [
            mo.md("## Cómo se calcula la propuesta 2"),
            enunciado("sencillo", rf"""
                | Paso | Qué se hace | {KR} Seúl | {MX} Xalapa |
                |---|---|---|---|
                | **1. Elegir paradas** | **Algoritmo voraz** (*greedy*, {enlace("Chvátal, 1979", FUENTES["voraz"])}): se elige cada vez la esquina que cubre más tramos pendientes ($R = {_ps['radio']}$ m) | {len(_ps['nodos'])} | {len(_px['nodos'])} |
                | **2. Medir** | **Dijkstra:** distancia por calle entre cada par de paradas. Sea $K_P$ la gráfica completa: los vértices son las paradas $P$; los pesos, esas distancias | {len(_rs['puntos']) * (len(_rs['puntos']) - 1) // 2:,} pares | {len(_rx['puntos']) * (len(_rx['puntos']) - 1) // 2:,} pares |
                | **3. Unir** | **Árbol de expansión mínima** $T$ ({enlace("Kruskal, 1956", FUENTES["kruskal"])}). Un *árbol* es una gráfica conexa sin ciclos. $T$ es el de **menor peso total** que contiene todas las paradas: se agregan aristas de menor a mayor, sin cerrar ciclos | {_rs['km_aem']:.2f} km | {_rx['km_aem']:.2f} km |
                | **4. Ordenar** | **Preorden:** desde el inicio se sigue cada rama de $T$ hasta el final antes de pasar a otra; cada parada se anota la **primera vez** que se visita. Al volver al inicio resulta un ciclo que pasa una vez por cada parada | {_rs['km_preorden']:.2f} km | {_rx['km_preorden']:.2f} km |
                | **5. Mejorar** | **2-opt** ({enlace("Croes, 1958", FUENTES["dos_opt"])}): se quitan **dos aristas** del ciclo y se reconectan sus extremos de la otra forma posible (una parte se recorre al revés). Se acepta solo si acorta; se repite hasta que ningún cambio mejora | **{_rs['km']:.2f} km** | **{_rx['km']:.2f} km** |
                """, 0.68),
            _svg,
            enunciado("teorema", rf"""
                **Alcance: solución empírica.** Si $C$ es la ruta obtenida y $\ell_{{\mathrm{{opt}}}}$ la menor posible por esas paradas,
                $w(T) \le \ell_{{\mathrm{{opt}}}} \le w(C) \le 2\,w(T)$ ({enlace("Rosenkrantz, Stearns y Lewis, 1977", FUENTES["agente"])}). En Lomas Verdes $P$ incluye la
                entrada por Arco Sur.
                """, 0.7),
        ],
        gap=0.2,
    )
    return


@app.cell(hide_code=True)
def _(
    CARTERO,
    DATOS,
    KR,
    PROPUESTA,
    REDES,
    Z_PROP,
    disposicion,
    enunciado,
    figura_grafo,
    figura_ruta_puntos,
    mo,
    radio_cobertura,
    separacion,
):
    _p, _c = PROPUESTA["seul"], CARTERO["seul"]
    _a = 100 * (1 - _p["km_ruta"] / _c["km_total"])
    _et = {n: f"recibe a {c:.0f} hab." for n, c in zip(_p["nodos"], _p["asig"]["carga"])}
    RUTA_SEUL = _p["ruta"]
    mo.vstack(
        [
            mo.md(f"## Propuesta 2 para {KR} Songjeong-dong: {len(_p['nodos'])} puntos fijos"),
            enunciado("teorema", f"""
                **Se propone** que cada habitante lleve su bolsa a la parada más cercana y que el camión visite solo las paradas, en el orden numerado.
                **Ruta propuesta** ($R = {_p['radio']}$ m, mejorada con 2-opt): **{len(_p['nodos'])} paradas** y **{_p['km_ruta']:.1f} km**. Propuesta 1: {_c['km_total']:.1f} km
                (**{'−' if _a >= 0 else '+'}{abs(_a):.0f} %**). Se camina {_p['asig']['caminata_media']:.0f} m en promedio.
                Se refiere a la basura general; las estaciones de reciclables actuales no cambian.
                """, 0.78),
            mo.hstack([radio_cobertura, disposicion], justify="start", gap=1.5, wrap=True),
            mo.hstack(
                [
                    figura_ruta_puntos(DATOS["seul"], REDES["seul"], _p["ruta"], _et, alto=425),
                    figura_grafo(REDES["seul"], Z_PROP["seul"], "Paradas propuestas en la gráfica (mismo número que en el mapa)", alto=425,
                                 metodo_disp=disposicion.value, factor=separacion.value),
                ],
                widths="equal", gap=1, align="start",
            ),
        ],
        gap=0.3,
    )
    return (RUTA_SEUL,)


@app.cell(hide_code=True)
def _(
    CARTERO,
    DATOS,
    MX,
    PROPUESTA,
    REDES,
    Z_PROP,
    disposicion,
    enunciado,
    figura_grafo,
    figura_ruta_puntos,
    mo,
    radio_cobertura,
    separacion,
):
    _p, _c = PROPUESTA["xalapa"], CARTERO["xalapa"]
    _a = 100 * (1 - _p["km_ruta"] / _c["km_total"])
    _et = {n: f"recibe a {c:.0f} hab." for n, c in zip(_p["nodos"], _p["asig"]["carga"])}
    mo.vstack(
        [
            mo.md(f"## Propuesta 2 para {MX} Lomas Verdes: {len(_p['nodos'])} puntos fijos"),
            enunciado("teorema", f"""
                **Se propone** que cada habitante lleve su bolsa a la parada más cercana y que el camión visite solo las paradas, en el orden numerado.
                **Ruta propuesta** ($R = {_p['radio']}$ m, mejorada con 2-opt): **{len(_p['nodos'])} paradas** y **{_p['km_ruta']:.1f} km**. Propuesta 1: {_c['km_total']:.1f} km
                (**{'−' if _a >= 0 else '+'}{abs(_a):.0f} %**). Se camina {_p['asig']['caminata_media']:.0f} m en promedio.
                El camión empieza y termina en la **entrada por Arco Sur** y no entra en los andadores (verde).
                """, 0.78),
            mo.hstack([radio_cobertura, disposicion], justify="start", gap=1.5, wrap=True),
            mo.hstack(
                [
                    figura_ruta_puntos(DATOS["xalapa"], REDES["xalapa"], _p["ruta"], _et, alto=425,
                                       nombre_inicio="Entrada por Arco Sur: inicio y fin"),
                    figura_grafo(REDES["xalapa"], Z_PROP["xalapa"], "Paradas propuestas en la gráfica (mismo número que en el mapa)", alto=425,
                                 metodo_disp=disposicion.value, factor=separacion.value),
                ],
                widths="equal", gap=1, align="start",
            ),
        ],
        gap=0.3,
    )
    return


@app.cell(hide_code=True)
def _(FUENTES, enlace, enunciado, mo):
    _ejemplo = mo.Html(
        """
<svg viewBox="0 0 520 190" width="100%" style="max-width:400px" role="img" aria-label="Ejemplo: gráfica completa, árbol de expansión mínima y ciclo">
  <g fill="none" stroke="#9aa7b4" stroke-width="2">
    <path d="M40 40H200V150H40Z"/><path d="M40 40L200 150M200 40L40 150"/>
  </g>
  <path d="M40 150V40H200V150" fill="none" stroke="#2ca02c" stroke-width="7" stroke-opacity="0.55"/>
  <path d="M320 40H480V150H320Z" fill="none" stroke="#6a3d9a" stroke-width="3" stroke-dasharray="6 5"/>
  <g stroke="#24303d" stroke-width="2" fill="#fff">
    <circle cx="40" cy="40" r="8"/><circle cx="200" cy="40" r="8"/><circle cx="200" cy="150" r="8"/><circle cx="40" cy="150" r="8"/>
    <circle cx="320" cy="40" r="8"/><circle cx="480" cy="40" r="8"/><circle cx="480" cy="150" r="8"/><circle cx="320" cy="150" r="8"/>
  </g>
  <g font-size="17" fill="#24303d" text-anchor="middle">
    <text x="18" y="40">a</text><text x="222" y="40">b</text><text x="222" y="160">c</text><text x="18" y="160">d</text>
    <text x="298" y="40">a</text><text x="502" y="40">b</text><text x="502" y="160">c</text><text x="298" y="160">d</text>
    <text x="120" y="28">4</text><text x="216" y="100">3</text><text x="120" y="172">4</text><text x="24" y="100">3</text><text x="88" y="64">5</text><text x="152" y="64">5</text>
    <text x="400" y="30">4</text><text x="494" y="100">3</text><text x="400" y="172">4</text><text x="308" y="100">3</text>
  </g>
</svg>
        """
    )
    mo.vstack(
        [
            mo.md("## Cálculo de la propuesta 2: árbol de expansión mínima"),
            enunciado("definicion", r"""
                **Definición 3 (árbol de expansión, spanning tree).** Un *árbol* es una gráfica conexa sin ciclos. Un *árbol de expansión* de una
                gráfica conexa $G$ es una subgráfica $T$ que es árbol y contiene **todos** los vértices de $G$;
                por tanto, tiene $|V| - 1$ aristas.
                """, 0.88),
            enunciado("definicion", r"""
                **Definición 4 (árbol de expansión mínima).** Si $G$ tiene pesos, un árbol de expansión $T$ es *mínimo* cuando
                $w(T) = \sum_{e \in T} w(e)$ es menor o igual que el peso de cualquier otro árbol de expansión de $G$.
                """, 0.88),
            enunciado("teorema", rf"""
                **Teorema 3** ({enlace("Kruskal, 1956", FUENTES["kruskal"])}). Si se examinan las aristas en orden no decreciente de
                peso y se agrega cada una que no forme ciclo con las ya elegidas, se obtiene un árbol de expansión mínima.
                ({enlace("Harju", FUENTES["harju"])}, pp. 21–22; Bondy y Murty, teo. 2.10)
                """, 0.88),
            mo.hstack(
                [
                    _ejemplo,
                    enunciado("sencillo", r"""
                        **Ejemplo.** Izquierda: gráfica completa y, en verde, $T = \{ad, bc, ab\}$, con $w(T) = 3 + 3 + 4 = 10$.
                        Derecha: el ciclo $a\,b\,c\,d\,a$, de longitud $14$. Se cumple $10 \le 14 \le 2 \cdot 10$.

                        **Uso en este estudio.** Los vértices son los puntos de recolección $P$ y el peso entre dos puntos es su
                        distancia por la red vial.
                        """, 0.78),
                ],
                widths=[1, 1], gap=1, align="center",
            ),
            mo.accordion({
                "Demostración del teorema 3": enunciado("sencillo", r"""
                    Sea $T$ el árbol obtenido. Entre los árboles de expansión mínima, sea $T'$ uno que comparte con $T$ el mayor número
                    posible de las primeras aristas elegidas. Si $T' \ne T$, sea $e$ la primera arista elegida en $T$ que no está en
                    $T'$. En $T' + e$ hay un único ciclo, que contiene una arista $f \notin T$. Al examinar $e$, la arista $f$ también
                    estaba disponible sin formar ciclo con las ya elegidas (todas en $T'$), así que $w(e) \le w(f)$. Entonces
                    $T' + e - f$ es un árbol de expansión mínima que comparte más aristas con $T$: contradicción. $\blacksquare$
                    """, 0.78),
            }),
        ],
        gap=0.3,
    )
    return


@app.cell(hide_code=True)
def _(FUENTES, PROPUESTA, RUTA_SEUL, enlace, enunciado, mo):
    _rp = PROPUESTA["xalapa"]["ruta"]
    _ejemplo = mo.Html(
        """
<svg viewBox="0 0 520 190" width="100%" style="max-width:400px" role="img" aria-label="Intercambio 2-opt: el ciclo a c b d a se transforma en a b c d a">
  <g fill="none" stroke="#6a3d9a" stroke-width="3"><path d="M200 40V150M40 40V150"/><path d="M320 40V150M480 40V150"/></g>
  <path d="M40 40L200 150M200 40L40 150" fill="none" stroke="#d62728" stroke-width="3" stroke-dasharray="7 5"/>
  <path d="M320 40H480M320 150H480" fill="none" stroke="#2ca02c" stroke-width="4"/>
  <g stroke="#24303d" stroke-width="2" fill="#fff">
    <circle cx="40" cy="40" r="8"/><circle cx="200" cy="40" r="8"/><circle cx="200" cy="150" r="8"/><circle cx="40" cy="150" r="8"/>
    <circle cx="320" cy="40" r="8"/><circle cx="480" cy="40" r="8"/><circle cx="480" cy="150" r="8"/><circle cx="320" cy="150" r="8"/>
  </g>
  <g font-size="17" fill="#24303d" text-anchor="middle">
    <text x="18" y="40">a</text><text x="222" y="40">b</text><text x="222" y="160">c</text><text x="18" y="160">d</text>
    <text x="298" y="40">a</text><text x="502" y="40">b</text><text x="502" y="160">c</text><text x="298" y="160">d</text>
    <text x="216" y="100">3</text><text x="24" y="100">3</text><text x="88" y="64">5</text><text x="152" y="64">5</text>
    <text x="400" y="30">4</text><text x="494" y="100">3</text><text x="400" y="172">4</text><text x="306" y="100">3</text>
    <text x="260" y="102" font-size="24">→</text>
  </g>
</svg>
        """
    )
    mo.vstack(
        [
            mo.md("## Cálculo de la propuesta 2: construcción de la ruta"),
            enunciado("definicion", r"""
                **Definición 5 (agente viajero).** Sea $K_P$ la gráfica completa sobre el conjunto $P$ de puntos, con
                $w(pq) = \mathrm{dist}_{G_c}(p,q)$. Un *ciclo hamiltoniano* visita cada vértice exactamente una vez. Un *ciclo óptimo* $C^*$ es
                un ciclo hamiltoniano de peso mínimo, y la *longitud óptima* es $\ell_{\mathrm{opt}} = w(C^*)$. (Harju, p. 31; Bondy y Murty, § 4.4)
                En Lomas Verdes, la entrada por Arco Sur se incluye en $P$.
                """, 0.8),
            enunciado("definicion", r"""
                **Definición 6 (preorden).** El *preorden* de un árbol $T$ es el orden en que se visitan sus vértices por primera vez al
                recorrerlo en profundidad. Unir los vértices en ese orden y cerrar la sucesión da un ciclo hamiltoniano de $K_P$.
                """, 0.8),
            enunciado("definicion", rf"""
                **Definición 7 (intercambio 2-opt).** Sea $C = v_1 v_2 \cdots v_n v_1$ un ciclo hamiltoniano. Para $1 < i + 1 < j \le n$
                (con $v_{{n+1}} = v_1$), se quitan las **dos** aristas $v_i v_{{i+1}}$ y $v_j v_{{j+1}}$ y se agregan $v_i v_j$ y $v_{{i+1}} v_{{j+1}}$:
                resulta otro ciclo hamiltoniano. Se acepta solo si disminuye el peso:
                $$w(v_i v_j) + w(v_{{i+1}} v_{{j+1}}) \;<\; w(v_i v_{{i+1}}) + w(v_j v_{{j+1}}).$$
                ({enlace("Croes, 1958", FUENTES["dos_opt"])}; Bondy y Murty, § 4.4, pp. 65–66)
                """, 0.8),
            mo.hstack(
                [
                    _ejemplo,
                    enunciado("sencillo", rf"""
                        **Ejemplo.** En $a\,c\,b\,d\,a$ (peso $16$) se cambian $ac, bd$ por $ab, cd$: resulta $a\,b\,c\,d\,a$ (peso $14$).

                        **En este estudio** se repite hasta que ningún intercambio mejora el ciclo. De preorden a ciclo final:
                        {RUTA_SEUL["km_preorden"]:.1f} → **{RUTA_SEUL["km"]:.1f} km** en Songjeong-dong y
                        {_rp["km_preorden"]:.1f} → **{_rp["km"]:.1f} km** en Lomas Verdes. El resultado no siempre es óptimo.
                        """, 0.78),
                ],
                widths=[1, 1.3], gap=1, align="center",
            ),
        ],
        gap=0.3,
    )
    return


@app.cell(hide_code=True)
def _(FUENTES, enlace, enunciado, mo):
    mo.vstack(
        [
            mo.md("## Propuesta 2: cotas de la ruta"),
            enunciado("observacion", r"""
                **Lema (desigualdad del triángulo).** Para $p, q, r \in P$ se cumple $w(pr) \le w(pq) + w(qr)$.
                """, 0.9),
            enunciado("teorema", rf"""
                **Teorema 4.** Sean $|P| \ge 3$, $T$ un árbol de expansión mínima de $K_P$, $\ell_{{\mathrm{{opt}}}}$ la longitud óptima y $C$ el ciclo que
                resulta de aplicar intercambios 2-opt al preorden de $T$. Entonces
                $$w(T) \;\le\; \ell_{{\mathrm{{opt}}}} \;\le\; w(C) \;\le\; 2\,w(T).$$
                (Bondy y Murty, ejercicio 4.4.1; {enlace("Rosenkrantz, Stearns y Lewis, 1977", FUENTES["agente"])})
                """, 0.9),
            enunciado("teorema", r"""
                **Corolario.** $\; w(C)/\ell_{\mathrm{opt}} \le w(C)/w(T) \le 2$. El cociente $w(C)/w(T)$ acota el error sin conocer $\ell_{\mathrm{opt}}$.
                """, 0.9),
            mo.accordion({
                "Demostración del lema": enunciado("sencillo", r"""
                    Al unir un camino más corto de $p$ a $q$ con uno de $q$ a $r$ se obtiene un recorrido de $p$ a $r$ de peso
                    $w(pq) + w(qr)$. Este contiene un camino de $p$ a $r$ (Harju, lema 1.3), cuyo peso es al menos
                    $\mathrm{dist}_{G_c}(p,r) = w(pr)$. $\blacksquare$
                    """, 0.8),
                "Demostración del teorema 4": enunciado("sencillo", r"""
                    1. $w(T) \le \ell_{\mathrm{opt}}$: al quitar una arista de un ciclo óptimo $C^*$ queda un camino hamiltoniano, que es un árbol de expansión de $K_P$;
                       su peso es al menos $w(T)$.
                    2. $\ell_{\mathrm{opt}} \le w(C)$: $C$ es un ciclo hamiltoniano y $\ell_{\mathrm{opt}}$ es el peso mínimo entre ellos.
                    3. $w(C) \le 2\,w(T)$: al duplicar cada arista de $T$, todos los grados son pares. Recorrer $T$ en profundidad,
                       de ida y vuelta, es un **tour de Euler** de esa multigráfica, de peso $2\,w(T)$. Omitir los vértices ya visitados da
                       el ciclo en preorden y, por el lema, no aumenta el peso. Los intercambios 2-opt lo disminuyen. $\blacksquare$
                    """, 0.8),
            }),
        ],
        gap=0.4,
    )
    return


@app.cell(hide_code=True)
def _(KR, MX, PROPUESTA, RUTA_SEUL, enunciado, figura_cotas, mo):
    _rutas = {"Songjeong-dong": RUTA_SEUL, "Lomas Verdes": PROPUESTA["xalapa"]["ruta"]}

    def _f(r):
        return r["km"] / r["km_aem"] if r["km_aem"] > 0 else 1.0

    def _fila(titulo, celda):
        return f"| {titulo} | " + " | ".join(celda(r) for r in _rutas.values()) + " |"

    _opt = r"\ell_{\mathrm{opt}}"
    _tabla = "\n".join([
        f"| Paso | {KR} Songjeong-dong | {MX} Lomas Verdes |",
        "|---|---|---|",
        _fila(rf"**1.** Teorema 4: $w(T) \le {_opt} \le w(C)$",
              lambda r: rf"${r['km_aem']:.2f} \le {_opt} \le {r['km']:.2f}$ km"),
        _fila(rf"**2.** Como ${_opt} \ge w(T)$: $\; w(C)/{_opt} \le w(C)/w(T)$",
              lambda r: rf"${r['km']:.2f} / {r['km_aem']:.2f} = {_f(r):.2f}$"),
        _fila(rf"**3.** Exceso máximo sobre ${_opt}$", lambda r: f"**{100 * (_f(r) - 1):.0f} %**"),
        _fila("**4.** Ahorro máximo posible: $w(C) - w(T)$", lambda r: f"{r['km'] - r['km_aem']:.2f} km"),
    ])
    mo.vstack(
        [
            mo.md("## Propuesta 2: calidad de la ruta"),
            enunciado("sencillo", rf"""
                **Pregunta.** ¿Cuánto podría acortarse, como máximo, la ruta $C$? La longitud óptima ${_opt}$ **no se conoce**, pero el
                teorema 4 la ubica entre $w(T)$ y $w(C)$, que sí se calculan.
                """, 0.92),
            figura_cotas(_rutas),
            mo.hstack(
                [
                    enunciado("sencillo", _tabla, 0.78),
                    enunciado("observacion", r"""
                        **Interpretación.** El porcentaje es el **peor caso posible**; el error real puede ser menor. $C$ depende
                        del punto inicial y no siempre es óptima. Ninguna ruta por estos puntos mide menos que $w(T)$.
                        """, 0.78),
                ],
                widths=[2.3, 1], gap=1, align="center",
            ),
        ],
        gap=0.3,
    )
    return


@app.cell(hide_code=True)
def _(
    ACCESO,
    CARTERO,
    ESTACIONES_M,
    POBLACION,
    PROPUESTA,
    compacto,
    mo,
    pl,
):
    def _fila(barrio, esc, paradas, km, sin, cam, k):
        return {"Barrio": barrio, "Escenario": esc, "Paradas": paradas, "Km del camión": round(km, 1),
                "Km sin recoger": sin, "Caminata media (m)": cam,
                "Metros de camión por habitante": round(1000 * km / POBLACION[k], 2)}

    _filas = []
    for _k, _b in (("seul", "Songjeong-dong"), ("xalapa", "Lomas Verdes")):
        _c, _p = CARTERO[_k], PROPUESTA[_k]
        _filas.append(_fila(_b, "Propuesta 1: puerta a puerta, nueva ruta", "—", _c["km_total"], round(_c["km_repetidos"], 1),
                            round(ACCESO[_k]["media_total"]), _k))
        _filas.append(_fila(_b, f"Propuesta 2: esquinas, R = {_p['radio']} m", len(_p["nodos"]), _p["km_ruta"], "—",
                            round(_p["asig"]["caminata_media"]) if _p["asig"] else None, _k))
    _filas.insert(2, _fila("Songjeong-dong", "Estaciones de reciclables (ya existen), ruta calculada", len(set(ESTACIONES_M["nodos_activos"])),
                           ESTACIONES_M["ruta"]["km"], "—", round(ESTACIONES_M["asig"]["caminata_media"]), "seul"))
    mo.vstack(
        [
            mo.md("## Tabla de costos (distancia)"),
            mo.ui.table(pl.DataFrame(_filas), selection=None, pagination=False),
            compacto("Solo se dispone de distancias: no se estiman tiempos, combustible ni emisiones.", 0.8),
            mo.accordion({
                "Cómo se calcula cada columna": compacto(
                    """
                    * **Km del camión:** longitud de la ruta, incluida la conexión exterior en Lomas Verdes.
                    * **Km sin recoger:** tramos repetidos o de paso, sin servicio (solo puerta a puerta).
                    * **Caminata media:** metros por la red vial hasta el punto asignado, promediados por habitante. Puerta a puerta
                      solo caminan los habitantes de andadores; para los demás se toma 0.
                    * **Metros por habitante:** km del camión ÷ población; permite comparar barrios de distinto tamaño.
                    """,
                    0.8,
                )
            }),
        ],
        gap=0.4,
    )


@app.cell(hide_code=True)
def _(CARTERO, FUENTES, KR, MX, compacto, enlace):
    _km = CARTERO["seul"]["km_total"]
    compacto(
        f"""
        ## Diferencias culturales que cambian la solución

        1. **Separar o mezclar.** {KR} Songjeong-dong entrega tres flujos por separado; {MX} Lomas Verdes, una bolsa mezclada.
           Si cada flujo necesita su propia pasada, Songjeong-dong recorre 3 × {_km:.2f} = **{3 * round(_km, 2):.2f} km** por noche.
        2. **Horario.** Songjeong-dong publica horarios fijos ({enlace("reglas", FUENTES["reglas_localdata"])}); en Lomas Verdes
           el horario depende de la ruta y no se publica. El horario fija el **orden** de la ruta, no su longitud.
        3. **Dónde se entrega.** Frente a la casa o en un punto común: decide si el camión recorre tramos o visita
           paradas, y es lo que más cambia los kilómetros.
        """,
        0.8,
    )
    return


@app.cell(hide_code=True)
def _(CARTERO, ESTACIONES_M, KR, MX, PROPUESTA, compacto):
    _cs, _cx = CARTERO["seul"], CARTERO["xalapa"]
    _ps, _px = PROPUESTA["seul"], PROPUESTA["xalapa"]

    def _cambio(p, c):
        a = 100 * (1 - p["km_ruta"] / max(c["km_total"], 1e-9))
        return f"{'−' if a >= 0 else '+'}{abs(a):.0f} %"

    _ah = {k: 1 - PROPUESTA[k]["km_ruta"] / max(CARTERO[k]["km_total"], 1e-9) for k in PROPUESTA}
    _mayor = ("Lomas Verdes, red más ramificada, donde cada tramo sin salida se recorre de ida y vuelta"
              if _ah["xalapa"] >= _ah["seul"] else "Songjeong-dong. En Lomas Verdes, los andadores parten la red del camión y parte del recorrido solo la une")
    compacto(
        f"""
        ## Respuesta a la pregunta central

        **¿Cómo cambia la ruta cuando cambia la costumbre de depositar, separar y entregar?**

        | Costumbre | El camión debe… | {KR} Songjeong-dong (km) | {MX} Lomas Verdes (km) |
        |---|---|---|---|
        | Entregar frente a la casa (propuesta 1) | recorrer todos los tramos | {_cs['km_total']:.1f} | {_cx['km_total']:.1f} |
        | Llevar la bolsa a la esquina (propuesta 2, R = {_px['radio']} m) | visitar solo las esquinas | {_ps['km_ruta']:.1f} ({_cambio(_ps, _cs)}) | {_px['km_ruta']:.1f} ({_cambio(_px, _cx)}) |
        | Separar en tres flujos | repetir el recorrido por flujo | 3 × {_cs['km_total']:.1f} | — |
        | Llevar reciclables a una estación con horario | visitar estaciones de 19 a 21 h | {ESTACIONES_M['ruta']['km']:.1f} | — |

        * **Depositar** en un punto común cambia el problema: de recorrer tramos a visitar paradas.
        * **Separar** multiplica los recorridos.
        * **Entregar en horario** fija el orden de la ruta, no su longitud.
        * El efecto depende de la **forma de la red**: el ahorro relativo es mayor en
          {_mayor}.
        """,
        0.8,
    )


@app.cell(hide_code=True)
def _(ACCESO, CARTERO, ESTRUCTURA, KR, MX, POBLACION, REDES, compacto):
    _rep = {k: 100 * c["km_repetidos"] / max(c["km_requeridos"], 1e-9) for k, c in CARTERO.items()}
    _mu = "Aristas de más respecto a un árbol: |E| − |V| + C"
    _con = sum(a["length"] for *_, a in REDES["xalapa"]["G"].edges(data=True) if a["tipo"] == "conexion") / 1000
    compacto(
        f"""
        ## Conclusiones

        * **Área parecida, mismo modelo, distinta forma.** {KR} Songjeong-dong tiene una red más mallada
          ({ESTRUCTURA['seul'][_mu]} ciclos independientes); {MX} Lomas Verdes, una más ramificada
          ({ESTRUCTURA['xalapa'][_mu]} ciclos), con {ACCESO['xalapa']['tramos']} andadores donde vive el {100 * ACCESO['xalapa']['hab'] / POBLACION['xalapa']:.0f} % de la población.
        * **Propuesta 1 (puerta a puerta, nueva ruta)** añade {_rep['seul']:.0f} % de recorrido sin servicio en Songjeong-dong y
          {_rep['xalapa']:.0f} % en Lomas Verdes. Lomas Verdes incluye {2 * _con:.1f} km de ida y vuelta por
          fuera del área, y sus habitantes de andadores ya caminan {ACCESO['xalapa']['media']:.0f} m en promedio.
        * **Propuesta 2 (entregar en esquinas)** reduce el recorrido en ambos barrios; el costo pasa al habitante, que camina.
        * **La cultura entra en la gráfica** al decidir dónde está la demanda, cuántas capas hay y cuándo se atiende.

        **Trabajo futuro:** población por manzana en Songjeong-dong, horarios reales de Lomas Verdes, capacidad del camión y sentido
        de circulación de las calles.
        """,
        0.85,
    )


@app.cell(hide_code=True)
def _(DATOS, FUENTES, compacto, enlace, forzar_descarga, mo):
    _filas = ("\n" + " " * 16).join(  # misma sangría que el resto del texto, para que la tabla se lea como tabla
        f"| {d['caso']['corto']} | {d['fuente_centro']} | {d['origen']} |" for d in DATOS.values()
    )
    mo.vstack(
        [
            compacto(
                f"""
                ## Fuentes de datos

                | Dato | Fuente | Contenido | Tipo |
                |---|---|---|---|
                | Estaciones de reciclaje | {enlace("data.go.kr n.º 15089646", FUENTES["estaciones"])} · {enlace("sitio del distrito", FUENTES["estaciones_sd"])} | Coordenadas, dirección, horario y estado (versión 20260724; CP949 convertido a UTF-8) | Oficial |
                | Reglas de recolección (Seongdong-gu) | {enlace("localdata.go.kr, reglas de residuos domésticos", FUENTES["reglas_localdata"])} · {enlace("data.go.kr", FUENTES["reglas_datagokr"])} | Zona, modalidad, días y horarios (referencia 2020-12-08) | Oficial |
                | Población de los dongs | {enlace("KOSTAT 2020 (citypopulation.de)", FUENTES["pob_seongdong"])} | Habitantes por dong | Oficial |
                | Población de Lomas Verdes | {enlace("INEGI, ITER 2020", FUENTES["inegi_iter"])} · {enlace("citypopulation.de", FUENTES["pob_lomas"])} | 6,502 habitantes | Oficial |
                | Sistema de Xalapa | {enlace("Ayuntamiento (El Congresista)", FUENTES["xalapa_ayto"])} · {enlace("campaña (Diario de Xalapa)", FUENTES["xalapa_campana"])} | Entrega al paso del camión | Documental |
                | Red vial | {enlace("OpenStreetMap", FUENTES["osm"])}, vía `osmnx` | Coordenadas, forma, nombre y tipo de las vías; $w(e)$ se calcula con `osmnx` | Colaborativo |
                | Fondo de los mapas | {enlace("CARTO Positron", FUENTES["carto"])} con datos de OSM | Imagen de referencia | Colaborativo |
                | Método de referencia | {enlace("Vilchez-Torres et al., LACCEI 2023", FUENTES["articulo"])} | Cartero chino y conjunto dominante | Artículo |
                | Contexto cultural de Corea | {enlace("Corpus, P. (2021), Korea.net", FUENTES["korea_net"])} | Separación, bolsas y contenedores; textos e imágenes | Reportaje de opinión |
                | Banderas | {enlace("Twemoji", FUENTES["twemoji"])} (CC BY 4.0) | Íconos | Abierto |
                | Teoría de gráficas | {enlace("Harju, Lecture Notes on Graph Theory (2011)", FUENTES["harju"])} · Bondy y Murty, *Graph Theory with Applications* (1976) | Definiciones y teoremas | Notas y libro |
                | Contorno y manzanas de Lomas Verdes | INEGI, Marco Geoestadístico (dic. 2025): {enlace("AGEB", FUENTES["inegi_ageb"])} · {enlace("manzanas", FUENTES["inegi_mza"])} · {enlace("documentación", FUENTES["inegi_ws"])} | 5 AGEB y 99 manzanas, con población del Censo 2020 | Oficial |

                | Barrio | Origen del centro | Datos de OSM |
                |---|---|---|
                {_filas}
                """,
                0.66,
            ),
            forzar_descarga,
        ]
    )


if __name__ == "__main__":
    app.run()
