from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]  # carpeta del repositorio
from playwright.sync_api import sync_playwright
NEW = RAIZ.as_uri() + '/index.html'
MOCK_OK = """window.claude = { use: async (n) => n === 'sample' ? (async (input, opts) => { window.__in = input; if (opts && opts.onText) opts.onText({ text: 'Respuesta par' }); return { text: 'Respuesta de prueba de la IA.', truncated: false }; }) : null };"""
MOCK_NO = """window.claude = { use: async (n) => n === 'sample' ? (async () => { const e = new Error('no'); e.code = 'not_granted'; throw e; }) : null };"""
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for name, mock in [('sin claude', None), ('con IA', MOCK_OK), ('IA sin permiso', MOCK_NO)]:
        c = b.new_context(viewport={'width': 390, 'height': 844}); pg = c.new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        if mock: pg.add_init_script(mock)
        pg.goto(NEW); pg.wait_for_timeout(500)
        t0 = pg.inner_text('#asisTitulo'); badge0 = pg.evaluate('!document.getElementById("asisBadge").hidden')
        pg.fill('#asisQ', 'Se enfermó mi empleado'); pg.click('#asisForm button'); pg.wait_for_timeout(400)
        ans = pg.evaluate('[...document.querySelectorAll(".msg-a")].pop().innerText.replace(/\\s+/g," ").slice(0,150)')
        print(f'[{name}] título: {t0!r} | cartel IA: {badge0} | respuesta: {ans!r} | título después: {pg.inner_text("#asisTitulo")!r} | errores: {errs}')
        if mock == MOCK_OK:
            n = pg.evaluate('window.__in.length'); print('   largo del texto enviado a la IA:', n, '| incluye guía de embargos:', pg.evaluate('window.__in.includes("Embargo judicial")'), '| incluye textos de botones:', pg.evaluate('window.__in.includes("Es la gran novedad del recibo")'), '| incluye calculadora:', pg.evaluate('window.__in.includes("Fecha de ingreso")'))
            pg.evaluate('document.getElementById("asistente").scrollIntoView({block:"start"})'); pg.wait_for_timeout(300); pg.screenshot(path='/tmp/ia_on.png')
        c.close()
    b.close()
