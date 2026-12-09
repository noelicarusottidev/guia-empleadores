from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]  # carpeta del repositorio
import sys, json
from playwright.sync_api import sync_playwright
NEW = RAIZ.as_uri() + '/index.html'
OLD = RAIZ.as_uri() + '/fuentes/calculadora_original.html'
shots = '/tmp/'
with sync_playwright() as pw:
    b = pw.chromium.launch()
    errs = []
    # --- phone ---
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(('console', m.type, m.text)) if m.type in ('error', 'warning') else None)
    pg.on('pageerror', lambda e: errs.append(('pageerror', str(e))))
    pg.goto(NEW); pg.wait_for_timeout(800)
    print('title:', pg.title())
    print('overflow-x phone:', pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth'))
    print('panels visible:', pg.evaluate('[...document.querySelectorAll(".pn")].filter(p=>!p.hidden).length'), 'of', pg.evaluate('document.querySelectorAll(".pn").length'))
    pg.screenshot(path=shots + 'p1_hero.png')
    # wide elements
    wide = pg.evaluate('''() => [...document.querySelectorAll("body *")].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.right > document.documentElement.clientWidth + 1 && !e.closest(".secnav") && !e.closest(".asis-sug") && !e.closest(".tbl-wrap"); }).slice(0,8).map(e => e.tagName + "." + e.className + " " + Math.round(e.getBoundingClientRect().right))''')
    print('wide:', wide)
    # assistant
    for q in ['Quiero despedir a alguien', 'Mi empleada está embarazada', 'quiero despedir a mi empleada embarazada', 'se enfermo y falto', 'renuncia por mutuo acuerdo', 'cuanto vale el dolar']:
        pg.fill('#asisQ', q); pg.click('#asisForm button')
        pg.wait_for_timeout(120)
        print('Q:', q, '->', pg.evaluate('(() => { const m=[...document.querySelectorAll(".msg-a")].pop(); const b=m.querySelector("b"); return b ? b.textContent : m.textContent.slice(0,40); })()'))
    # tools
    pg.evaluate('document.getElementById("t-aguinaldo").click()')
    pg.fill('#sacMR', '1.337.200'); pg.fill('#sacDias', '141'); print('SAC:', pg.inner_text('#sacOut'))
    pg.evaluate('document.getElementById("t-embargos").click()')
    print('EMB default:', pg.inner_text('#embOut'))
    pg.fill('#embBruto', '1.110.370'); print('EMB B:', pg.inner_text('#embOut'))
    pg.fill('#embBruto', '300.000'); print('EMB low:', pg.inner_text('#embOut'))
    pg.evaluate('document.querySelector("#toolEnf [data-g=ant] .opt[data-v=\\"1\\"]").click(); document.querySelector("#toolEnf [data-g=fam] .opt[data-v=\\"1\\"]").click()')
    print('ENF:', pg.inner_text('#enfOut'))
    pg.evaluate('document.querySelector("#novedades a[data-tab=t-vacaciones]").click()'); pg.wait_for_timeout(900)
    print('tab vacaciones selected:', pg.get_attribute('#t-vacaciones', 'aria-selected'), '| out:', pg.evaluate('document.querySelector("#p-vacaciones .out-big").textContent'))
    pg.screenshot(path=shots + 'p2_vacaciones.png')
    pg.evaluate('document.getElementById("sueldo").scrollIntoView()'); pg.wait_for_timeout(500); pg.screenshot(path=shots + 'p3_sueldo.png')
    pg.evaluate('document.getElementById("calculadora").scrollIntoView()'); pg.wait_for_timeout(500); pg.screenshot(path=shots + 'p4_calc.png')
    pg.evaluate('document.getElementById("res").scrollIntoView()'); pg.wait_for_timeout(500); pg.screenshot(path=shots + 'p5_calc_res.png')
    pg.evaluate('document.getElementById("cargas").scrollIntoView()'); pg.wait_for_timeout(500); pg.screenshot(path=shots + 'p6_cargas.png')
    print('nav current:', pg.evaluate('(document.querySelector(".chip[aria-current]")||{}).textContent'))
    ctx.close()
    # --- desktop ---
    ctx = b.new_context(viewport={'width': 1280, 'height': 900})
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(('pageerror-d', str(e))))
    pg.goto(NEW); pg.wait_for_timeout(800)
    print('overflow-x desktop:', pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth'))
    pg.screenshot(path=shots + 'd1_hero.png')
    pg.evaluate('document.getElementById("fin").scrollIntoView()'); pg.wait_for_timeout(500); pg.screenshot(path=shots + 'd2_fin.png')
    pg.evaluate('document.getElementById("calculadora").scrollIntoView()'); pg.wait_for_timeout(500); pg.screenshot(path=shots + 'd3_calc.png')
    ctx.close()
    # --- calculator parity ---
    def results(url):
        c = b.new_context(viewport={'width': 1280, 'height': 900}); p = c.new_page(); p.goto(url); p.wait_for_timeout(500)
        out = {}
        for k in ['c1', 'c1p', 'c1c', 'c2']:
            p.click(f'[data-preset="{k}"]'); p.wait_for_timeout(150)
            out[k] = (p.inner_text('#barNeto') if p.query_selector('#barNeto') else '', p.evaluate('document.getElementById("res").textContent.replace(/\\s+/g," ").trim()'))
        c.close(); return out
    a, o = results(NEW), results(OLD)
    for k in a:
        same = a[k][1] == o[k][1]
        print('calc', k, 'neto nuevo:', a[k][0], '| original:', o[k][0], '| texto idéntico:', same)
        if not same:
            import difflib
            x, y = a[k][1], o[k][1]
            i = next((i for i in range(min(len(x), len(y))) if x[i] != y[i]), None)
            print('   diff at', i, repr(x[max(0,i-60):i+80]), '|||', repr(y[max(0,i-60):i+80]))
    print('errors:', json.dumps(errs, ensure_ascii=False)[:1500])
    b.close()
