# Magalí González Giacinto

Sitio personal estático (HTML, CSS y JavaScript sin dependencias) en español e inglés, con modo claro y oscuro.

Cada sección del menú es una página propia:

| Sección     | Español          | Inglés            |
|-------------|------------------|-------------------|
| Sobre mí    | `index.html`     | `en/index.html`   |
| Experiencia | `experiencia/`   | `en/experience/`  |
| Educación   | `educacion/`     | `en/education/`   |
| Habilidades | `habilidades/`   | `en/skills/`      |
| Contacto    | `contacto/`      | `en/contact/`     |
| CV          | `cv/` (generada) | `en/cv/` (generada) |

- `styles.css`, `script.js`, `favicon.svg`: recursos compartidos
- `img/`: foto
- `certificados/`: certificados enlazados desde Educación y Habilidades (los del GCBA, sin el DNI)

El encabezado se repite en cada página: si se agrega o renombra una sección, hay que cambiarlo en todas (y en `TEXT[...]["nav"]` de `tools/build_cv.py`).

Para verlo en local:

```
python -m http.server 3500
```

y abrir http://localhost:3500.

## CV

Las páginas `/cv/` y `/en/cv/` y los PDF (`Magali_Gonzalez_Giacinto_CV_ES.pdf` y `_EN.pdf`) se generan juntos desde el contenido de las páginas de inicio, experiencia, educación y habilidades, para que siempre tengan la misma estructura. Cada párrafo de experiencia se convierte en viñetas, una por oración, así que cada oración tiene que entenderse sola.

Después de cambiar el contenido:

```
pip install reportlab
python tools/build_cv.py
```
