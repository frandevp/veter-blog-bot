import requests
from requests.auth import HTTPBasicAuth


TERMINOS_FALLBACK = ["veterinarian dog", "pet cat", "veterinary clinic", "happy dog", "cat healthy"]


def _keyword_a_termino(keyword: str) -> str:
    # traduce términos comunes al inglés para Pexels
    traducciones = {
        "perro": "dog", "gato": "cat", "mascota": "pet", "veterinario": "veterinarian",
        "cachorro": "puppy", "vacuna": "vaccine pet", "pulga": "dog flea", "garrapata": "tick dog",
        "calor": "dog summer heat", "navidad": "christmas pet", "adopcion": "pet adoption",
        "alimentacion": "pet food", "esteriliz": "veterinary clinic", "leishmaniasis": "sick dog",
        "parásito": "dog parasite", "raza": "dog breed", "pienso": "dog food",
    }
    kw = keyword.lower()
    for es, en in traducciones.items():
        if es in kw:
            return en
    return "veterinarian pet"


def buscar_foto(pexels_key: str, keyword: str, pexels_query: str = None, offset: int = 0) -> dict | None:
    termino = pexels_query if pexels_query else _keyword_a_termino(keyword)
    print(f"[photos] buscando foto en Pexels: '{termino}' (offset {offset})")

    url = "https://api.pexels.com/v1/search"
    headers = {"Authorization": pexels_key}
    params = {"query": termino, "per_page": 10, "orientation": "landscape"}

    try:
        resp = requests.get(url, headers=headers, params=params, timeout=15)
        resp.raise_for_status()
        fotos = resp.json().get("photos", [])
        if fotos:
            idx = min(offset, len(fotos) - 1)
            foto = fotos[idx]
            print(f"[photos] foto encontrada: {foto['url']}")
            return foto
    except Exception as e:
        print(f"[photos] error buscando foto: {e}")

    return None


def subir_foto_a_wordpress(wp_cfg: dict, foto: dict, titulo_post: str) -> int | None:
    """Descarga la foto de Pexels y la sube a la biblioteca de medios de WordPress.
    Devuelve el media ID o None si falla."""
    try:
        img_url = foto["src"]["large2x"]
        print(f"[photos] descargando imagen...")
        img_resp = requests.get(img_url, timeout=30)
        img_resp.raise_for_status()

        nombre_archivo = f"{titulo_post[:40].lower().replace(' ', '-')}.jpg"
        nombre_archivo = "".join(c for c in nombre_archivo if c.isalnum() or c in "-_.")

        auth = HTTPBasicAuth(wp_cfg["username"], wp_cfg["app_password"])
        upload_url = wp_cfg["url"].rstrip("/") + "/wp-json/wp/v2/media"

        headers = {
            "Content-Disposition": f'attachment; filename="{nombre_archivo}"',
            "Content-Type": "image/jpeg",
        }

        print(f"[photos] subiendo imagen a WordPress...")
        resp = requests.post(
            upload_url,
            headers=headers,
            data=img_resp.content,
            auth=auth,
            timeout=60
        )
        resp.raise_for_status()
        media_id = resp.json()["id"]
        print(f"[photos] imagen subida, media ID: {media_id}")
        return media_id

    except Exception as e:
        print(f"[photos] error subiendo foto: {e}")
        return None
