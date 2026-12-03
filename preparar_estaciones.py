"""Prepara los archivos oficiales de Seongdong-gu (Seúl) para el notebook. Detecta solo de cuál se trata:

  A) Estaciones de reciclaje: data.go.kr, "서울특별시 성동구_재활용정거장 현황" (versión 20260724), n.º 15089646.
  B) Reglas de basura doméstica: estándar nacional "생활쓰레기배출정보" (행정안전부), descargado por región
     (Seúl -> Seongdong). Una fila por zona de gestión (관리구역).

Qué hace (sin internet y siempre igual):
  1. Detecta la codificación del CSV original (es CP949, la coreana de Windows), decodifica los bytes
     a texto Unicode y lo vuelve a guardar en UTF-8. Esto NO traduce nada: el coreano sigue siendo coreano.
  2. Traduce los nombres de columna y los dongs (romanización oficial).
  3. Convierte el horario en campos estructurados (días, hora de inicio y de fin).
  4. Separa cada dirección en "dirección postal" y "referencia" (texto libre como "frente a la guardería…").
     La dirección se conserva en coreano porque es el identificador oficial (y lo que entiende un geocodificador);
     se añade una romanización automática aproximada. La referencia se traduce con un glosario revisado
     (abajo), de modo que la traducción es reproducible y auditable.
  5. Marca las estaciones suspendidas ("재정비 후 운영재개 예정" = reabrirá tras reacondicionamiento).

Uso:  python preparar_estaciones.py ENTRADA.csv [SALIDA.csv]
      (salida por defecto: datos/seongdong_estaciones_reciclaje.csv o datos/seongdong_reglas_basura.csv)
Requiere: polars>=1.0, charset-normalizer
"""

import io
import re
import sys
import unicodedata
from pathlib import Path

import polars as pl
from charset_normalizer import from_bytes

# ------------------------------------------------------------------ 1. columnas
COLUMNAS = {
    "동명": "dong_ko",
    "주소": "direccion_original_ko",
    "운영시간": "horario_ko",
    "담당부서": "depto_responsable_ko",
    "행정번호": "telefono",
    "위도": "lat",
    "경도": "lon",
}
DEPTOS = {"청소행정과": "Departamento de Administración de Limpieza"}

# ------------------------------------------------------------------ 2. dongs (romanización oficial de Seongdong-gu)
DONGS = {
    "왕십리도선동": "Wangsimni Doseon-dong",
    "왕십리제2동": "Wangsimni 2(i)-dong",
    "마장동": "Majang-dong",
    "사근동": "Sageun-dong",
    "행당제1동": "Haengdang 1(il)-dong",
    "행당제2동": "Haengdang 2(i)-dong",
    "응봉동": "Eungbong-dong",
    "금호1가동": "Geumho 1(il)-ga-dong",
    "금호2-3가동": "Geumho 2.3(sam)-ga-dong",
    "금호4가동": "Geumho 4(sa)-ga-dong",
    "옥수동": "Oksu-dong",
    "성수1가제1동": "Seongsu 1(il)-ga 1(il)-dong",
    "성수1가제2동": "Seongsu 1(il)-ga 2(i)-dong",
    "성수2가제1동": "Seongsu 2(i)-ga 1(il)-dong",
    "성수2가제3동": "Seongsu 2(i)-ga 3(sam)-dong",
    "송정동": "Songjeong-dong",
    "용답동": "Yongdap-dong",
    # nombres anteriores que aún aparecen en el archivo de reglas (fecha de referencia 2020-12-08)
    "왕십리2동": "Wangsimni 2(i)-dong", "행당1동": "Haengdang 1(il)-dong", "행당2동": "Haengdang 2(i)-dong",
    "금호2가동": "Geumho 2(i)-ga-dong (nombre anterior)", "금호3가동": "Geumho 3(sam)-ga-dong (nombre anterior)",
    "옥수1동": "Oksu 1(il)-dong (nombre anterior)", "옥수2동": "Oksu 2(i)-dong (nombre anterior)",
    "성수2가1동": "Seongsu 2(i)-ga 1(il)-dong", "성수1가1동": "Seongsu 1(il)-ga 1(il)-dong",
    "성수1가2동": "Seongsu 1(il)-ga 2(i)-dong", "성수2가3동": "Seongsu 2(i)-ga 3(sam)-dong",
}

# ------------------------------------------------------------------ 3. horario
DIAS = {"월": "lunes", "화": "martes", "수": "miércoles", "목": "jueves", "금": "viernes", "토": "sábado", "일": "domingo"}


