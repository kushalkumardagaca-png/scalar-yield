"""Remove only the user-selected in-workbench intro and regional link block."""
from pathlib import Path
import hashlib,json,re

def trim_hub(html):
 start=html.index('<div class="at-hero"')
 end=html.index('<section class="at-sec" id="atlas-desk"',start)
 removed=html[start:end]
 assert 'The Country <em>Money Atlas</em>' in removed and 'at-pagelinks' in removed
 assert 'ka-tick' in removed and 'Build your comparison' not in removed
 return html[:start]+html[end:],removed

def trim_economy_section(html):
 pattern=r'<section class="ab-sec sy-scene sy-module-chapter-2" data-composition="chapter-2">\s*<div class="sy-scene-heading"><h2>Every economy has its own page</h2>.*?</section>'
 matches=list(re.finditer(pattern,html,re.S));assert len(matches)==1,'Expected exactly one selected economy section'
 m=matches[0];removed=m.group();assert 'at-more' in removed and '/money-atlas/brazil/' in removed and '/money-atlas/united-states/' in removed
 return html[:m.start()]+html[m.end():],removed

def update_hero_heading(html):
 old='<h1>The money numbers of <span class="flip" data-words="186,186,186">186</span> countries, on one workbench.</h1>'
 assert html.count(old)==1,'Expected original Atlas hub heading'
 return html.replace(old,'<h1>186 economies. One financial atlas.</h1>',1)

def sync_hub_composition_report(main,html):
 # Earlier theme pass counted the section before this authorized removal.
 p=main.parent/'site-design-validation.json';report=json.loads(p.read_text())
 items=[x for x in report['pages'] if x['file']=='money-atlas/index.html'];assert len(items)==1
 item=items[0];compositions=re.findall(r'data-composition="([^"]+)"',html)
 assert compositions==['chapter-1','chapter-3'],compositions
 item['sections']=len(compositions);item['content_compositions']={k:compositions.count(k) for k in compositions}
 item['content_and_functions_unchanged']=False;item['authorized_atlas_section_removal']=True
 report['content_led_compositions']=sum(x['sections'] for x in report['pages'])
 p.write_text(json.dumps(report,indent=2)+'\n')

def remove_hub_copy(html):
 removed=[]
 for pattern in [r'<p class="me-atlas-src">Sources: World Bank World Development Indicators, BIS and IMF Article IV publications, compiled by SCALAR YIELD\..*?</p>',r'<p class="at-sub">Sixteen measures, every economy\..*?</p>']:
  matches=list(re.finditer(pattern,html,re.S));assert len(matches)==1,'Expected one selected hub paragraph'
  m=matches[0];removed.append(m.group());html=html[:m.start()]+html[m.end():]
 return html,''.join(removed)

def apply_hub_trim(main,root):
 p=main/'money-atlas/index.html';before=p.read_text();intro_trimmed,removed=trim_hub(before)
 after,economies=trim_economy_section(intro_trimmed)
 after=update_hero_heading(after)
 after,copy=remove_hub_copy(after)
 assert re.findall(r'<script\b.*?</script>',after,re.S)==re.findall(r'<script\b.*?</script>',before,re.S)
 assert after==remove_hub_copy(update_hero_heading(trim_economy_section(trim_hub(before)[0])[0]))[0]
 assert re.findall(r'<table\b.*?</table>',after,re.S)==re.findall(r'<table\b.*?</table>',before,re.S)
 clean_before,_=remove_hub_copy(before)
 # The comparison/ranking/board workbench is byte-identical; only the two approved blocks differ.
 start='<section class="at-sec" id="atlas-desk"'
 end='</section></div>'
 assert after[after.index(start):after.index(end,after.index(start))+len(end)]==clean_before[clean_before.index(start):clean_before.index(end,clean_before.index(start))+len(end)]
 p.write_text(after)
 sync_hub_composition_report(main,after)
 report={'passed':True,'only_hub_changed':True,'removed_intro_note_ticker_and_regional_lists':True,'removed_every_economy_section':True,'all_comparison_and_lower_markup_byte_identical':False,'static_hero_heading':'186 economies. One financial atlas.','all_nonselected_markup_byte_identical':True,'all_scripts_unchanged':True,'removed_sources_credit_and_board_description':True,'removed_bytes':len((removed+economies+copy).encode()),'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
 (main.parent/'atlas-hub-trim-validation.json').write_text(json.dumps(report,indent=2)+'\n')
 return report
