"""Universal source invariance, session preference, IP defaults and safe reference equivalents."""
from pathlib import Path
import hashlib, json, os, re, time
from playwright.sync_api import sync_playwright
from currency_preference_patch import strip_currency_dependencies
R = Path(__file__).resolve().parents[1]
O = R / '.deployment'
BASE = os.environ.get('SY_TEST_URL', 'http://127.0.0.1:8802')
live = BASE.startswith('https://')
report = json.loads((O / 'currency-preference-validation.json').read_text())
records = json.loads((O / 'release/route-manifest.json').read_text())['records']
by = {r['path']: r for r in records if 'id' in r}
for rel, digest in report['source_files'].items():
    assert hashlib.sha256((R / 'tools' / rel).read_bytes()).hexdigest() == digest, rel
for i, item in enumerate(report['pages']):
    p = O / 'release' / by[item['path']]['file'] if item['kind'] == 'instrument' else O / 'main' / item['path'].lstrip('/') / 'index.html' if item['path'].endswith('/') else O / 'main' / item['path'].lstrip('/')
    data = p.read_text()
    assert hashlib.sha256(data.encode()).hexdigest() == item['sha256'], item
    assert hashlib.sha256(strip_currency_dependencies(data).encode()).hexdigest() == item['before_sha256'], item
    assert data.count('data-currency-preference="style"') == data.count('data-currency-preference="script"') == 1
    if i % 10000 == 0:
        print('Currency source invariance checked:', i + 1, flush=True)
assert report['total_pages'] == len(report['pages']) and report['instrument_pages'] == 30456
rates = {x: 1 for x in 'USD EUR INR JPY GBP AUD CAD CHF CNY HKD SGD AED SAR KRW NZD BRL ZAR MXN IDR THB MYR PHP VND TRY SEK NOK DKK'.split()}
rates.update(USD=1, EUR=0.9, INR=80, JPY=150, GBP=0.8, BRL=5)

def fixture(country='IN', available=True):
    return {'country': country, 'suggestedCurrency': {'IN': 'INR', 'JP': 'JPY', 'US': 'USD', 'GB': 'GBP', 'DE': 'EUR'}.get(country), 'available': available, 'base': 'USD', 'rates': rates if available else None, 'asOf': time.strftime('%Y-%m-%d', time.gmtime()), 'timestamp': int(time.time()), 'source': 'deterministic test fixture'}

def mock(ctx, country='IN', available=True):
    ctx.route('**/api/display-currency', lambda route: route.fulfill(status=200, content_type='application/json', body=json.dumps(fixture(country, available))))

def ready(pg):
    pg.wait_for_function('() => (window.ScalarCurrencyPreference?.getState().ready===true)')
