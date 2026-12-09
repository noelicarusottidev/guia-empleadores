from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]  # carpeta del repositorio
import json
from playwright.sync_api import sync_playwright
NEW = RAIZ.as_uri() + '/index.html'
CASOS = [({'respuesta': 'El acta te da 5 días.', 'tema': 't-inspecciones'}, '¿Qué pasa si no lo registro y viene una inspección?'),
         ({'respuesta': 'Eso no está en la guía; consultanos.', 'tema': 'ninguno'}, '¿Cuánto sale un alquiler en La Plata?'),
         ({'respuesta': 'Servidor viejo, sin tema.'}, 'Me llegó un embargo'),
         ({'respuesta': 'Tema en el texto.\nTEMA: t-aguinaldo'}, 'Me llegó un embargo'),
         ({'respuesta': 'Código inventado.', 'tema': 't-noexiste'}, 'Me llegó un embargo')]
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={'width': 390, 'height': 844}); pg = c.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    st = {'i': 0, 'guia': ''}
    def handle(route, request=None):
        st['guia'] = json.loads(route.request.post_data)['guia']
        route.fulfill(status=200, content_type='application/json', body=json.dumps(CASOS[st['i']][0]), headers={'Access-Control-Allow-Origin': '*'})
    pg.route('https://solitary-leaf-f3ac.noecarusotti.workers.dev/**', handle)
    pg.goto(NEW); pg.wait_for_timeout(400)
    for i, (resp, q) in enumerate(CASOS):
        st['i'] = i
        pg.fill('#asisQ', q); pg.click('#asisForm button'); pg.wait_for_timeout(350)
        r = pg.evaluate('(() => { const m = [...document.querySelectorAll(".msg-a")].pop(); const a = m.querySelector("a"); return [m.querySelector(".rt, span").textContent, a ? a.textContent + " -> " + a.getAttribute("href") + " / " + a.dataset.tab : "(sin enlace)"]; })()')
        print(i + 1, '|', r[0], '|', r[1])
    # el enlace abre la pestaña correcta
    pg.evaluate('document.querySelectorAll(".msg-a a")[0].click()'); pg.wait_for_timeout(300)
    print('pestaña abierta:', pg.evaluate('document.querySelector("#t-inspecciones").getAttribute("aria-selected")'), '| hash:', pg.evaluate('location.hash'))
    g = st['guia']; import re
    temas = re.findall(r'\[tema (t-[a-z0-9]+)\]', g)
    print('temas marcados:', len(temas), '| todos existen:', pg.evaluate('(ids) => ids.every(i => document.getElementById(i) && document.getElementById(i).classList.contains("tab"))', temas), '| largo guía:', len(g))
    i = g.index('[tema t-aguinaldo]'); print(g[i:i+900].replace('\n', ' / '))
    print('errores de página:', errs)
    b.close()
