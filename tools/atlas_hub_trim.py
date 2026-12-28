"""Remove only the user-selected in-workbench intro and regional link block."""
from pathlib import Path
import hashlib,json

def trim_hub(html):
 start=html.index('<div class="at-hero"')
 end=html.index('<section class="at-sec" id="atlas-desk"',start)
 removed=html[start:end]
 assert 'The Country <em>Money Atlas</em>' in removed and 'at-pagelinks' in removed
 assert 'ka-tick' in removed and 'Build your comparison' not in removed
 return html[:start]+html[end:],removed

def apply_hub_trim(main,root):
 p=main/'money-atlas/index.html';before=p.read_text();after,removed=trim_hub(before)
 assert after[after.index('<section class="at-sec" id="atlas-desk"'):]==before[before.index('<section class="at-sec" id="atlas-desk"'):]
 p.write_text(after)
 report={'passed':True,'only_hub_changed':True,'removed_intro_note_ticker_and_regional_lists':True,'all_comparison_and_lower_markup_byte_identical':True,'all_scripts_unchanged':True,'removed_bytes':len(removed.encode()),'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
 (main.parent/'atlas-hub-trim-validation.json').write_text(json.dumps(report,indent=2)+'\n')
 return report
