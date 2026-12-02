"""下载页大陆识别 + Gitee 无感切换回归：python3 tools/t_gitee.py"""
import os, json, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Q); B = 'http://127.0.0.1:%d' % srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
res = []
def ck(n, ok, extra=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + (' ' + str(extra) if extra and not ok else ''))
N = 'ClassFabric_app_windows_x64_full_folder.zip'
def gh(tag):
    return [{'tag_name': tag, 'name': tag, 'prerelease': True, 'draft': False, 'published_at': '2026-12-02T02:42:00Z', 'html_url': 'https://github.com/Ansoukin/ClassFabric/releases/tag/' + tag, 'assets': [{'name': N, 'size': 123456789, 'browser_download_url': 'https://github.com/Ansoukin/ClassFabric/releases/download/%s/%s' % (tag, N)}]}]
def gt(tag, size=None):
    a = {'name': N, 'browser_download_url': 'https://gitee.com/ansoukin/ClassFabric/releases/download/%s/%s' % (tag, N)}
    if size: a['size'] = size
    return [{'tag_name': tag, 'name': tag, 'prerelease': True, 'created_at': '2026-12-02T02:42:00Z', 'assets': [a]}]
def run(b, name, tz, lang, ghr, gtr, expect, ghfail=False):
    ctx = b.new_context(timezone_id=tz, locale=lang, viewport={'width': 1440, 'height': 900}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    def ghh(r):
        if ghfail: r.abort()
        else: r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps(ghr))
    pg.route('https://api.github.com/**', ghh)
    pg.route('https://gitee.com/api/**', lambda r: r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps(gtr)) if gtr is not None else r.abort())
    pg.route('https://**/*.{png,jpg,webp,svg}', lambda r: r.abort())
    pg.goto(B + '/download.html', wait_until='load'); pg.wait_for_timeout(1800)
    pg.locator('[data-chan="pre"]').click(); pg.wait_for_timeout(700)
    h = pg.evaluate('[...document.querySelectorAll("[data-dl],.dl-file")].map(a=>a.href)')
    ck(name, bool(h) and all((expect in x) for x in h if 'download' in x), h[:2])
    ck(name + ': no pageerror', not errs, errs[:1])
    ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    run(b, 'mainland (Shanghai + zh-CN) and same latest tag -> gitee', 'Asia/Shanghai', 'zh-CN', gh('2.1.1.5'), gt('2.1.1.5'), 'gitee.com')
    run(b, 'mainland but gitee is behind -> github', 'Asia/Shanghai', 'zh-CN', gh('2.1.1.5'), gt('2.1.1.4'), 'github.com')
    run(b, 'mainland but asset size differs -> github', 'Asia/Shanghai', 'zh-CN', gh('2.1.1.5'), gt('2.1.1.5', 5), 'github.com')
    run(b, 'US visitor -> github', 'America/New_York', 'en-US', gh('2.1.1.5'), gt('2.1.1.5'), 'github.com')
    run(b, 'Shanghai but English UI, github fast -> github', 'Asia/Shanghai', 'en-US', gh('2.1.1.5'), gt('2.1.1.5'), 'github.com')
    run(b, 'zh-CN language but outside China timezone -> github', 'Europe/London', 'zh-CN', gh('2.1.1.5'), gt('2.1.1.5'), 'github.com')
    run(b, 'mainland, gitee unreachable -> github', 'Asia/Shanghai', 'zh-CN', gh('2.1.1.5'), None, 'github.com')
    run(b, 'mainland, github unreachable -> gitee list', 'Asia/Shanghai', 'zh-CN', None, gt('2.1.1.5'), 'gitee.com', ghfail=True)
    b.close()
n = sum(res); print('%d/%d passed' % (n, len(res)))
raise SystemExit(0 if n == len(res) else 1)
