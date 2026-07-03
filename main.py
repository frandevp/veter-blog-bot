import sys
import argparse
import tomllib
from pathlib import Path

from services.trends import obtener_keyword, guardar_en_historial
from services.article import generar_articulo
from services.wordpress import publicar
from services.photos import buscar_foto, subir_foto_a_wordpress

CONFIG_PATH = Path(__file__).parent / "config.toml"


def cargar_config():
    with open(CONFIG_PATH, "rb") as f:
        return tomllib.load(f)


def main():
    parser = argparse.ArgumentParser(description="Bot de blog SEO para veter.es")
    parser.add_argument("--tema", type=str, help="Fuerza un tema concreto en vez de buscar en trends")
    parser.add_argument("--no-publicar", action="store_true", help="Genera el artículo pero no lo sube a WordPress")
    args = parser.parse_args()

    cfg = cargar_config()

    # 1. obtener keyword
    keyword = args.tema if args.tema else obtener_keyword()

    # 2. generar artículo con Claude
    articulo = generar_articulo(cfg["anthropic"]["api_key"], keyword)

    # 3. mostrar resumen
    print("\n--- ARTÍCULO GENERADO ---")
    print(f"Título:    {articulo['titulo']}")
    print(f"Slug:      {articulo['slug']}")
    print(f"Meta:      {articulo['meta_descripcion']}")
    print(f"Tags:      {', '.join(articulo['tags'])}")
    print(f"Secciones: {len(articulo['secciones'])}")
    print("-------------------------\n")

    # 3b. buscar foto con Pexels
    pexels_key = cfg.get("pexels", {}).get("api_key", "")
    foto = None
    foto_destacada = None
    if pexels_key and len(pexels_key) > 10:
        foto = buscar_foto(pexels_key, keyword, articulo.get("pexels_query"), offset=0)
        foto_destacada = buscar_foto(pexels_key, keyword, articulo.get("pexels_query"), offset=3)

    if args.no_publicar:
        from services.wordpress import articulo_a_html
        html = articulo_a_html(articulo, foto)
        salida = Path(__file__).parent / "preview.html"
        salida.write_text(f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>{articulo['titulo']}</title>
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&display=swap" rel="stylesheet">
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Montserrat', sans-serif;
      font-size: 17px;
      line-height: 26px;
      color: #373737;
      background: #f5f5f5;
    }}
    .wrap {{
      max-width: 820px;
      margin: 0 auto;
      background: #fff;
      padding: 0 0 80px;
    }}
    .content {{ padding: 40px 48px; }}
    .categoria {{
      display: inline-block;
      background: #ea4f4e;
      color: #fff;
      font-size: 12px;
      font-weight: 600;
      letter-spacing: 1px;
      text-transform: uppercase;
      padding: 4px 12px;
      border-radius: 3px;
      margin-bottom: 16px;
    }}
    h1 {{
      font-size: 32px;
      font-weight: 700;
      color: #104766;
      line-height: 1.2;
      margin-bottom: 16px;
    }}
    .meta {{
      font-size: 15px;
      color: #777;
      border-left: 4px solid #104766;
      padding-left: 14px;
      margin-bottom: 32px;
      font-style: italic;
    }}
    h2 {{
      font-size: 22px;
      font-weight: 700;
      color: #104766;
      margin: 36px 0 12px;
    }}
    p {{ margin-bottom: 18px; color: #373737; }}
    figure {{ margin: 32px 0; border-radius: 10px; overflow: hidden; }}
    figure img {{ width: 100%; max-height: 380px; object-fit: cover; display: block; }}
    figcaption {{ font-size: 11px; color: #999; text-align: right; padding: 5px 10px; background: #f7f7f7; }}
    .afiliado-placeholder {{
      background: #f0f7ff;
      border: 1px dashed #104766;
      border-radius: 6px;
      padding: 12px 16px;
      font-size: 14px;
      color: #104766;
      margin: 12px 0 20px;
    }}
    .cta {{
      background: #104766;
      color: #fff;
      padding: 20px 32px;
      border-radius: 8px;
      margin-top: 40px;
      text-align: center;
    }}
    .cta a {{ color: #fff; font-weight: 700; text-decoration: none; }}
    .tags {{ margin-top: 32px; padding-top: 20px; border-top: 1px solid #eee; }}
    .tag {{
      display: inline-block;
      background: #eef4f8;
      color: #104766;
      font-size: 13px;
      padding: 4px 10px;
      border-radius: 20px;
      margin: 3px;
    }}
    .btn-contacto-flotante {{
      position: fixed;
      bottom: 28px;
      right: 28px;
      background: #ea4f4e;
      color: #fff;
      font-family: 'Montserrat', sans-serif;
      font-size: 15px;
      font-weight: 700;
      text-decoration: none;
      padding: 14px 24px;
      border-radius: 50px;
      box-shadow: 0 4px 18px rgba(234,79,78,0.45);
      transition: background 0.2s, transform 0.2s;
      z-index: 999;
    }}
    .btn-contacto-flotante:hover {{ background: #c93b3a; transform: translateY(-2px); }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="content">
      <span class="categoria">Consejos veterinarios</span>
      <h1>{articulo['titulo']}</h1>
      <div class="meta">{articulo['meta_descripcion']}</div>
      {html}
      <div class="cta">
        <p style="color:#fff;font-weight:700;font-size:20px;margin-bottom:10px">¿Tienes dudas sobre la salud de tu mascota?</p>
        <p style="margin-bottom:24px;font-size:15px;color:#fff;opacity:0.85">Estamos en Rincón de la Victoria, Málaga. Llámanos o escríbenos y te atendemos.</p>
        <a href="https://veter.es/contact/" target="_blank"
           style="display:inline-block;background:#ea4f4e;color:#fff;font-weight:700;font-size:17px;
                  padding:16px 36px;border-radius:50px;text-decoration:none;
                  box-shadow:0 4px 18px rgba(234,79,78,0.45);letter-spacing:0.5px;">
          📞 Pedir cita
        </a>
      </div>
      <div class="tags">{''.join(f'<span class="tag">{t}</span>' for t in articulo.get("tags", []))}</div>
      <div style="text-align:center;margin-top:40px;">
        <a href="https://veter.es/contact/" target="_blank"
           style="display:inline-block;background:#104766;color:#fff;font-weight:700;font-size:18px;
                  padding:18px 42px;border-radius:50px;text-decoration:none;
                  box-shadow:0 4px 20px rgba(16,71,102,0.35);letter-spacing:0.5px;">
          📅 ¡Pide tu cita aquí!
        </a>
      </div>
    </div>
  </div>
  <a class="btn-contacto-flotante" href="https://veter.es/contact/" target="_blank">📞 Pedir cita</a>
</body>
</html>""", encoding="utf-8")
        print(f"[main] preview guardado en: {salida}")
        guardar_en_historial(keyword)
        import os
        os.startfile(str(salida))
        return

    # subir foto a WordPress al publicar
    if foto:
        articulo["_foto"] = foto
    if foto_destacada:
        media_id = subir_foto_a_wordpress(cfg["wordpress"], foto_destacada, articulo["slug"] + "-destacada")
        if media_id:
            articulo["featured_media_id"] = media_id

    # 4. publicar en WordPress y revalidar Vercel
    url = publicar(cfg["wordpress"], cfg["blog"], articulo, cfg.get("vercel"))
    guardar_en_historial(keyword)
    print(f"\n[main] listo. Post disponible en: {url}")


if __name__ == "__main__":
    main()