checks = []
default_checks = []
real_api = False
instrument = next((r['path'] for r in records if 'id' in r and 'equi' in r['path']))
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome', args=['--no-sandbox', '--disable-dev-shm-usage'])
    if live:
        ctx = browser.new_context()
        pg = ctx.new_page()
        pg.goto(BASE + '/', wait_until='networkidle')
        result = pg.evaluate("async()=>{const r=await fetch('/api/display-currency',{cache:'no-store'});return {status:r.status,cache:r.headers.get('Cache-Control'),data:await r.json()}}")
        assert result['status'] == 200 and 'no-store' in result['cache']
        assert result['data']['available'] and result['data']['base'] == 'USD' and (len(result['data']['rates']) >= 30)
        assert 'ip' not in result['data']
        real_api = True
        ctx.close()
    for country, code in [('IN', 'INR'), ('JP', 'JPY'), ('US', 'USD'), ('GB', 'GBP'), ('DE', 'EUR')]:
        ctx = browser.new_context(reduced_motion='reduce')
        mock(ctx, country)
        pg = ctx.new_page()
        pg.goto(BASE + '/', wait_until='networkidle')
        ready(pg)
        s = pg.evaluate('ScalarCurrencyPreference.getState()')
        assert s['currency'] == code and s['origin'] == 'auto' and (s['country'] == country)
        assert pg.locator('#syCurrency').count() == 1
        assert pg.locator('#syCurrency').bounding_box()['y'] >= pg.locator('.ft-pub .ft-facts').bounding_box()['y']
        default_checks.append({'country': country, 'currency': code})
        ctx.close()
    ctx = browser.new_context(reduced_motion='reduce', viewport={'width': 393, 'height': 900})
    mock(ctx, 'IN')
    pg = ctx.new_page()
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    for path in ['/', '/about/', '/money-atlas/italy/', '/market/commodity-benchmarks/', instrument]:
        pg.goto(BASE + path, wait_until='networkidle')
        ready(pg)
        no = pg.get_by_role('button', name='No thanks', exact=True)
        if no.count() and no.is_visible():
            no.click()
        assert pg.locator('#syCurrency').count() == 1
        assert pg.locator('#syCurrency').get_by_text('Language', exact=True).count() == 0
        for width in [320, 393, 768, 1440]:
            pg.set_viewport_size({'width': width, 'height': 900})
            button = pg.locator('.sy-currency-button')
            button.scroll_into_view_if_needed()
            button.click()
            menu = pg.locator('#syCurrencyMenu')
            assert menu.is_visible()
            mr = menu.bounding_box()
            br = button.bounding_box()
            assert mr['y'] + mr['height'] <= br['y'] + 2, (path, width, mr, br)
            assert mr['x'] >= 0 and mr['x'] + mr['width'] <= width + 1
            assert pg.locator('.sy-currency-option').count() >= 20
            pg.locator('.sy-currency-search').fill('Japan')
            assert pg.locator('.sy-currency-option[data-code=JPY]').is_visible()
            pg.keyboard.press('ArrowDown')
            pg.keyboard.press('Enter')
            assert pg.evaluate('ScalarCurrencyPreference.getState().currency') == 'JPY'
            assert pg.url == BASE + path
            assert not menu.is_visible()
            assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), (path, width)
            checks.append({'path': path, 'width': width})
        pg.goto(BASE + '/about/', wait_until='networkidle')
        ready(pg)
        assert pg.evaluate('ScalarCurrencyPreference.getState().currency') == 'JPY'
        assert pg.evaluate('ScalarCurrencyPreference.getState().origin') == 'manual'
    assert next((c for c in ctx.cookies() if c['name'] == 'sy_currency'))['expires'] == -1, 'Preference must not have a persistent expiry'
    pg.goto(BASE + instrument, wait_until='networkidle')
    ready(pg)
    pg.wait_for_function('() => (document.querySelector("#ip-holding-value")?.textContent.trim()!=="—")')
    price = pg.locator('.fact[data-field-label="Price"] b[data-raw-value]').first
    old_text = price.text_content()
    raw = float(price.get_attribute('data-raw-value').replace(',', ''))
    original = pg.locator('#ip-holding-value').text_content()
    original_return = pg.locator('#ip-return').text_content()
    original_input = pg.locator('#ip-holding-quantity').input_value()
    pg.evaluate("ScalarCurrencyPreference.setCurrency('INR')")
    pg.wait_for_function('() => (document.querySelector(".fact[data-field-label=Price] b").hasAttribute("data-sy-fx"))')
    assert price.text_content() == old_text
    assert 'INR' in price.get_attribute('data-sy-fx')
    assert abs(pg.evaluate('(v)=>ScalarCurrencyPreference.convert(v,"USD","INR")', raw) - raw * 80) < 1e-05
    assert pg.locator('#ip-holding-value').text_content() == original
    assert pg.locator('#ip-return').text_content() == original_return
    assert pg.locator('#ip-holding-quantity').input_value() == original_input
    assert not pg.locator('#ip-return').get_attribute('data-sy-fx')
    assert not pg.locator('.fact[data-field-label=Volume] b').get_attribute('data-sy-fx')
    pg.evaluate("ScalarCurrencyPreference.setCurrency('ORIGINAL')")
    assert pg.locator('[data-sy-fx]').count() == 0
    assert price.text_content() == old_text
    pg.evaluate("ScalarCurrencyPreference.setCurrency('JPY')")
    pg.locator('#ip-holding-quantity').fill('20')
    pg.locator('#ip-holding-quantity').dispatch_event('input')
    pg.wait_for_timeout(220)
    assert pg.locator('#ip-holding-value').text_content() != original
    assert 'JPY' in pg.locator('#ip-holding-value').get_attribute('data-sy-fx')
    pg.goto(BASE + '/market/commodity-benchmarks/', wait_until='networkidle')
    ready(pg)
    pg.wait_for_function("() => (document.documentElement.dataset.laneSelectionReady==='true')")
    pg.wait_for_timeout(200)
    assert '/tonne' in pg.locator('#lane-rows tr').first.locator('td').nth(2).get_attribute('data-sy-fx')
    assert pg.locator('#lane-rows tr').count() == 66
    pg.goto(BASE + '/money-atlas/italy/', wait_until='networkidle')
    ready(pg)
    field = pg.locator('#cx-tax-amount-display')
    field.fill(str(50000 * 150 / 0.9))
    pg.locator('.cx-tax-form button[type=submit]').click()
    pg.wait_for_timeout(220)
    assert pg.locator('.cx-tax-summary b').first.text_content() == '€13,700.00'
    assert 'JPY' in pg.locator('.cx-tax-summary b').first.locator('[data-sy-fx]').first.get_attribute('data-sy-fx')
    assert pg.locator('.at-bands tbody tr').count() == 3
    pg.evaluate("()=>{const n=document.createElement('strong');n.id='futureMoney';n.textContent='100';n.dataset.moneyValue='100';n.dataset.moneyCurrency='USD';document.querySelector('main').append(n)}")
    pg.wait_for_function('() => (document.querySelector("#futureMoney").hasAttribute("data-sy-fx"))')
    assert pg.locator('#futureMoney').text_content() == '100'
    assert '15,000' in pg.locator('#futureMoney').get_attribute('data-sy-fx')
    pg.evaluate('ScalarCurrencyPreference.resetLocation()')
    assert pg.evaluate('ScalarCurrencyPreference.getState().currency') == 'INR'
    assert not any((c['name'] == 'sy_currency' for c in ctx.cookies()))
    other = ctx.new_page()
    other.goto(BASE + '/about/', wait_until='networkidle')
    ready(other)
    pg.evaluate("ScalarCurrencyPreference.setCurrency('JPY')")
    other.wait_for_function("() => (ScalarCurrencyPreference.getState().currency==='JPY')")
    pg.evaluate('ScalarCurrencyPreference.resetLocation()')
    other.wait_for_function("() => (ScalarCurrencyPreference.getState().origin==='auto'&&ScalarCurrencyPreference.getState().currency==='INR')")
    other.close()
    assert not errors, errors
    ctx.close()
    ctx = browser.new_context(reduced_motion='reduce')
    mock(ctx, 'JP', False)
    pg = ctx.new_page()
    pg.goto(BASE + '/money-atlas/italy/', wait_until='networkidle')
    ready(pg)
    assert pg.evaluate('ScalarCurrencyPreference.getState().currency') == 'JPY'
    assert pg.locator('[data-sy-fx]').count() == 0
    assert 'Rates unavailable' in pg.locator('.sy-currency-status').text_content()
    ctx.close()
    ctx = browser.new_context(java_script_enabled=False)
    pg = ctx.new_page()
    pg.goto(BASE + instrument, wait_until='domcontentloaded')
    assert pg.locator('.fact[data-field-label="Price"] b[data-raw-value]').first.text_content() == old_text
    ctx.close()
    browser.close()
r = {'passed': True, 'base': BASE, 'total_pages': report['total_pages'], 'all_original_html_bodies_and_values_unchanged': True, 'source_hashes_verified': True, 'ip_default_scenarios': default_checks, 'responsive_dropup_checks': len(checks), 'session_only_preference_and_cross_page_navigation': True, 'search_keyboard_manual_override_and_auto_reset': True, 'original_values_quantities_percentages_calculations_and_urls_unchanged': True, 'daily_reference_conversion_and_units_verified': True, 'rate_failure_retains_source_amounts': True, 'future_component_contract': True, 'no_language_translation': True, 'real_edge_api_verified': real_api, 'source_files': report['source_files'], 'assets': report['assets'], 'checks': checks}
(O / ('currency-preference-live-validation.json' if live else 'currency-preference-browser-validation.json')).write_text(json.dumps(r, indent=2) + '\n')
print(json.dumps(r, indent=2))
