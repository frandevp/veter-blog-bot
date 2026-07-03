import anthropic

PROMPT_SISTEMA = """Eres un redactor SEO especializado en veterinaria y mascotas.
Escribes artículos para el blog de una clínica veterinaria en Rincón de la Victoria, Málaga.
Tono: cercano, profesional, útil. Nunca alarmista.
El público son dueños de mascotas en España."""

PROMPT_ARTICULO = """Escribe un artículo de blog veterinario sobre: "{keyword}"

Reglas de escritura:
- Directo al grano. Sin relleno ni frases genéricas.
- Cada sección responde una pregunta concreta que la gente busca en Google.
- Frases cortas. Máximo 2 frases por párrafo.
- Sin introducciones largas. El lector quiere la respuesta rápido.

Devuelve EXACTAMENTE este JSON (sin markdown, sin explicaciones extra):
{{
  "titulo": "título SEO concreto (max 60 caracteres, que responda una búsqueda real)",
  "meta_descripcion": "descripción para Google (max 155 caracteres)",
  "slug": "slug-url-amigable-sin-tildes",
  "tags": ["tag1", "tag2", "tag3", "tag4"],
  "pexels_query": "2-3 palabras en inglés para buscar foto relevante en Pexels",
  "intro": "1-2 frases directas que enganchen al lector",
  "secciones": [
    {{
      "h2": "Pregunta o punto clave que la gente busca",
      "contenido": "Respuesta directa en 2-4 frases. Sin paja.",
      "afiliado": "tipo de producto afiliado relevante aquí, o null"
    }}
  ],
  "conclusion": "1-2 frases de cierre con llamada a contactar con la clínica"
}}

El artículo debe tener entre 4 y 5 secciones H2."""


def generar_articulo(api_key: str, keyword: str) -> dict:
    cliente = anthropic.Anthropic(api_key=api_key)

    print(f"[article] generando artículo para: {keyword}")

    mensaje = cliente.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        system=PROMPT_SISTEMA,
        messages=[{"role": "user", "content": PROMPT_ARTICULO.format(keyword=keyword)}]
    )

    texto = mensaje.content[0].text.strip()

    # limpia posible markdown si Claude lo añade
    if texto.startswith("```"):
        texto = texto.split("```")[1]
        if texto.startswith("json"):
            texto = texto[4:]

    import json
    articulo = json.loads(texto)
    print(f"[article] artículo generado: {articulo['titulo']}")
    return articulo
