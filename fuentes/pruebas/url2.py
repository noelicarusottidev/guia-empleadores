from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]  # carpeta del repositorio
import json
from playwright.sync_api import sync_playwright
NEW = RAIZ.as_uri() + '/index.html'
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={'width': 390, 'height': 844}); pg = c.new_page()
    seq = {'n': 0, 'bodies': []}
    def handle(route, request=None):
        seq['n'] += 1; seq['bodies'].append(json.loads(route.request.post_data)['guia'])
        if seq['n'] in (2, 4, 5): route.fulfill(status=502, content_type='application/json', body=json.dumps({'error': 'x', 'codigo': 429}), headers={'Access-Control-Allow-Origin': '*'})
        else: route.fulfill(status=200, content_type='application/json', body=json.dumps({'respuesta': 'Respuesta IA %d.' % seq['n']}), headers={'Access-Control-Allow-Origin': '*'})
    pg.route('https://solitary-leaf-f3ac.noecarusotti.workers.dev/**', handle)
    pg.goto(NEW); pg.wait_for_timeout(400)
    pg.evaluate('document.querySelector("#p-vacaciones .opt:nth-child(3)").click()')
    for i in range(6):
        pg.fill('#asisQ', 'Me llegó un embargo'); pg.click('#asisForm button'); pg.wait_for_timeout(350)
        ans = pg.evaluate('[...document.querySelectorAll(".msg-a")].pop().innerText.replace(/\\s+/g," ")')
        print(i + 1, '|', pg.inner_text('#asisTitulo')[-24:], '|', ans[:40], '...', ans[-95:])
    print('pedidos al servidor:', seq['n'], '| guía idéntica en todos:', len(set(seq['bodies'])) == 1)
    b.close()
