# veter-blog-bot

Bot de publicacion automatica de articulos SEO para el blog de [veter.es](https://veter.es), clinica veterinaria en Rincon de la Victoria, Malaga.

Genera articulos con **Claude (Anthropic)**, busca fotos en **Pexels** y los publica directamente en **WordPress** via REST API.

---

## Como funciona

```
Google Trends / RSS noticias → keyword
         ↓
   Claude genera JSON con el articulo SEO
         ↓
   Pexels busca 2 fotos (contenido + destacada)
         ↓
   WordPress REST API publica el post
         ↓
   (Opcional) Vercel revalida cache del blog
```

---

## Estructura del proyecto

```
veter-blog-bot/
├── main.py                  # Pipeline principal
├── services/
│   ├── article.py           # Genera el articulo con Claude
│   ├── trends.py            # Obtiene keywords (Trends RSS, noticias, temporada)
│   ├── photos.py            # Busca y sube fotos via Pexels
│   └── wordpress.py         # Publica en WordPress + revalida Vercel
├── config.toml.example      # Plantilla de credenciales
├── requirements.txt
└── setup.bat                # Instalador rapido (Windows)
```

---

## Instalacion

### 1. Clonar el repo

```bash
git clone https://github.com/frandevp/veter-blog-bot.git
cd veter-blog-bot
```

### 2. Instalar dependencias

**Windows (recomendado):**
```bash
setup.bat
```

**Manual:**
```bash
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

### 3. Configurar credenciales

```bash
cp config.toml.example config.toml
```

Edita `config.toml` con tus claves:

| Campo | Descripcion |
|-------|-------------|
| `anthropic.api_key` | API key de [Anthropic](https://console.anthropic.com/) |
| `pexels.api_key` | API key de [Pexels](https://www.pexels.com/api/) |
| `wordpress.url` | URL de tu WordPress |
| `wordpress.username` | Usuario WordPress |
| `wordpress.app_password` | Application Password generado en WordPress |
| `blog.post_status` | `"publish"` o `"draft"` |
| `vercel.*` | Opcional: URL y secret para revalidar cache en Next.js |

---

## Uso

```bash
# Publica automaticamente (busca keyword en trends)
python main.py

# Solo genera preview.html sin publicar
python main.py --no-publicar

# Fuerza un tema concreto
python main.py --tema "golpe de calor en perros sintomas"
```

---

## Logica de keywords

1. **Google Trends RSS** (ES) — filtra tendencias relacionadas con mascotas
2. **Feeds de noticias** — 20minutos, La Vanguardia (seccion mascotas)
3. **Fallback por temporada** — temas predefinidos segun el mes del ano

Los temas ya publicados se guardan en `historial.json` para evitar repeticiones.

---

## Stack

- [Claude claude-sonnet-4-6](https://www.anthropic.com/) — generacion del articulo SEO
- [Pexels API](https://www.pexels.com/api/) — fotos libres de derechos
- [WordPress REST API](https://developer.wordpress.org/rest-api/) — publicacion directa
- Python 3.11+

---

## Relacionado

- **Web principal:** [veter-web](https://github.com/frandevp/Veter-web) — frontend Next.js del proyecto
