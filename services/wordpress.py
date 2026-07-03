import requests
from requests.auth import HTTPBasicAuth


def revalidar_vercel(cfg_vercel: dict, slug: str) -> None:
url = cfg_vercel.get("revalidate_url", "")
secret = cfg_vercel.get("revalidate_secret", "")
if not url or not secret:
return
try:
resp = requests.post(url, json={"secret": secret, "slug": slug}, timeout=10)
if resp.ok:
print(f"[vercel] cache revalidada para /blog/{slug}")
else:
print(f"[vercel] revalidate {resp.status_code}: {resp.text[:80]}")
except Exception as e:
print(f"[vercel] no se pudo revalidar: {e}")


def _auth(cfg):
    return HTTPBasicAuth(cfg["username"], cfg["app_password"])


def _base(cfg):
    return cfg["url"].rstrip("/") + "/wp-json/wp/v2"


def obtener_o_crear_categoria(cfg, nombre: str) -> int:
    base = _base(cfg)
    auth = _auth(cfg)

    resp = requests.get(f"{base}/categories", params={"search": nombre}, auth=auth, timeout=15)
    resp.raise_for_status()
    cats = resp.json()
    for c in cats:
        if c["name"].lower() == nombre.lower():
            return c["id"]

    resp = requests.post(f"{base}/categories", json={"name": nombre}, auth=auth, timeout=15)
    resp.raise_for_status()
    return resp.json()["id"]


def crear_tags(cfg, nombres: list) -> list:
    base = _base(cfg)
    auth = _auth(cfg)
    ids = []
    for nombre in nombres:
        resp = requests.get(f"{base}/tags", params={"search": nombre}, auth=auth, timeout=15)
        resp.raise_for_status()
        existentes = resp.json()
        encontrado = next((t for t in existentes if t["name"].lower() == nombre.lower()), None)
        if encontrado:
            ids.append(encontrado["id"])
        else:
            resp = requests.post(f"{base}/tags", json={"name": nombre}, auth=auth, timeout=15)
            resp.raise_for_status()
            ids.append(resp.json()["id"])
    return ids


def articulo_a_html(articulo: dict, foto: dict = None) -> str:
    partes = []
    partes.append(f"<p>{articulo['intro']}</p>")
    secciones = articulo["secciones"]
    mitad = max(1, len(secciones) // 2)

    for i, sec in enumerate(secciones):
        # insertar imagen a mitad del artículo
        if i == mitad and foto:
            credito = foto.get("photographer", "Pexels")
            partes.append(
                f'<figure style="margin:32px 0;border-radius:10px;overflow:hidden;">'
                f'<img src="{foto["src"]["large2x"]}" alt="{articulo["titulo"]}" '
                f'style="width:100%;max-height:380px;object-fit:cover;display:block;">'
                f'<figcaption style="font-size:11px;color:#999;text-align:right;padding:5px 10px;background:#f7f7f7">'
                f'Foto: {credito} / Pexels</figcaption>'
                f'</figure>'
            )
        partes.append(f"<h2>{sec['h2']}</h2>")
        partes.append(f"<p>{sec['contenido']}</p>")
        if sec.get("afiliado"):
            partes.append(
                f'<!-- AFILIADO: {sec["afiliado"]} -->'
                f'<div class="afiliado-placeholder">Producto recomendado: {sec["afiliado"]}</div>'
            )

    partes.append(f"<p>{articulo['conclusion']}</p>")
    partes.append(
        '<div style="text-align:center;margin-top:40px;padding:30px;background:#f0f7ff;border-radius:12px;">'
        '<p style="font-size:18px;font-weight:700;color:#104766;margin-bottom:16px;">¿Tienes dudas sobre la salud de tu mascota?</p>'
        '<a href="https://veter.es/contact/" target="_blank" '
        'style="display:inline-block;background:#104766;color:#fff;font-weight:700;font-size:17px;'
        'padding:16px 40px;border-radius:50px;text-decoration:none;">📅 ¡Pide tu cita aquí!</a>'
        '</div>'
    )
    return "\n".join(partes)


def publicar(cfg, blog_cfg, articulo: dict, cfg_vercel: dict = None) -> str:
    base = _base(cfg)
    auth = _auth(cfg)

    cat_id = obtener_o_crear_categoria(cfg, blog_cfg["default_category"])
    tag_ids = crear_tags(cfg, articulo.get("tags", []))
    contenido_html = articulo_a_html(articulo, articulo.get("_foto"))

    payload = {
        "title": articulo["titulo"],
        "content": contenido_html,
        "excerpt": articulo["meta_descripcion"],
        "slug": articulo["slug"],
        "status": blog_cfg["post_status"],
        "categories": [cat_id],
        "tags": tag_ids,
        "meta": {
            "description": articulo["meta_descripcion"]
        }
    }

    if articulo.get("featured_media_id"):
        payload["featured_media"] = articulo["featured_media_id"]

    resp = requests.post(f"{base}/posts", json=payload, auth=auth, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    url = data.get("link", data.get("guid", {}).get("rendered", ""))
    print(f"[wordpress] post creado: {url}")

    if cfg_vercel:
        revalidar_vercel(cfg_vercel, articulo["slug"])

    return url
