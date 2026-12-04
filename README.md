# Magalí González Giacinto

Sitio personal estático (HTML, CSS y JavaScript sin dependencias) en español e inglés, con modo claro y oscuro.

- `index.html`: versión en español
- `en/index.html`: versión en inglés
- `styles.css`, `script.js`, `favicon.svg`: recursos compartidos

Para verlo en local:

```
python -m http.server 3500
```

y abrir http://localhost:3500.

## CV

Las páginas `/cv/` y `/en/cv/` y los PDF (`Magali_Gonzalez_Giacinto_CV_ES.pdf` y `_EN.pdf`) se generan juntos desde el contenido de `index.html` y `en/index.html`, para que siempre tengan la misma estructura.

Después de cambiar el contenido:

```
pip install reportlab
python tools/build_cv.py
```