def dias_de(h):
    """'목,일 19시~21시' -> 'jueves, domingo'."""
    m = re.match(r"\s*([월화수목금토일,\s]+)", str(h))
    return ", ".join(DIAS[c] for c in m.group(1) if c in DIAS) if m else None


# ------------------------------------------------------------------ 4a. romanización revisada (aproximada)
_INI = ["g", "kk", "n", "d", "tt", "r", "m", "b", "pp", "s", "ss", "", "j", "jj", "ch", "k", "t", "p", "h"]
_MED = ["a", "ae", "ya", "yae", "eo", "e", "yeo", "ye", "o", "wa", "wae", "oe", "yo", "u", "wo", "we", "wi", "yu", "eu", "ui", "i"]
# coda: (sonido final, consonante que pasa a la sílaba siguiente si empieza en vocal)
_FIN = [("", ""), ("k", "g"), ("k", "kk"), ("k", "s"), ("n", "n"), ("n", "j"), ("n", "h"), ("t", "d"), ("l", "r"),
        ("k", "g"), ("m", "m"), ("l", "b"), ("l", "s"), ("l", "t"), ("p", "p"), ("l", "h"), ("m", "m"), ("p", "b"),
        ("p", "s"), ("t", "s"), ("t", "ss"), ("ng", "ng"), ("t", "j"), ("t", "ch"), ("k", "k"), ("t", "t"), ("p", "p"), ("t", "h")]


