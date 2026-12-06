from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]  # carpeta del repositorio
import json, re
from playwright.sync_api import sync_playwright
NEW = RAIZ.as_uri() + '/index.html'
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True); pg = c.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    reqs = []
    def handle(route, request=None):
        d = json.loads(route.request.post_data); reqs.append(d)
        n = len(reqs)
        if n == 3: route.fulfill(status=502, content_type='application/json', body=json.dumps({'codigo': 429}), headers={'Access-Control-Allow-Origin': '*'})
        else: route.fulfill(status=200, content_type='application/json', body=json.dumps({'respuesta': 'Respuesta %d. ' % n + 'Texto largo de prueba. ' * 25, 'tema': 't-aguinaldo', 'modelo': 'claude-sonnet-5-5'}), headers={'Access-Control-Allow-Origin': '*'})
    pg.route('https://solitary-leaf-f3ac.noecarusotti.workers.dev/**', handle)
    pg.goto(NEW); pg.wait_for_timeout(400)
    print('orden en la tarjeta:', pg.evaluate('[...document.querySelector("#asistente").children].map(e => e.id || e.className)'))
    pg.screenshot(path='/tmp/chat0.png', clip={'x': 0, 'y': pg.evaluate('document.querySelector("#asistente").getBoundingClientRect().top + scrollY - 20'), 'width': 390, 'height': 560})
    for i, q in enumerate(['¿Cómo calculo el aguinaldo?', 'Entró el 1 de septiembre y gana 900.000', 'esta falla', 'y si gana 1.000.000?']):
        pg.fill('#asisQ', q); pg.click('#asisForm button'); pg.wait_for_timeout(900)
        h = reqs[-1].get('historial')
        print(i + 1, '| historial enviado:', [(x['rol'][0], x['texto'][:14]) for x in h], '| foco en el campo:', pg.evaluate('document.activeElement.id === "asisQ"'))
    top = pg.evaluate('(() => { const q = [...document.querySelectorAll(".msg-q")].pop().getBoundingClientRect(); const f = document.querySelector("#asisForm").getBoundingClientRect(); const l = [...document.querySelectorAll(".msg-a")].pop().getBoundingClientRect(); return [Math.round(q.top), Math.round(l.bottom), Math.round(f.top)]; })()')
    print('última pregunta arriba a', top[0], 'px | fin de la respuesta', top[1], '| campo para escribir a', top[2], '(debajo de la respuesta:', top[2] > top[1], ')')
    print('placeholder:', pg.get_attribute('#asisQ', 'placeholder'), '| modelo en la nota:', pg.evaluate('[...document.querySelectorAll(".msg-a small")].pop().title'))
    print('desborde horizontal:', pg.evaluate('document.documentElement.scrollWidth - innerWidth'))
    pg.screenshot(path='/tmp/chat1.png')
    pg.evaluate('document.querySelector("#asisForm").scrollIntoView({block:"end"})'); pg.wait_for_timeout(500); pg.screenshot(path='/tmp/chat2.png')
    g = reqs[0]['guia']
    for t in ['3 meses si no tiene familia a cargo y 6 meses si tiene', '6 meses si no tiene familia a cargo y 12 meses si tiene', '$ 273.333,33', '$ 26.250,00', '$ 115.560,00', '÷ 180']:
        print('guía incluye', repr(t), ':', t in g)
    print('largo de la guía:', len(g), '| "3 mesesde" (resultado suelto):', '3 mesesde' in g)
    print('errores:', errs)
    b.close()
