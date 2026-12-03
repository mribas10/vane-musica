import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import pycountry
import unicodedata
import re

from pathlib import Path
from difflib import SequenceMatcher


# =========================================================
# 1. CONFIGURACIÓN GENERAL
# =========================================================

st.set_page_config(
    page_title="Music Analytics 2026",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# 2. DISEÑO VISUAL
# =========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif !important;
}

.stApp {
    background:
        radial-gradient(ellipse at 5% 0%,
        rgba(165, 150, 225, 0.65), transparent 45%),
        radial-gradient(ellipse at 95% 15%,
        rgba(140, 130, 210, 0.55), transparent 40%),
        radial-gradient(ellipse at 50% 100%,
        rgba(145, 175, 220, 0.60), transparent 50%),
        linear-gradient(135deg,
        #BAC8E2 0%,
        #B9ACD9 30%,
        #A69BD1 60%,
        #B8C8E3 100%);

    color: #292B38;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #211632, #100D1C);
    border-right: 1px solid rgba(168,85,247,0.25);
}

h1, h2, h3, h4 {
    color: #FFFFFF !important;
    font-family: 'Outfit', sans-serif !important;
    font-weight: 800 !important;
}

p, label, span {
    font-family: 'Outfit', sans-serif;
}

.stMarkdown p {
    color: #D1C5E5;
}

[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        rgba(168,85,247,0.18),
        rgba(236,72,153,0.10)
    );
    border: 1px solid rgba(192,132,252,0.25);
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0 5px 25px rgba(0,0,0,0.18);
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-weight: 900 !important;
}

[data-testid="stMetricLabel"] {
    color: #D1C5E5 !important;
}