def _silabas(texto):
    out = []
    for ch in texto:
        c = ord(ch) - 0xAC00
        if 0 <= c < 11172:
            out.append((c // 588, (c % 588) // 28, c % 28))
    return out


def romanizar(hangul):
    """Romanización revisada simplificada: enlace ante vocal y asimilaciones nasales y de ㄹ más comunes."""
    s = _silabas(hangul)
    res = []
    for i, (ini, med, fin) in enumerate(s):
        prev_fin = s[i - 1][2] if i else 0
        ini_txt = _INI[ini]
        if i and prev_fin:
            sonido, enlace = _FIN[prev_fin]
            if ini == 11 and enlace not in ("ng", "h"):  # siguiente empieza en vocal: la coda se enlaza
                ini_txt = enlace if enlace != "r" else "r"
            elif ini == 5:  # ㄹ inicial tras consonante
                ini_txt = "l" if sonido in ("l", "n") else "n"
            elif ini == 2 and sonido == "l":  # ㄹ + ㄴ -> ll
                ini_txt = "l"
        fin_txt = ""
        if fin:
            sonido, enlace = _FIN[fin]
            nxt = s[i + 1][0] if i + 1 < len(s) else None
            if nxt == 11 and enlace not in ("ng", "h"):
                fin_txt = ""  # se fue a la sílaba siguiente
            elif nxt in (2, 6):  # ante ㄴ o ㅁ: nasalización
                fin_txt = {"k": "ng", "t": "n", "p": "m"}.get(sonido, sonido)
            elif nxt == 5:  # ante ㄹ
                fin_txt = {"k": "ng", "t": "n", "p": "m", "n": "l"}.get(sonido, sonido)
            else:
                fin_txt = sonido
        res.append(ini_txt + _MED[med] + fin_txt)
    return "".join(res)


def romanizar_direccion(txt):
    """'마장로23길3' -> 'Majang-ro 23-gil 3' (aproximado; la dirección oficial es la coreana)."""
    txt = re.sub(r"(\d)\s*(?=[가-힣])", r"\1 ", txt)   # separa número y letra
    partes = []
    for tok in re.findall(r"[가-힣]+|[0-9]+(?:-[0-9]+)?|[^\s가-힣0-9]+", txt):
        if re.fullmatch(r"[가-힣]+", tok):
            m = re.fullmatch(r"(.*?)(로|길|동)", tok)
            if tok in ("로", "길"):  # '23길' -> '23-gil'
                partes.append({"로": "-ro", "길": "-gil"}[tok])
            elif m and m.group(1):
                base = romanizar(m.group(1))
                suf = {"로": "ro", "길": "gil", "동": "dong"}[m.group(2)]
                partes.append((base.capitalize() if len(base) > 2 else base) + "-" + suf)
            else:
                partes.append(romanizar(tok).capitalize())
        else:
            partes.append(tok)
    out = " ".join(partes)
    out = re.sub(r"(\d) (ga|na|da|ma)-gil", r"\1\2-gil", out)  # '33 ga-gil' -> '33ga-gil'
    out = re.sub(r"(\d) -(gil|ro)", r"\1-\2", out)
    return re.sub(r"\s+", " ", out).strip()


# ------------------------------------------------------------------ 4b. separar dirección / referencia
_NUM = re.compile(r"^(.+?\d+(?:-\d+)?)(?=\s|,|\(|$)(.*)$")


def separar(direccion):
    d = unicodedata.normalize("NFC", str(direccion)).strip()
    m = _NUM.match(d)
    if not m:
        return d, ""
    ref = m.group(2).strip().lstrip(",").strip()
    return m.group(1).strip(), ref


# Glosario de referencias (traducción revisada a mano; clave = texto coreano exacto tras separar)
REFERENCIAS = {
    "": "",
    "도선어린이공원 자율방범대 초소 앞": "frente a la caseta de la patrulla vecinal del parque infantil Doseon",
    "차고셔터 앞": "frente a la cortina metálica de un garaje",
    "맞은편 인도": "en la banqueta de enfrente",
    "예지 어린이집 앞": "frente a la guardería Yeji",
    "맞은편 주차장": "en el estacionamiento de enfrente",
    "그린빌라 맞은편 사근 어린이공원": "parque infantil Sageun, enfrente de Green Villa",
    "옆골목": "en el callejón de al lado",
    "6번출구 앞": "frente a la salida 6 del metro",
    "동주민센터 앞": "frente al centro comunitario del dong",
    "맞은편": "enfrente",
    "건너편": "enfrente",
    "건너 편": "enfrente",
    "앞": "al frente",
    "하나아파트 맞은편": "enfrente de los departamentos Hana",
    "계단앞 (금남소공원 위)": "frente a las escaleras (arriba del parquecito Geumnam)",
    "(충일교회 앞)": "(frente a la iglesia Chungil)",
    "(경희최우수한의원 앞)": "(frente a la clínica de medicina tradicional coreana Kyunghee)",
    "(대한부동산)": "(inmobiliaria Daehan)",
    "(건너 편)": "(enfrente)",
    "(두모갓 교회 골목)": "(callejón de la iglesia Dumogat)",
    "(금남소공원 삼거리 앞)": "(frente al cruce en T del parquecito Geumnam)",
    "(건너편 계단 앞)": "(frente a las escaleras de enfrente)",
    "(건너편 금호초교 앞)": "(enfrente, frente a la primaria Geumho)",
    "(전봇대 옆)": "(junto al poste de luz)",
    "주택재개발조합 컨테이너박스 옆": "junto a la caseta-contenedor de la asociación de reurbanización",
    "다락옥수 뒤": "detrás de Darak Oksu (espacio comunitario)",
    "영광교회 뒤": "detrás de la iglesia Yeonggwang",
    "(구립경로당)": "(casa de día para adultos mayores del distrito)",
    "맞은편 (경일초 후문)": "enfrente (puerta trasera de la primaria Gyeongil)",
    "맞은편(재정비 후 운영재개 예정)": "enfrente (reabrirá tras reacondicionamiento)",
    "신성연립 앞": "frente al edificio Sinseong Yeollip",
    "새마을금고 주차장 앞": "frente al estacionamiento de la caja de ahorro Saemaeul",
    "성원노인정 앞": "frente a la casa de día para adultos mayores Seongwon",
    "옆 회화나무 마을마당 공원": "al lado, en el parque vecinal Hoehwanamu",
    "앞 공원": "en el parque de enfrente",
    "맞은편 공원": "en el parque de enfrente",
    "성수2-3주민센터": "centro comunitario Seongsu 2-3",
    "믿음부동산 건물 뒷편": "detrás del edificio de la inmobiliaria Mideum",
    "송정햇살어린이집": "guardería Songjeong Haetsal",
    "신성지물포 앞 거주자우선 주차장": "estacionamiento preferente para residentes, frente a la papelería Sinseong",
    "공영주차장 뒤 (재정비 후 운영재개 예정": "detrás del estacionamiento público (reabrirá tras reacondicionamiento)",
    "주민자치회관(재정비 후 운영재개 예정)": "salón de autogobierno vecinal (reabrirá tras reacondicionamiento)",
    "송정동 공공복합청사 앞": "frente al complejo de oficinas públicas de Songjeong-dong",
    "공영주차장 입구": "entrada del estacionamiento público",
    "송정동 주민센터 옆": "junto al centro comunitario de Songjeong-dong",
    "(재정비 후 운영재개 예정)": "(reabrirá tras reacondicionamiento)",
    "(서윤피부샵) 건너편": "enfrente de la estética Seoyun",
}
# Direcciones sin número de calle (solo un lugar)
LUGARES = {"용답 어울림공영주차장": "estacionamiento público Eoullim de Yongdap"}


def leer_csv_codificado(ruta, encoding=None):
    """Lee un CSV en cualquier codificación con Polars.
    Polars solo lee UTF-8, así que primero se decodifican los bytes en Python y se le entrega texto UTF-8."""
    crudo = Path(ruta).read_bytes()  # bytes tal cual están en el disco
    if encoding is None:
        encoding = from_bytes(crudo).best().encoding  # detección estadística: 'cp949' para este archivo
    texto = crudo.decode(encoding)  # bytes -> texto Unicode (error si algún byte no encaja)
    df = pl.read_csv(io.BytesIO(texto.encode("utf-8")), schema_overrides={"행정번호": pl.Utf8})
    return df, encoding


def traducir_referencia(direccion, referencia):
    if direccion in LUGARES:
        return LUGARES[direccion]
    return REFERENCIAS.get(referencia)  # None si falta en el glosario (se reporta abajo)


def preparar(entrada, salida):
    df, encoding = leer_csv_codificado(entrada)
    print(f"Codificación detectada: {encoding}")
    df = df.rename(COLUMNAS)
    df = df.with_columns(
        pl.Series("id_estacion", [f"SD-{i + 1:03d}" for i in range(df.height)]),
        pl.col("dong_ko").replace_strict(DONGS, default=None).alias("dong"),
        pl.col("depto_responsable_ko").replace_strict(DEPTOS, default=None).alias("depto_responsable"),
        pl.col("direccion_original_ko").map_elements(lambda d: separar(d)[0], return_dtype=pl.Utf8).alias("direccion_ko"),
        pl.col("direccion_original_ko").map_elements(lambda d: separar(d)[1], return_dtype=pl.Utf8).alias("referencia_ko"),
        pl.col("horario_ko").map_elements(dias_de, return_dtype=pl.Utf8).alias("dias"),
        pl.col("horario_ko").str.extract(r"(\d+)시\s*~", 1).cast(pl.Int32).alias("hora_inicio"),
        pl.col("horario_ko").str.extract(r"~\s*(\d+)시", 1).cast(pl.Int32).alias("hora_fin"),
        pl.when(pl.col("direccion_original_ko").str.contains("재정비"))
        .then(pl.lit("suspendida (reabrirá tras reacondicionamiento)"))
        .otherwise(pl.lit("en operación"))
        .alias("estado"),
    )
    df = df.with_columns(
        pl.col("direccion_ko").map_elements(romanizar_direccion, return_dtype=pl.Utf8).alias("direccion_romanizada_aprox"),
        pl.struct("direccion_ko", "referencia_ko")
        .map_elements(lambda r: traducir_referencia(r["direccion_ko"], r["referencia_ko"]), return_dtype=pl.Utf8)
        .alias("referencia_es"),
    )

    faltan = df.filter(pl.col("dong").is_null())["dong_ko"].unique().to_list()
    faltan += df.filter(pl.col("referencia_es").is_null())["referencia_ko"].unique().to_list()
    if faltan:
        raise SystemExit(f"Términos sin traducción en el glosario: {faltan}")

    orden = ["id_estacion", "dong", "dong_ko", "direccion_ko", "direccion_romanizada_aprox", "referencia_ko",
             "referencia_es", "dias", "hora_inicio", "hora_fin", "horario_ko", "estado", "lat", "lon",
             "depto_responsable", "depto_responsable_ko", "telefono", "direccion_original_ko"]
    out = df.select(orden)
    out.write_csv(salida, include_bom=True)  # texto -> bytes UTF-8; el BOM hace que Excel muestre bien el coreano
    return out


# ------------------------------------------------------------------ B. reglas de basura (생활쓰레기배출정보)
COLUMNAS_REGLAS = {
    "관리구역명": "zona_ko",
    "관리구역대상지역명": "dongs_ko",
    "배출장소유형": "tipo_lugar_ko",
    "배출장소": "lugar_ko",
    "생활쓰레기배출요일": "basura_dias_ko",
    "생활쓰레기배출시작시각": "basura_inicio",
    "생활쓰레기배출종료시각": "basura_fin",
    "음식물쓰레기배출요일": "organicos_dias_ko",
    "음식물쓰레기배출시작시각": "organicos_inicio",
    "음식물쓰레기배출종료시각": "organicos_fin",
    "재활용품배출요일": "reciclables_dias_ko",
    "재활용품배출시작시각": "reciclables_inicio",
    "재활용품배출종료시각": "reciclables_fin",
    "미수거일": "sin_recoleccion_ko",
    "관리부서명": "depto_responsable_ko",
    "관리부서전화번호": "telefono",
    "데이터기준일자": "fecha_referencia",
}
GLOSARIO_REGLAS = {
    "문전수거": "recolección frente a la puerta",
    "거점수거": "recolección en punto fijo",
    "집앞": "frente a la casa",
    "추석명절+설명절+매주토요일(변동가능)": "Chuseok, Año Nuevo lunar (Seollal) y todos los sábados (puede variar)",
}


def _hora(h):
    """'20:00' -> '20:00'; '2400' -> '24:00' (el archivo mezcla formatos)."""
    h = str(h or "").strip()
    return f"{h[:2]}:{h[2:]}" if re.fullmatch(r"\d{4}", h) else h


def _dias(txt):
    return ", ".join(DIAS[c] for c in str(txt).split("+") if c in DIAS)


def _zona(txt):
    m = re.fullmatch(r"(\d+)권역", str(txt))
    return f"Zona {m.group(1)}" if m else None


def transformar_reglas(filas):
    """filas: lista de dicts con los nombres de columna originales -> lista de dicts traducidos."""
    salida, faltan = [], []
    for f in filas:
        r = {nuevo: f.get(orig) for orig, nuevo in COLUMNAS_REGLAS.items()}
        r["zona"] = _zona(r["zona_ko"])
        r["dongs"] = ", ".join(DONGS.get(d, d) for d in str(r["dongs_ko"]).split("+"))
        for campo in ("tipo_lugar", "lugar", "sin_recoleccion"):
            r[campo] = GLOSARIO_REGLAS.get(r[f"{campo}_ko"])
            if r[campo] is None:
                faltan.append(r[f"{campo}_ko"])
        for tipo in ("basura", "organicos", "reciclables"):
            r[f"{tipo}_dias"] = _dias(r[f"{tipo}_dias_ko"])
            r[f"{tipo}_inicio"] = _hora(r[f"{tipo}_inicio"])
            r[f"{tipo}_fin"] = _hora(r[f"{tipo}_fin"])
        r["depto_responsable"] = DEPTOS.get(r["depto_responsable_ko"])
        salida.append(r)
    if faltan:
        raise SystemExit(f"Términos sin traducción en el glosario: {sorted(set(faltan))}")
    return salida


def preparar_reglas(entrada, salida):
    df, encoding = leer_csv_codificado(entrada)
    print(f"Codificación detectada: {encoding}")
    filas = transformar_reglas(df.with_columns(pl.all().cast(pl.Utf8)).to_dicts())
    orden = ["zona", "zona_ko", "dongs", "dongs_ko", "tipo_lugar", "tipo_lugar_ko", "lugar", "lugar_ko",
             "basura_dias", "basura_inicio", "basura_fin", "organicos_dias", "organicos_inicio", "organicos_fin",
             "reciclables_dias", "reciclables_inicio", "reciclables_fin", "sin_recoleccion", "sin_recoleccion_ko",
             "depto_responsable", "depto_responsable_ko", "telefono", "fecha_referencia",
             "basura_dias_ko", "organicos_dias_ko", "reciclables_dias_ko"]
    out = pl.DataFrame(filas).select(orden)
    out.write_csv(salida, include_bom=True)
    return out


if __name__ == "__main__":
    ent = sys.argv[1]
    df_tmp, _ = leer_csv_codificado(ent)
    if "관리구역명" in df_tmp.columns:
        sal = sys.argv[2] if len(sys.argv) > 2 else "datos/seongdong_reglas_basura.csv"
        out = preparar_reglas(ent, sal)
        print(f"{out.height} zonas -> {sal}")
        print(out.select("zona", "basura_dias", "basura_inicio", "basura_fin"))
    else:
        sal = sys.argv[2] if len(sys.argv) > 2 else "datos/seongdong_estaciones_reciclaje.csv"
        out = preparar(ent, sal)
        print(f"{len(out)} estaciones -> {sal}")
        print(out.group_by("dong").len().sort("len", descending=True))
