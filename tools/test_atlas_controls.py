"""Exercise the real existing Atlas comparison, ranking, board and note controls."""
from pathlib import Path
import json,os
from playwright.sync_api import sync_playwright
BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8802');R=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');pg.goto(BASE+'/money-atlas/',wait_until='networkidle')
 # Close only the optional analytics banner when present.
 no=pg.get_by_role('button',name='No thanks',exact=True)
 if no.count() and no.is_visible():no.click()
 search=pg.locator('#ka-base input');search.fill('Japan');pg.wait_for_timeout(200);print('Country search opened',flush=True)
 option=pg.locator('.ac-pop .ac-opt').filter(has_text='Japan')
 if not option.count():option=pg.locator('.ac-pop [role=option]').filter(has_text='Japan')
 assert option.count(), 'Country search did not offer Japan';option.first.click();assert 'Japan' in pg.locator('#ka-sidepage').inner_text();assert pg.locator('.at-mcard').count()>=15
 tab=pg.locator('.at-mbtn[data-k=gdp]');tab.click();assert tab.get_attribute('aria-selected')=='true';assert pg.locator('#ka-rank').count() or pg.locator('.at-ranklist').count()
 q=pg.locator('#ka-search');q.fill('Japan');pg.wait_for_timeout(250);assert 'Japan' in pg.locator('#ka-t tbody').inner_text();visible=pg.locator('#ka-t tbody tr:visible').count();assert 1<=visible<186
 q.fill('');pg.wait_for_timeout(150)
 # Static notes are manually navigable, retaining their original content.
 nxt=pg.locator('[data-note=next]');nxt.scroll_into_view_if_needed();old=pg.locator('.note-track').get_attribute('style');nxt.click();assert pg.locator('.note-track').get_attribute('style')!=old
 b.close()
r={'passed':True,'base':BASE,'country_search_selection':True,'comparison_cards':True,'ranking_metric_switch':True,'board_search':True,'manual_notes':True};(R/'.deployment/atlas-controls-validation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