.stButton button,
.stDownloadButton button {
    border-radius: 12px;
    border: 1px solid rgba(192,132,252,0.35);
    background: linear-gradient(110deg, #7C3AED, #DB2777);
    color: white !important;
    font-weight: 700;
    transition: 0.25s;
}

.stButton button:hover,
.stDownloadButton button:hover {
    transform: translateY(-2px);
    box-shadow: 0 5px 20px rgba(168,85,247,0.35);
}

[data-testid="stSelectbox"],
[data-testid="stDateInput"],
[data-testid="stTextInput"] {
    border-radius: 10px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid rgba(168,85,247,0.25);
    border-radius: 14px;
    overflow: hidden;
}

hr {
    border-color: rgba(192,132,252,0.20);
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}

/* =====================================================
   TEXTO BLANCO EN EL MENÚ LATERAL
   ===================================================== */

/* Opciones de navegación */
section[data-testid="stSidebar"] [data-testid="stRadio"] label,
section[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    color: #FFFFFF !important;
}

/* Títulos de los filtros */
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
section[data-testid="stSidebar"] label {
    color: #FFFFFF !important;
}

/* Texto de los selectores */
section[data-testid="stSidebar"] [data-testid="stSelectbox"] p,
section[data-testid="stSidebar"] [data-testid="stDateInput"] p {
    color: #FFFFFF !important;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. ARCHIVOS Y API
# =========================================================

CARPETA = Path(__file__).resolve().parent

ARCHIVO = CARPETA / "spotify_limpio.csv"

URL_ITUNES = "https://itunes.apple.com/search"


# =========================================================
# 4. PALETA DE COLORES
# =========================================================

COLORES = [
    "#A855F7",
    "#EC4899",
    "#38BDF8",
    "#34D399",
    "#FBBF24",
    "#FB7185",
    "#818CF8",
    "#2DD4BF",
    "#F472B6",
    "#C084FC"
]

FONDO_GRAFICO = "#171126"


# =========================================================
# 5. DICCIONARIO DE PAÍSES
# =========================================================

nombres_paises = {
    "AR": "Argentina",
    "ES": "España",
    "US": "Estados Unidos",
    "GB": "Reino Unido",
    "UK": "Reino Unido",
    "MX": "México",
    "BR": "Brasil",
    "FR": "Francia",
    "DE": "Alemania",
    "IT": "Italia",
    "CL": "Chile",
    "CO": "Colombia",
    "PE": "Perú",
    "CA": "Canadá",
    "AU": "Australia",
    "JP": "Japón",
    "PT": "Portugal",
    "NL": "Países Bajos",
    "SE": "Suecia",
    "CH": "Suiza",
    "BE": "Bélgica",
    "IE": "Irlanda",
    "PL": "Polonia",
    "IN": "India",
    "ZA": "Sudáfrica",
    "KR": "Corea del Sur",
    "NZ": "Nueva Zelanda",
    "AT": "Austria",
    "DK": "Dinamarca",
    "NO": "Noruega",
    "FI": "Finlandia",
    "TR": "Turquía",
    "GR": "Grecia",
    "CZ": "República Checa",
    "RO": "Rumanía",
    "HU": "Hungría",
    "SK": "Eslovaquia",
    "UY": "Uruguay",
    "EC": "Ecuador",
    "CR": "Costa Rica",
    "DO": "República Dominicana",
    "GT": "Guatemala",
    "PA": "Panamá",
    "SV": "El Salvador",
    "HN": "Honduras",
    "BO": "Bolivia",
    "PY": "Paraguay",
    "IS": "Islandia",
    "UA": "Ucrania",
    "LU": "Luxemburgo",
    "CY": "Chipre",
    "BG": "Bulgaria",
    "HR": "Croacia",
    "SI": "Eslovenia",
    "EE": "Estonia",
    "LV": "Letonia",
    "LT": "Lituania",
    "MT": "Malta",
    "IL": "Israel",
    "AE": "Emiratos Árabes Unidos",
    "SA": "Arabia Saudí",
    "TH": "Tailandia",
    "ID": "Indonesia",
    "MY": "Malasia",
    "PH": "Filipinas",
    "SG": "Singapur",
    "TW": "Taiwán",
    "HK": "Hong Kong",
    "CN": "China",
    "RU": "Rusia",
    "EG": "Egipto",
    "NG": "Nigeria",
    "KE": "Kenia",
    "MA": "Marruecos",
    "PK": "Pakistán",
    "BD": "Bangladés",
    "VN": "Vietnam",
    "GE": "Georgia",
    "AM": "Armenia",
    "AZ": "Azerbaiyán",
    "KZ": "Kazajistán",
    "RS": "Serbia",
    "BA": "Bosnia y Herzegovina",
    "MK": "Macedonia del Norte",
    "AL": "Albania",
    "ME": "Montenegro",
    "MD": "Moldavia",
    "BY": "Bielorrusia",
    "PR": "Puerto Rico"
}


# =========================================================
# 6. TRADUCIR CÓDIGOS DE PAÍSES
# =========================================================

def obtener_nombre_pais(codigo):

    codigo = str(codigo).upper().strip()

    if codigo in nombres_paises:
        return nombres_paises[codigo]

    try:

        pais = pycountry.countries.get(
            alpha_2=codigo
        )

        if pais:
            return pais.name

    except Exception:
        pass

    return codigo


# =========================================================
# 7. NORMALIZAR TEXTOS
# =========================================================

def normalizar_texto(texto):

    texto = str(texto).lower().strip()

    texto = unicodedata.normalize(
        "NFKD",
        texto
    )

    texto = "".join(
        caracter
        for caracter in texto
        if not unicodedata.combining(caracter)
    )

    texto = re.sub(
        r"[^a-z0-9 ]",
        " ",
        texto
    )

    texto = re.sub(
        r"\s+",
        " ",
        texto
    )

    return texto.strip()


# =========================================================
# 8. ABREVIAR NÚMEROS
# =========================================================

def abreviar_numero(numero):

    if pd.isna(numero):
        return "0"

    numero = float(numero)

    if numero >= 1_000_000_000:

        resultado = numero / 1_000_000_000
        sufijo = "B"

    elif numero >= 1_000_000:

        resultado = numero / 1_000_000
        sufijo = "M"

    elif numero >= 1_000:

        resultado = numero / 1_000
        sufijo = "K"

    else:

        return str(int(numero))

    return (
        f"{resultado:.1f}"
        .rstrip("0")
        .rstrip(".")
        .replace(".", ",")
        + sufijo
    )


# =========================================================
# 9. ABREVIAR COLUMNAS DE TABLAS
# =========================================================

def abreviar_columna(tabla, columna):

    tabla = tabla.copy()

    tabla[columna] = tabla[columna].apply(
        abreviar_numero
    )

    return tabla


# =========================================================
# 10. ENCABEZADOS NORMALES DE STREAMLIT
# =========================================================

def mostrar_encabezado(titulo, subtitulo, icono):

    st.title(f"{icono} {titulo}")

    st.markdown(subtitulo)

    st.markdown("---")


# =========================================================
# 11. CÁLCULO DE RANKING DE PAÍSES
# =========================================================

def calcular_ranking_paises(datos):

    if datos.empty:
        return pd.DataFrame(), []

    datos = datos.copy()

    # Obtener las fechas disponibles de cada país.

    semanas_por_pais = (
        datos.groupby("cc")["week_end"]
        .apply(lambda x: set(x.dropna().unique()))
    )

    if semanas_por_pais.empty:
        return pd.DataFrame(), []

    # Encontrar las fechas que tienen en común
    # todos los países del conjunto analizado.

    conjuntos = list(semanas_por_pais)

    semanas_comunes = set.intersection(*conjuntos)

    semanas_comunes = sorted(semanas_comunes)

    if not semanas_comunes:
        return pd.DataFrame(), []

    # Conservar exclusivamente las semanas comunes.

    datos_comparables = datos[
        datos["week_end"].isin(semanas_comunes)
    ].copy()

    # Agrupar los resultados de cada país.

    ranking = (
        datos_comparables.groupby(
            ["cc", "country"],
            as_index=False
        )
        .agg(
            streams=("streams", "sum"),
            registros=("track_id", "size"),
            canciones=("track_id", "nunique"),
            semanas=("week_end", "nunique")
        )
        .sort_values(
            "streams",
            ascending=False
        )
        .reset_index(drop=True)
    )

    return ranking, semanas_comunes


# =========================================================
# FIN DE LA PARTE 1/8
# =========================================================
# =========================================================
# 12. CARGAR Y LIMPIAR LOS DATOS
# =========================================================

@st.cache_data
def cargar_datos():

    if not ARCHIVO.exists():

        raise FileNotFoundError(
            "No se encuentra spotify_limpio.csv. "
            "Coloca el archivo en la misma carpeta que app.py."
        )

    datos = pd.read_csv(ARCHIVO)

    columnas_obligatorias = [
        "track_id",
        "title",
        "artists",
        "cc",
        "week_end",
        "streams",
        "rank"
    ]

    faltantes = [
        columna
        for columna in columnas_obligatorias
        if columna not in datos.columns
    ]

    if faltantes:

        raise ValueError(
            "Faltan columnas obligatorias: "
            + ", ".join(faltantes)
        )

    datos = datos.drop_duplicates().copy()

    datos["week_end"] = pd.to_datetime(
        datos["week_end"],
        errors="coerce"
    )

    if "release_date" in datos.columns:

        datos["release_date"] = pd.to_datetime(
            datos["release_date"],
            errors="coerce"
        )

    datos["streams"] = pd.to_numeric(
        datos["streams"],
        errors="coerce"
    ).fillna(0).clip(lower=0)

    datos["rank"] = pd.to_numeric(
        datos["rank"],
        errors="coerce"
    )

    datos["track_id"] = (
        datos["track_id"]
        .fillna("")
        .astype(str)
        .str.strip()
    )

    datos["title"] = (
        datos["title"]
        .fillna("Desconocido")
        .astype(str)
        .str.strip()
    )

    datos["artists"] = (
        datos["artists"]
        .fillna("Desconocido")
        .astype(str)
        .str.strip()
    )

    datos["cc"] = (
        datos["cc"]
        .fillna("")
        .astype(str)
        .str.upper()
        .str.strip()
    )

    datos = datos[
        (datos["cc"] != "") &
        (datos["cc"] != "GLOBAL")
    ].copy()

    datos["country"] = datos["cc"].apply(
        obtener_nombre_pais
    )

    datos = datos.dropna(
        subset=["week_end"]
    )

    return datos


# =========================================================
# 13. CARGAR LOS DATOS EN EL PROGRAMA
# =========================================================

try:

    df = cargar_datos()

except Exception as error:

    st.error(
        f"Error al cargar los datos: {error}"
    )

    st.stop()


# =========================================================
# 14. SEPARAR ARTISTAS
# =========================================================

def separar_artistas(datos):

    resultado = datos.copy()

    resultado["artist"] = (
        resultado["artists"]
        .fillna("")
        .str.split("|", regex=False)
    )

    resultado = resultado.explode("artist")

    resultado["artist"] = (
        resultado["artist"]
        .astype(str)
        .str.strip()
    )

    resultado = resultado[
        resultado["artist"] != ""
    ].copy()

    return resultado


# =========================================================
# 15. AGRUPAR CANCIONES
# =========================================================

def agrupar_canciones(datos):

    resultado = (
        datos.groupby(
            ["track_id", "title", "artists"],
            as_index=False,
            dropna=False
        )
        .agg(
            streams=("streams", "sum"),
            mejor_posicion=("rank", "min")
        )
        .sort_values(
            "streams",
            ascending=False
        )
    )

    return resultado


# =========================================================
# 16. AGRUPAR ARTISTAS
# =========================================================

def agrupar_artistas(datos):

    canciones = agrupar_canciones(datos)

    artistas = separar_artistas(canciones)

    ranking = (
        artistas.groupby(
            "artist",
            as_index=False
        )["streams"]
        .sum()
        .sort_values(
            "streams",
            ascending=False
        )
    )

    return ranking


# =========================================================
# FIN DE LA PARTE 2/8
# =========================================================
# =========================================================
# 17. BUSCAR CANCIONES EN APPLE MUSIC
# =========================================================

@st.cache_data(
    ttl=86400,
    show_spinner=False
)
def buscar_cancion_itunes(
    titulo,
    artista,
    codigo_pais
):

    if not titulo or not artista:
        return None

    consulta = f"{titulo} {artista}"

    codigo_pais = str(codigo_pais).lower()

    paises_busqueda = []

    if (
        len(codigo_pais) == 2
        and codigo_pais.isalpha()
    ):
        paises_busqueda.append(codigo_pais)

    if "us" not in paises_busqueda:
        paises_busqueda.append("us")

    titulo_original = normalizar_texto(titulo)

    artista_original = normalizar_texto(artista)

    for pais_api in paises_busqueda:

        try:

            respuesta = requests.get(
                URL_ITUNES,
                params={
                    "term": consulta,
                    "entity": "song",
                    "limit": 10,
                    "country": pais_api
                },
                timeout=8
            )

            respuesta.raise_for_status()

            resultados = respuesta.json().get(
                "results",
                []
            )

            mejor_resultado = None
            mejor_puntuacion = 0

            for resultado in resultados:

                nombre = normalizar_texto(
                    resultado.get("trackName", "")
                )

                artista_api = normalizar_texto(
                    resultado.get("artistName", "")
                )

                similitud_titulo = SequenceMatcher(
                    None,
                    titulo_original,
                    nombre
                ).ratio()

                similitud_artista = SequenceMatcher(
                    None,
                    artista_original,
                    artista_api
                ).ratio()

                puntuacion = (
                    similitud_titulo * 0.65
                    + similitud_artista * 0.35
                )

                if puntuacion > mejor_puntuacion:

                    mejor_puntuacion = puntuacion
                    mejor_resultado = resultado

            if (
                mejor_resultado is not None
                and mejor_puntuacion >= 0.72
            ):

                return {
                    "url": mejor_resultado.get(
                        "trackViewUrl"
                    ),
                    "album": mejor_resultado.get(
                        "collectionName",
                        "No disponible"
                    ),
                    "artist": mejor_resultado.get(
                        "artistName",
                        artista
                    ),
                    "genre": mejor_resultado.get(
                        "primaryGenreName",
                        "No disponible"
                    ),
                    "release_date": mejor_resultado.get(
                        "releaseDate",
                        ""
                    ),
                    "country_catalog": pais_api.upper()
                }

        except (
            requests.RequestException,
            ValueError,
            TypeError
        ):

            continue

    return None


# =========================================================
# 18. CÓDIGOS DE CATÁLOGO DE APPLE
# =========================================================

def obtener_codigo_itunes(pais):

    codigo = str(pais).upper().strip()

    equivalencias = {
        "UK": "GB",
        "EL": "GR"
    }

    codigo = equivalencias.get(
        codigo,
        codigo
    )

    return codigo.lower()


# =========================================================
# 19. MENÚ LATERAL
# =========================================================

st.sidebar.title("🎧 MUSIC ANALYTICS 2026")

st.sidebar.caption("YOUR MUSIC WORLD")

st.sidebar.markdown("---")

pagina = st.sidebar.radio(
    "NAVEGACIÓN",
    [
        "🏠 Inicio",
        "🎵 Canciones",
        "🎤 Artistas",
        "🌍 Países",
        "📈 Evolución",
        "🔍 Análisis de datos"
    ]
)

st.sidebar.markdown("---")

st.sidebar.subheader("⚙️ Filtros")


# =========================================================
# 20. FILTRO DE PAÍSES
# =========================================================

paises_disponibles = sorted(
    df["country"].dropna().unique().tolist()
)

paises = ["Todos"] + paises_disponibles

pais = st.sidebar.selectbox(
    "Seleccionar país",
    paises
)


# =========================================================
# 21. FILTRO DE FECHAS
# =========================================================

fecha_min = df["week_end"].min().date()

fecha_max = df["week_end"].max().date()

fechas = st.sidebar.date_input(
    "Periodo de análisis",
    value=(fecha_min, fecha_max),
    min_value=fecha_min,
    max_value=fecha_max,
    format="DD/MM/YYYY"
)


# =========================================================
# 22. APLICAR FILTROS
# =========================================================

datos = df.copy()

if pais != "Todos":

    datos = datos[
        datos["country"] == pais
    ].copy()


if isinstance(fechas, (tuple, list)) and len(fechas) == 2:

    inicio, fin = fechas

    datos = datos[
        (datos["week_end"].dt.date >= inicio) &
        (datos["week_end"].dt.date <= fin)
    ].copy()

elif isinstance(fechas, (tuple, list)) and len(fechas) == 1:

    fecha = fechas[0]

    datos = datos[
        datos["week_end"].dt.date == fecha
    ].copy()


# =========================================================
# FIN DE LA PARTE 3/8
# =========================================================
# =========================================================
# 23. PÁGINA DE INICIO
# =========================================================

if pagina == "🏠 Inicio":

    mostrar_encabezado(
        "Resumen musical",
        "Tu panorama general del universo musical de Spotify.",
        "🎧"
    )

    if datos.empty:

        st.warning(
            "No hay datos disponibles para los filtros seleccionados."
        )

    else:

        ranking_canciones = agrupar_canciones(datos)

        ranking_artistas = agrupar_artistas(datos)

        total_canciones = datos["track_id"].nunique()

        total_artistas = ranking_artistas["artist"].nunique()

        total_reproducciones = datos["streams"].sum()

        total_paises = datos["cc"].nunique()

        # INDICADORES

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "🎵 Canciones",
            f"{total_canciones:,}"
        )

        col2.metric(
            "🎤 Artistas",
            f"{total_artistas:,}"
        )

        col3.metric(
            "▶️ Reproducciones",
            abreviar_numero(total_reproducciones)
        )

        col4.metric(
            "🌍 Países",
            f"{total_paises:,}"
        )

        st.markdown("---")

        # TOP CANCIONES Y ARTISTAS

        col1, col2 = st.columns(2)

        with col1:

            st.subheader(
                "🏆 Canciones más populares"
            )

            top_canciones = ranking_canciones.head(10)

            fig = px.bar(
                top_canciones.sort_values("streams"),
                x="streams",
                y="title",
                orientation="h",
                color="streams",
                color_continuous_scale=[
                    "#C4B5FD",
                    "#8B5CF6",
                    "#6D28D9"
                ],
                labels={
                    "streams": "Reproducciones",
                    "title": "Canción"
                },
                hover_data=["artists"]
            )

            fig.update_layout(
                template="plotly_dark",
                height=480,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                coloraxis_showscale=False
            )

            fig.update_xaxes(
                tickformat="~s"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with col2:

            st.subheader(
                "🌟 Artistas más escuchados"
            )

            top_artistas = ranking_artistas.head(10)

            fig = px.bar(
                top_artistas.sort_values("streams"),
                x="streams",
                y="artist",
                orientation="h",
                color="streams",
                color_continuous_scale=[
                    "#FBCFE8",
                    "#EC4899",
                    "#BE185D"
                ],
                labels={
                    "streams": "Reproducciones",
                    "artist": "Artista"
                }
            )

            fig.update_layout(
                template="plotly_dark",
                height=480,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                coloraxis_showscale=False
            )

            fig.update_xaxes(
                tickformat="~s"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )
            
        # =================================================
        # LISTA DE CANCIONES CON ENLACES A ITUNES
        # =================================================

        st.markdown("---")

        st.subheader("🎧 Escucha las canciones en iTunes")

        st.caption(
            "Selecciona una canción para abrirla directamente "
            "en el catálogo de iTunes."
        )

        if pais == "Todos":

            codigo_busqueda_itunes = "us"

        else:

            codigos_pais = df.loc[
                df["country"] == pais,
                "cc"
            ].dropna()

            if not codigos_pais.empty:

                codigo_busqueda_itunes = obtener_codigo_itunes(
                    codigos_pais.iloc[0]
                )

            else:

                codigo_busqueda_itunes = "us"

        canciones_itunes = ranking_canciones.head(10)

        enlaces_encontrados = 0

        with st.spinner("Buscando canciones en iTunes..."):

            for _, cancion in canciones_itunes.iterrows():

                resultado_itunes = buscar_cancion_itunes(
                    str(cancion["title"]),
                    str(cancion["artists"]),
                    codigo_busqueda_itunes
                )

                if (
                    resultado_itunes is not None
                    and resultado_itunes.get("url")
                ):

                    titulo = str(cancion["title"])
                    artista = str(cancion["artists"])

                    st.markdown(
                        f"- 🎧 [{titulo} — {artista}]"
                        f"({resultado_itunes['url']})"
                    )

                    enlaces_encontrados += 1

        if enlaces_encontrados == 0:

            st.info(
                "No se han encontrado enlaces disponibles "
                "para las canciones de este ranking."
            )

        st.markdown("---")

        # DISTRIBUCIÓN DE REPRODUCCIONES

        st.markdown("---")



        st.subheader(
            "🎼 Distribución de reproducciones"
        )

        # =================================================
        # GRÁFICO 1: DE 0 A 50 MILLONES
        # =================================================

        st.markdown(
            "#### 🎵 Canciones de 0 a 50 millones"
        )

        canciones_hasta_50 = ranking_canciones[
            (ranking_canciones["streams"] >= 0) &
            (ranking_canciones["streams"] <= 50_000_000)
        ].copy()

        if not canciones_hasta_50.empty:

            canciones_hasta_50["Intervalo"] = pd.cut(
                canciones_hasta_50["streams"],
                bins=[
                    0, 5_000_000, 10_000_000,
                    20_000_000, 30_000_000,
                    40_000_000, 50_000_000
                ],
                labels=[
                    "0-5 M", "5-10 M", "10-20 M",
                    "20-30 M", "30-40 M", "40-50 M"
                ],
                include_lowest=True
            )

            distribucion_50 = (
                canciones_hasta_50["Intervalo"]
                .value_counts(sort=False)
                .reset_index()
            )

            distribucion_50.columns = [
                "Intervalo",
                "Canciones"
            ]

            fig = px.pie(
                distribucion_50,
                names="Intervalo",
                values="Canciones",
                hole=0,
                color_discrete_sequence=[
                    "#A855F7", "#C084FC", "#818CF8",
                    "#38BDF8", "#2DD4BF", "#EC4899"
                ]
            )

            fig.update_traces(
                textposition="inside",
                textinfo="label+percent",
                textfont=dict(
                    color="white",
                    size=13
                )
            )

            fig.update_layout(
                template="plotly_dark",
                height=500,
                paper_bgcolor="#171126",
                plot_bgcolor="#171126",
                font=dict(color="white"),
                legend=dict(
                    font=dict(color="white"),
                    title_font=dict(color="white")
                ),
                legend_title="Intervalos"
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={
                    "displayModeBar": True,
                    "responsive": True
                }
            )

        else:

            st.info("No hay canciones en este intervalo.")

        st.markdown("---")

        # =================================================
        # GRÁFICO 2: MÁS DE 50 MILLONES
        # =================================================

        st.markdown(
            "#### 🚀 Canciones de más de 50 millones"
        )

        canciones_mas_50 = ranking_canciones[
            ranking_canciones["streams"] > 50_000_000
        ].copy()

        if not canciones_mas_50.empty:

            canciones_mas_50["Intervalo"] = pd.cut(
                canciones_mas_50["streams"],
                bins=[
                    50_000_000,
                    100_000_000,
                    200_000_000,
                    300_000_000,
                    500_000_000,
                    float("inf")
                ],
                labels=[
                    "50-100 M",
                    "100-200 M",
                    "200-300 M",
                    "300-500 M",
                    "Más de 500 M"
                ]
            )

            distribucion_mas_50 = (
                canciones_mas_50["Intervalo"]
                .value_counts(sort=False)
                .reset_index()
            )

            distribucion_mas_50.columns = [
                "Intervalo",
                "Canciones"
            ]

            fig = px.pie(
                distribucion_mas_50,
                names="Intervalo",
                values="Canciones",
                hole=0,
                color_discrete_sequence=[
                    "#F9A8D4",
                    "#EC4899",
                    "#DB2777",
                    "#BE185D",
                    "#831843"
                ]
            )

            fig.update_traces(
                textposition="inside",
                textinfo="label+percent",
                textfont=dict(
                    color="white",
                    size=13
                )
            )

            fig.update_layout(
                template="plotly_dark",
                height=500,
                paper_bgcolor="#171126",
                plot_bgcolor="#171126",
                font=dict(color="white"),
                legend=dict(
                    font=dict(color="white"),
                    title_font=dict(color="white")
                ),
                legend_title="Intervalos"
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={
                    "displayModeBar": True,
                    "responsive": True
                }
            )

        else:

            st.info(
                "No hay canciones con más de 50 millones."
            )


        # TABLA DESTACADA

        st.markdown("---")

        st.subheader(
            "📋 Canciones destacadas"
        )

        tabla = ranking_canciones.head(10)[
            [
                "title",
                "artists",
                "streams",
                "mejor_posicion"
            ]
        ].copy()

        tabla.columns = [
            "Canción",
            "Artistas",
            "Reproducciones globales",
            "Mejor posición"
        ]

        tabla = abreviar_columna(
            tabla,
            "Reproducciones globales"
        )

        st.dataframe(
            tabla,
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# FIN DE LA PARTE 4/8
# =========================================================
# =========================================================
# 24. PÁGINA DE CANCIONES
# =========================================================


elif pagina == "🎵 Canciones":

    mostrar_encabezado(
        "Ranking de canciones",
        "Descubre los temas que dominan las reproducciones en Spotify.",
        "🎵"
    )

    if datos.empty:

        st.warning("No hay datos disponibles.")

    else:

        busqueda = st.text_input(
            "🔎 Buscar canción o artista",
            placeholder="Escribe el nombre de una canción o artista..."
        )

        canciones = datos.copy()

        if busqueda:

            canciones = canciones[
                canciones["title"].str.contains(
                    busqueda,
                    case=False,
                    na=False,
                    regex=False
                )
                |
                canciones["artists"].str.contains(
                    busqueda,
                    case=False,
                    na=False,
                    regex=False
                )
            ]

        ranking = agrupar_canciones(canciones)

        # =================================================
        # TRES PAÍSES QUE MÁS ESCUCHAN CADA CANCIÓN
        # =================================================

        reproducciones_por_pais = (
            df.groupby(
                ["track_id", "country"],
                as_index=False
            )["streams"]
            .sum()
        )

        reproducciones_por_pais = (
            reproducciones_por_pais.sort_values(
                "streams",
                ascending=False
            )
        )

        top_paises_canciones = (
            reproducciones_por_pais.groupby(
                "track_id"
            )
            .head(3)
        )

        paises_por_cancion = (
            top_paises_canciones.groupby("track_id")["country"]
            .apply(lambda x: ", ".join(x))
            .to_dict()
        )

        ranking["Países principales"] = (
            ranking["track_id"]
            .map(paises_por_cancion)
            .fillna("Sin datos")
        )

        if ranking.empty:

            st.warning("No se encontraron canciones.")

        else:

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Canciones encontradas",
                f"{len(ranking):,}"
            )

            col2.metric(
                "Reproducciones",
                abreviar_numero(ranking["streams"].sum())
            )

            col3.metric(
                "Canción líder",
                ranking.iloc[0]["title"][:25]
            )

            st.markdown("---")

            st.subheader("🏆 TOP 20 canciones")

            top20 = ranking.head(20).copy()

            fig = px.bar(
                top20.sort_values("streams"),
                x="streams",
                y="title",
                orientation="h",
                color="streams",
                color_continuous_scale=[
                    "#A5F3FC",
                    "#06B6D4",
                    "#155E75"
                ],
                labels={
                    "streams": "Reproducciones",
                    "title": "Canción"
                },
                hover_data=["artists"]
            )

            fig.update_layout(
                template="plotly_dark",
                height=650,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                coloraxis_showscale=False
            )

            fig.update_xaxes(tickformat="~s")

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # =================================================
            # LISTA DE CANCIONES CON ENLACES A ITUNES
            # =================================================

            st.markdown("---")

            st.subheader("🎧 Escucha las canciones en iTunes")

            st.caption(
                "Selecciona una canción para abrirla directamente "
                "en el catálogo de iTunes."
            )

            if pais == "Todos":

                codigo_busqueda_itunes = "us"

            else:

                codigos_pais = df.loc[
                    df["country"] == pais,
                    "cc"
                ].dropna()

                if not codigos_pais.empty:

                    codigo_busqueda_itunes = obtener_codigo_itunes(
                        codigos_pais.iloc[0]
                    )

                else:

                    codigo_busqueda_itunes = "us"

            canciones_itunes = ranking.head(10)

            enlaces_encontrados = 0

            with st.spinner("Buscando canciones en iTunes..."):

                for _, cancion in canciones_itunes.iterrows():

                    resultado_itunes = buscar_cancion_itunes(
                        str(cancion["title"]),
                        str(cancion["artists"]),
                        codigo_busqueda_itunes
                    )

                    if (
                        resultado_itunes is not None
                        and resultado_itunes.get("url")
                    ):

                        titulo = str(cancion["title"])
                        artista = str(cancion["artists"])

                        st.markdown(
                            f"- 🎧 [{titulo} — {artista}]"
                            f"({resultado_itunes['url']})"
                        )

                        enlaces_encontrados += 1

            if enlaces_encontrados == 0:

                st.info(
                    "No se han encontrado enlaces disponibles "
                    "para las canciones de este ranking."
                )

            st.markdown("---")


            st.subheader("🍩 Peso de las canciones más populares")

            top10 = ranking.head(10).copy()

            fig = px.pie(
                top10,
                names="title",
                values="streams",
                hole=0.55,
                color_discrete_sequence=px.colors.qualitative.Bold
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent"
            )

            fig.update_layout(
                template="plotly_dark",
                height=500,
                paper_bgcolor="#171126",
                plot_bgcolor="#171126",
                font=dict(
                    color="#FFFFFF",
                    family="Outfit"
                ),
                legend=dict(
                    title=dict(
                        text="Canciones",
                        font=dict(color="#FFFFFF")
                    ),
                    font=dict(
                        color="#FFFFFF",
                        size=12
                    ),
                    bgcolor="rgba(0,0,0,0)"
                )
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={
                    "displayModeBar": True,
                    "displaylogo": False
                }
            )


            st.markdown("---")

            st.subheader("📋 Clasificación de canciones")

            tabla = ranking.head(100)[
                [
                    "title",
                    "artists",
                    "streams",
                    "mejor_posicion",
                    "Países principales"
                ]
            ].copy()

            tabla.columns = [
                "Canción",
                "Artistas",
                "Reproducciones globales",
                "Mejor posición",
                "Top 3 países"
            ]

            tabla = abreviar_columna(
                tabla,
                "Reproducciones globales"
            )

            st.dataframe(
                tabla,
                use_container_width=True,
                hide_index=True
            )

# =========================================================
# 25. PÁGINA DE ARTISTAS
# =========================================================

elif pagina == "🎤 Artistas":

    mostrar_encabezado(
        "Universo de artistas",
        "Descubre quiénes dominan el panorama musical en Spotify.",
        "🎤"
    )

    if datos.empty:

        st.warning("No hay datos disponibles.")

    else:

        artistas = agrupar_artistas(datos)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Artistas analizados",
            f"{len(artistas):,}"
        )

        col2.metric(
            "Reproducciones totales",
            abreviar_numero(artistas["streams"].sum())
        )

        col3.metric(
            "Artista líder",
            artistas.iloc[0]["artist"][:25]
        )

        st.markdown("---")

        st.subheader("🏆 TOP 20 artistas")

        top20_artistas = artistas.head(20).copy()

        fig = px.bar(
            top20_artistas.sort_values("streams"),
            x="streams",
            y="artist",
            orientation="h",
            color="streams",
            color_continuous_scale=[
                "#FDE68A",
                "#F59E0B",
                "#B45309"
            ],
            labels={
                "streams": "Reproducciones",
                "artist": "Artista"
            }
        )

        fig.update_layout(
            template="plotly_dark",
            height=650,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False
        )

        fig.update_xaxes(tickformat="~s")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.markdown("---")


        st.subheader("🍩 Distribución de reproducciones")

        top10_artistas = artistas.head(10).copy()

        fig = px.pie(
            top10_artistas,
            names="artist",
            values="streams",
            hole=0.5,
            color_discrete_sequence=px.colors.qualitative.Vivid
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent"
        )

        fig.update_layout(
            template="plotly_dark",
            height=500,
            paper_bgcolor="#171126",
            plot_bgcolor="#171126",
            font=dict(
                color="#FFFFFF",
                family="Outfit"
            ),
            legend=dict(
                font=dict(
                    color="#FFFFFF",
                    size=12
                ),
                bgcolor="rgba(0,0,0,0)"
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                "displayModeBar": True,
                "displaylogo": False
            }
        )

        st.markdown("---")


        st.subheader("📋 Clasificación de artistas")

        tabla = artistas.head(100).copy()

        tabla.columns = [
            "Artista",
            "Reproducciones globales"
        ]

        tabla = abreviar_columna(
            tabla,
            "Reproducciones globales"
        )

        st.dataframe(
            tabla,
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# FIN DE LA PARTE 5/8
# =========================================================
# =========================================================
# 26. PÁGINA DE PAÍSES
# =========================================================

elif pagina == "🌍 Países":

    mostrar_encabezado(
        "Música alrededor del mundo",
        "Compara el consumo musical entre diferentes países.",
        "🌍"
    )

    st.info(
        "Esta sección utiliza todos los países disponibles, "
        "manteniendo el periodo de fechas seleccionado. "
        "Los resultados se calculan teniendo en cuenta "
        "la frecuencia de registros de cada país."
    )

    # MANTENER EL FILTRO DE FECHAS
    # IGNORAR EL FILTRO DE PAÍS

    datos_paises = df.copy()

    if isinstance(fechas, (tuple, list)) and len(fechas) == 2:

        inicio, fin = fechas

        datos_paises = datos_paises[
            (datos_paises["week_end"].dt.date >= inicio) &
            (datos_paises["week_end"].dt.date <= fin)
        ].copy()

    elif isinstance(fechas, (tuple, list)) and len(fechas) == 1:

        fecha = fechas[0]

        datos_paises = datos_paises[
            datos_paises["week_end"].dt.date == fecha
        ].copy()

    if datos_paises.empty:

        st.warning("No hay datos disponibles para este periodo.")

    else:

        # =================================================
        # NORMALIZAR LA FRECUENCIA DE REGISTROS
        # =================================================

        # Se calcula primero el promedio de reproducciones
        # por semana disponible para cada país y canción.
        # Así se evita que los países con más semanas
        # registradas acumulen artificialmente más streams.

        datos_paises = datos_paises.copy()

        datos_paises["semana"] = (
            datos_paises["week_end"]
            .dt.to_period("W")
        )

        semanas_por_pais = (
            datos_paises.groupby("cc")["semana"]
            .nunique()
            .rename("semanas_registradas")
        )

        # Agrupar por país, canción y semana.

        reproducciones_semanales = (
            datos_paises.groupby(
                ["cc", "country", "track_id", "semana"],
                as_index=False
            )["streams"]
            .sum()
        )

        # Calcular el promedio semanal de cada canción
        # dentro de cada país.

        reproducciones_normalizadas = (
            reproducciones_semanales.groupby(
                ["cc", "country", "track_id"],
                as_index=False
            )["streams"]
            .mean()
        )

        # Sumar los promedios de las canciones de cada país.

        ranking_paises = (
            reproducciones_normalizadas.groupby(
                ["cc", "country"],
                as_index=False
            )["streams"]
            .sum()
            .sort_values(
                "streams",
                ascending=False
            )
        )

        ranking_paises = ranking_paises.merge(
            semanas_por_pais.reset_index(),
            on="cc",
            how="left"
        )

        # =================================================
        # INDICADORES
        # =================================================

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Países analizados",
            f"{len(ranking_paises):,}"
        )

        col2.metric(
            "Reproducciones normalizadas",
            abreviar_numero(ranking_paises["streams"].sum())
        )

        col3.metric(
            "País líder según el promedio",
            ranking_paises.iloc[0]["country"]
        )

        st.caption(
            "Los valores representan una estimación normalizada "
            "a partir de los registros semanales disponibles. "
            "No son reproducciones totales reales de cada país."
        )

        st.markdown("---")

        # =================================================
        # TOP 20 PAÍSES
        # =================================================

        st.subheader("🏆 TOP 20 países")

        top_paises = ranking_paises.head(20).copy()

        fig = px.bar(
            top_paises.sort_values("streams"),
            x="streams",
            y="country",
            orientation="h",
            color="streams",
            color_continuous_scale=[
                "#BBF7D0",
                "#10B981",
                "#065F46"
            ],
            labels={
                "streams": "Reproducciones normalizadas",
                "country": "País"
            }
        )

        fig.update_layout(
            template="plotly_dark",
            height=650,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False
        )

        fig.update_xaxes(tickformat="~s")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # =================================================
        # COMPARACIÓN DE LOS 10 PRIMEROS
        # =================================================

        st.markdown("---")

        st.subheader(
            "📊 Comparación de los 10 principales países"
        )

        comparacion = ranking_paises.head(10).copy()

        fig = px.bar(
            comparacion,
            x="country",
            y="streams",
            color="country",
            color_discrete_sequence=px.colors.qualitative.Bold,
            labels={
                "country": "País",
                "streams": "Reproducciones normalizadas"
            }
        )

        fig.update_layout(
            template="plotly_dark",
            height=450,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False
        )

        fig.update_yaxes(tickformat="~s")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # =================================================
        # SEMANAS REGISTRADAS
        # =================================================

        st.markdown("---")

        # =================================================
        # TABLA COMPLETA
        # =================================================

        st.markdown("---")

        st.subheader(
            "📋 Clasificación completa de países"
        )

        tabla = ranking_paises[
            [
                "country",
                "cc",
                "streams",
            
            ]
        ].copy()

        tabla.columns = [
            "País",
            "Código",
            "Reproducciones normalizadas",
    
        ]

        tabla = abreviar_columna(
            tabla,
            "Reproducciones normalizadas"
        )

        st.dataframe(
            tabla,
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# FIN DE LA PARTE 6/8
# =========================================================
# =========================================================
# 27. PÁGINA DE EVOLUCIÓN
# =========================================================

elif pagina == "📈 Evolución":

    mostrar_encabezado(
        "Evolución musical",
        "Descubre cómo cambian las reproducciones con el tiempo.",
        "📈"
    )

    if datos.empty:

        st.warning("No hay datos disponibles.")

    else:

        evolucion = (
            datos.groupby(
                pd.Grouper(
                    key="week_end",
                    freq="ME"
                )
            )["streams"]
            .sum()
            .reset_index()
            .sort_values("week_end")
        )

        evolucion = evolucion[
            evolucion["streams"] > 0
        ].copy()
        evolucion["mes_anyo"] = (
        evolucion["week_end"].dt.strftime("%m/%Y")
        )


        if evolucion.empty:

            st.warning("No hay datos suficientes.")

        else:

            total = evolucion["streams"].sum()
            promedio = evolucion["streams"].mean()

            mes_maximo = evolucion.loc[
                evolucion["streams"].idxmax()
            ]

            # INDICADORES

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Reproducciones",
                abreviar_numero(total)
            )

            col2.metric(
                "Media mensual",
                abreviar_numero(promedio)
            )

            col3.metric(
                "Mes más popular",
                mes_maximo["week_end"].strftime("%m/%Y")
            )

            st.markdown("---")

            # GRÁFICO DE ÁREA

            st.subheader(
                "🌊 Evolución de las reproducciones"
            )

            fig = px.area(
                evolucion,
                x="mes_anyo",
                y="streams",
                color_discrete_sequence=["#A855F7"],
                labels={
                    "mes_anyo": "Mes",
                    "streams": "Reproducciones"
                }
            )

            fig.update_traces(
                line=dict(
                    color="#C084FC",
                    width=3
                ),
                fillcolor="rgba(168,85,247,0.25)"
            )

            fig.update_layout(
                template="plotly_dark",
                height=450,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )

            fig.update_yaxes(tickformat="~s")

            fig.update_xaxes(
                tickangle=-45
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # GRÁFICO DE BARRAS

            st.markdown("---")

            st.subheader(
                "📊 Comparación mensual"
            )

            fig = px.bar(
                evolucion,
                x="mes_anyo",
                y="streams",
                color="streams",
                color_continuous_scale=[
                    "#FBCFE8",
                    "#EC4899",
                    "#9D174D"
                ],
                labels={
                    "mes_anyo": "Mes",
                    "streams": "Reproducciones"
                }
            )

            fig.update_layout(
                template="plotly_dark",
                height=400,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                coloraxis_showscale=False
            )

            fig.update_yaxes(tickformat="~s")

            fig.update_xaxes(
                tickangle=-45
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # TABLA

            st.markdown("---")

            st.subheader(
                "📋 Evolución mensual"
            )

            tabla = evolucion[['week_end', 'streams']].copy()

            tabla["week_end"] = (
                tabla["week_end"].dt.strftime("%m/%Y")
            )

            tabla.columns = [
                "Mes",
                "Reproducciones globales"
            ]

            tabla = abreviar_columna(
                tabla,
                "Reproducciones globales"
            )

            st.dataframe(
                tabla,
                use_container_width=True,
                hide_index=True
            )




# =========================================================
# 28. ANÁLISIS EXPLORATORIO DE DATOS
# =========================================================

elif pagina == "🔍 Análisis de datos":

    mostrar_encabezado(
        "Laboratorio de datos",
        "Explora las características y distribución de los datos.",
        "🔬"
    )

    if datos.empty:

        st.warning("No hay datos disponibles.")

    else:

        # =================================================
        # INDICADORES
        # =================================================

        canciones = datos["track_id"].nunique()

        artistas = agrupar_artistas(datos)["artist"].nunique()

        paises_analizados = datos["cc"].nunique()

        registros = len(datos)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Registros",
            f"{registros:,}"
        )

        col2.metric(
            "Canciones",
            f"{canciones:,}"
        )

        col3.metric(
            "Artistas",
            f"{artistas:,}"
        )

        col4.metric(
            "Países",
            f"{paises_analizados:,}"
        )

        st.markdown("---")

        st.subheader(
            "📅 Periodo analizado"
        )

        col1, col2 = st.columns(2)

        col1.metric(
         "Primera fecha",
         datos["week_end"].min().strftime("%d/%m/%Y")
        )

        col2.metric(
            "Última fecha",
            datos["week_end"].max().strftime("%d/%m/%Y")
        )

        # =================================================
        # GRÁFICO 1: ARTISTAS MÁS ESCUCHADOS
        # =================================================


        st.subheader(
            "🎤 Distribución de los artistas más escuchados"
        )

        ranking_artistas_eda = agrupar_artistas(datos)

        top10_artistas_eda = ranking_artistas_eda.head(10).copy()

        if not top10_artistas_eda.empty:

            fig = px.pie(
                top10_artistas_eda,
                names="artist",
                values="streams",
                hole=0.5,
                color_discrete_sequence=[
                    "#A855F7",
                    "#EC4899",
                    "#38BDF8",
                    "#34D399",
                    "#FBBF24",
                    "#FB7185",
                    "#818CF8",
                    "#2DD4BF",
                    "#F472B6",
                    "#C084FC"
                ],
                labels={
                    "artist": "Artista",
                    "streams": "Reproducciones"
                }
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent"
            )

            fig.update_layout(
                template="plotly_dark",
                height=480,
                paper_bgcolor="#171126",
                plot_bgcolor="#171126",
                font=dict(
                    color="#FFFFFF",
                    family="Outfit"
                ),
                legend=dict(
                    title=dict(
                        text="Artistas",
                        font=dict(color="#FFFFFF")
                    ),
                    font=dict(
                        color="#FFFFFF",
                        size=12
                    ),
                    bgcolor="rgba(0,0,0,0)"
                )
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={
                    "displayModeBar": True,
                    "displaylogo": False
                }
            )

            st.caption(
                "Distribución de las reproducciones entre "
                "los diez artistas más escuchados."
            )

        st.markdown("---")

        # =================================================
        # GRÁFICO 2: DISTRIBUCIÓN DE POSICIONES
        # =================================================

        st.subheader(
            "🎯 Distribución de canciones según su mejor posición"
        )

        posiciones_canciones = (
            datos.groupby(
                ["track_id", "title"],
                as_index=False
            )
            .agg(
                mejor_posicion=("rank", "min")
            )
        )

        posiciones_canciones = posiciones_canciones.dropna(
            subset=["mejor_posicion"]
        )

        posiciones_canciones = posiciones_canciones[
            posiciones_canciones["mejor_posicion"] > 0
        ].copy()

        if not posiciones_canciones.empty:

            posiciones_canciones["grupo"] = pd.cut(
                posiciones_canciones["mejor_posicion"],
                bins=[
                    0,
                    10,
                    25,
                    50,
                    100,
                    float("inf")
                ],
                labels=[
                    "1-10",
                    "11-25",
                    "26-50",
                    "51-100",
                    "Más de 100"
                ]
            )

            distribucion_posiciones = (
                posiciones_canciones["grupo"]
                .value_counts(sort=False)
                .reindex([
                    "1-10",
                    "11-25",
                    "26-50",
                    "51-100",
                    "Más de 100"
                ], fill_value=0)
                .rename_axis("Posición")
                .reset_index(name="Canciones")
            )

            fig = px.bar(
                distribucion_posiciones,
                x="Posición",
                y="Canciones",
                color="Canciones",
                color_continuous_scale=[
                    "#C4B5FD",
                    "#A855F7",
                    "#EC4899"
                ],
                text="Canciones",
                labels={
                    "Posición": "Mejor posición alcanzada",
                    "Canciones": "Número de canciones"
                }
            )

            fig.update_traces(
                textposition="outside"
            )

            fig.update_layout(
                template="plotly_dark",
                height=450,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                coloraxis_showscale=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.caption(
                "Número de canciones diferentes agrupadas "
                "según la mejor posición que han alcanzado "
                "en los rankings."
            )

        else:

            st.info(
                "No hay posiciones disponibles para realizar "
                "este análisis."
            )

        st.markdown("---")


        # =================================================
        # GRÁFICO 3: ACTIVIDAD MUSICAL POR MESES
        # =================================================

        st.subheader(
            "📅 Actividad musical por meses"
        )

        actividad_mensual = (
            datos.groupby(
                pd.Grouper(
                    key="week_end",
                    freq="ME"
                )
            )["streams"]
            .sum()
            .reset_index()
            .sort_values("week_end")
        )

        actividad_mensual = actividad_mensual[
            actividad_mensual["streams"] > 0
        ].copy()

        if not actividad_mensual.empty:

            actividad_mensual["mes"] = (
                actividad_mensual["week_end"]
                .dt.strftime("%m/%Y")
            )

            fig = px.bar(
                actividad_mensual,
                x="mes",
                y="streams",
                color="streams",
                color_continuous_scale=[
                    "#FBCFE8",
                    "#EC4899",
                    "#BE185D"
                ],
                labels={
                    "mes": "Mes",
                    "streams": "Reproducciones"
                }
            )

            fig.update_layout(
                template="plotly_dark",
                height=450,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                coloraxis_showscale=False
            )

            fig.update_yaxes(
                tickformat="~s"
            )

            fig.update_xaxes(
                tickangle=-45
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.caption(
                "Evolución de las reproducciones acumuladas "
                "durante cada mes del periodo seleccionado."
            )

        else:

            st.info(
                "No hay datos suficientes para mostrar "
                "la actividad musical mensual."
            )

        # =================================================
        # PERIODO ANALIZADO
        # =================================================

        st.markdown("---")



# =========================================================
# FIN DE LA PARTE 7/8
# =========================================================


# =========================================================
# 29. MENSAJES DE DATOS VACÍOS
# =========================================================

if datos.empty and pagina != "🌍 Países":

    st.warning(
        "No hay datos disponibles para los filtros seleccionados."
    )


# =========================================================
# 30. EXPORTACIÓN DE DATOS
# =========================================================

st.markdown("---")

mostrar_encabezado(
    "Exportar información",
    "Descarga tus resultados para analizarlos posteriormente.",
    "📥"
)

if not datos.empty:

    # DATOS FILTRADOS

    csv = datos.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Descargar datos filtrados",
        data=csv,
        file_name="music_analytics_datos.csv",
        mime="text/csv",
        use_container_width=True
    )

    # RANKING DE CANCIONES

    resumen_canciones = agrupar_canciones(datos)

    csv_canciones = resumen_canciones.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="🎵 Descargar ranking de canciones",
        data=csv_canciones,
        file_name="ranking_canciones.csv",
        mime="text/csv",
        use_container_width=True
    )

    # RANKING DE ARTISTAS

    resumen_artistas = agrupar_artistas(datos)

    csv_artistas = resumen_artistas.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="🎤 Descargar ranking de artistas",
        data=csv_artistas,
        file_name="ranking_artistas.csv",
        mime="text/csv",
        use_container_width=True
    )

    # RANKING DE PAÍSES

    # Se utiliza la misma normalización semanal
    # que en la página de países.

    datos_exportacion_paises = datos.copy()

    datos_exportacion_paises["semana"] = (
        datos_exportacion_paises["week_end"]
        .dt.to_period("W")
    )

    reproducciones_semanales = (
        datos_exportacion_paises.groupby(
            ["cc", "country", "track_id", "semana"],
            as_index=False
        )["streams"]
        .sum()
    )

    reproducciones_normalizadas = (
        reproducciones_semanales.groupby(
            ["cc", "country", "track_id"],
            as_index=False
        )["streams"]
        .mean()
    )

    resumen_paises = (
        reproducciones_normalizadas.groupby(
            ["cc", "country"],
            as_index=False
        )["streams"]
        .sum()
        .sort_values(
            "streams",
            ascending=False
        )
    )

    csv_paises = resumen_paises.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="🌍 Descargar ranking de países normalizado",
        data=csv_paises,
        file_name="ranking_paises_normalizado.csv",
        mime="text/csv",
        use_container_width=True
    )


# =========================================================
# 31. PIE DE PÁGINA
# =========================================================

st.markdown("---")

st.title("🎧 MUSIC ANALYTICS 2026")

st.caption(
    "🎵 🎤 🌍"
)

st.write(
    "Proyecto desarrollado con Python, Pandas, "
    "Plotly y Streamlit."
    "  Fuente de los datos: ZENODO"
)

st.caption(
    "DATA · MUSIC · VISUALIZATION"
)

# =========================================================
# FIN DEL PROYECTO
# =========================================================