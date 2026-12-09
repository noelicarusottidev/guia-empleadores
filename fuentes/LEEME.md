# Fuentes de la guía de Haberes

Esta carpeta tiene los archivos con los que se arma la página. Lo que se publica es el `index.html` de la carpeta de arriba, que se genera a partir de estos.

## Qué hay

- `src/`: las partes de la página (`01_top.html` a `06_end.html`), los estilos (`base.css`) y el código (`app.js`).
- `calculadora_original.html`: la calculadora de liquidación final, tal como está en su propio repositorio. El armado la integra sin cambiar sus cuentas.
- `build.py`: une todo y escribe `../index.html`.
- `worker/asistente-haberes-worker.js`: el mini servidor del asistente (Cloudflare Workers). Se pega a mano en Cloudflare: Edit code, borrar todo, pegar, Deploy. La clave de la API no está acá: vive como secreto `ANTHROPIC_API_KEY` en Cloudflare.
- `pruebas/`: pruebas automáticas con Playwright.

## Cómo hacer un cambio

1. Editar los archivos de `src/` (nunca el `index.html` a mano: se pisa al armar).
2. Armar: `python3 fuentes/build.py`
3. Probar: `python3 fuentes/pruebas/check.py`, `chat.py`, `tema.py`, `url2.py`, `ia.py` (necesitan Playwright con Chromium).
4. Subir a la rama `main`. GitHub Pages publica solo en uno o dos minutos.

## Qué cuidar

- **Calculadora:** `check.py` compara cuatro casos contra la original. Tienen que dar idéntico.
- **Celular:** `check.py` y `chat.py` verifican que no haya desborde horizontal a 390 px.
- **Nombres de clases:** `base.css` evita los que usa la calculadora (`.sec .panel .err .grid .row .field .btn .tag .hint .check .bar .top .res .m .wrap .seg`).
- **Asistente:** las instrucciones están duplicadas en `src/app.js` (para la vista previa en Claude) y en el Worker. Si cambian, van en los dos.
- **Texto que lee la IA:** sale de las ocho secciones de la página (`textoGuia()` en `app.js`). Las herramientas que calculan en pantalla (enfermedad, aguinaldo, embargo) le pasan la regla completa desde `NOTAS_IA`; si cambia la regla en la página, hay que actualizarla ahí también.
- **Pie de página:** sin dirección, teléfono ni mail.

## Imagen de vista previa (WhatsApp y redes)

`vista-previa.png` (en la raíz, 1200 × 630) es la imagen que aparece al compartir el enlace. Se arma sacando una captura de `fuentes/vista-previa.html` a ese tamaño. Las etiquetas `og:` que la referencian están en `build.py` y apuntan a `https://haberes-estudio.pages.dev/`.
