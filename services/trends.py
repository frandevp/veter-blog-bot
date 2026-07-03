import requests
import random
import json
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

HISTORIAL_PATH = Path(__file__).parent.parent / "historial.json"


def cargar_historial() -> list:
    if HISTORIAL_PATH.exists():
        return json.loads(HISTORIAL_PATH.read_text(encoding="utf-8"))
    return []


def guardar_en_historial(keyword: str):
    historial = cargar_historial()
    if keyword not in historial:
        historial.append(keyword)
        HISTORIAL_PATH.write_text(json.dumps(historial, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[historial] guardado: {keyword}")

# palabras clave para filtrar tendencias relevantes
PALABRAS_MASCOTA = [
    "perro", "gato", "mascota", "veterinario", "cachorro", "felino", "canino",
    "animal", "pienso", "pulga", "garrapata", "vacuna", "esteriliz", "castrar",
    "raza", "adopcion", "adoptar", "refugio", "hámster", "conejo", "loro",
    "pájaro", "reptil", "acuario", "pez", "leishmaniasis", "parásito"
]

# temas por temporada (fallback inteligente)
TEMAS_TEMPORADA = {
    1:  ["cuidados del perro en invierno", "gripe felina síntomas y tratamiento"],
    2:  ["vacunas obligatorias perros España 2025", "adopción responsable de mascotas"],
    3:  ["pulgas y garrapatas primavera prevención", "alergia primaveral en perros"],
    4:  ["parasitos externos en perros primavera", "viajes con mascotas semana santa"],
    5:  ["leishmaniasis perros temporada mosquitos", "calor y mascotas primeros cuidados"],
    6:  ["golpe de calor en perros síntomas", "viaje de verano con perro o gato"],
    7:  ["cuidados mascotas verano calor extremo", "playas que admiten perros Málaga"],
    8:  ["hidratación perros verano", "proteger patas del perro en asfalto caliente"],
    9:  ["vuelta al cole y mascotas ansiedad separación", "garrapatas final verano"],
    10: ["alimentación gato en otoño", "preparar al perro para el frío"],
    11: ["navidad alimentos peligrosos para mascotas", "perros y pirotecnia miedo"],
    12: ["año nuevo y fuegos artificiales perros", "regalo de mascota en navidad responsabilidad"],
}

# fuentes RSS de noticias mascotas España
RSS_FEEDS = [
    "https://trends.google.es/trending/rss?geo=ES",
    "https://www.20minutos.es/rss/mascotas/",
    "https://www.lavanguardia.com/rss/vida/mascotas.xml",
]


def _buscar_en_rss(url: str) -> list[str]:
    try:
        resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
        root = ET.fromstring(resp.content)
        titulos = []
        for item in root.iter("item"):
            title = item.find("title")
            if title is not None and title.text:
                titulos.append(title.text.strip())
        return titulos
    except Exception as e:
        print(f"[trends] RSS {url} falló: {e}")
        return []


def _es_relevante(titulo: str) -> bool:
    t = titulo.lower()
    return any(p in t for p in PALABRAS_MASCOTA)


def _ya_usado(keyword: str, historial: list) -> bool:
    kw = keyword.lower()
    return any(kw == h.lower() for h in historial)


def obtener_keyword() -> str:
    historial = cargar_historial()
    print(f"[historial] {len(historial)} temas ya usados")

    # 1. intentar Google Trends RSS España
    print("[trends] consultando Google Trends RSS...")
    titulos = _buscar_en_rss(RSS_FEEDS[0])
    relevantes = [t for t in titulos if _es_relevante(t) and not _ya_usado(t, historial)]
    if relevantes:
        elegido = relevantes[0]
        print(f"[trends] keyword de Google Trends: {elegido}")
        return elegido

    # 2. intentar feeds de noticias mascotas
    print("[trends] probando feeds de noticias...")
    for feed in RSS_FEEDS[1:]:
        titulos = _buscar_en_rss(feed)
        candidatos = [t for t in titulos[:5] if not _ya_usado(t, historial)]
        if candidatos:
            elegido = random.choice(candidatos)
            print(f"[trends] keyword de noticias: {elegido}")
            return elegido

    # 3. fallback por temporada (filtrando usados)
    mes = datetime.now().month
    temas = TEMAS_TEMPORADA.get(mes, ["cuidados básicos de mascotas"])
    disponibles = [t for t in temas if not _ya_usado(t, historial)]
    if not disponibles:
        # si todos los de este mes están usados, buscar en otros meses
        todos = [t for temas_mes in TEMAS_TEMPORADA.values() for t in temas_mes]
        disponibles = [t for t in todos if not _ya_usado(t, historial)]
    if not disponibles:
        disponibles = temas  # si se agotaron todos, repetir
        print("[historial] todos los temas de temporada ya usados, reusando")
    elegido = random.choice(disponibles)
    print(f"[trends] usando tema de temporada (mes {mes}): {elegido}")
    return elegido
