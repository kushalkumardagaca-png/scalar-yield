"""Decorative, original inline vector compositions for the four service-page designs.
No factual values, policy wording, remote assets, scripts or tracking in these drawings.
"""
from bespoke_design import Tree
import html
ART={
'contact':{
'address':('DIRECT CORRESPONDENCE','envelope'), 'dispatch':('CHOOSE YOUR ROUTE','dispatch'), 'preparation':('A WELL-PREPARED MESSAGE','checklist'), 'directory':('THE PUBLIC CHANNELS','signal'), 'answers':('THE ANSWER LEDGER','conversation'), 'publisher':('A PERSON, NOT A QUEUE','nib')},
'privacy':{
'custodian':('THE NAMED PUBLISHER','identity'), 'visit':('A PAGE VISIT, EXPLAINED','journey'), 'information':('THE INFORMATION REGISTER','ledger'), 'choices':('A CHOICE YOU CONTROL','dial'), 'advertising':('THE CURRENT POSITION','frame'), 'external':('BEYOND THIS WEBSITE','plug'), 'providers':('THE SERVICE NETWORK','network'), 'grounds':('BASIS AND CONTEXT','balance'), 'retention':('TIME AND LIMITS','hourglass'), 'rights':('YOUR RIGHTS, IN CONTEXT','shield'), 'regional':('READ IN YOUR JURISDICTION','globe'), 'children':('AGE AND AUTOMATION','shelter'), 'revision':('A NOTICE THAT CAN CHANGE','revision')},
'disclaimer':{
'rights':('PROTECTIONS COME FIRST','arch'), 'boundary':('THE EDUCATIONAL BOUNDARY','boundary'), 'coverage':('THE SCOPE OF THIS NOTICE','folio'), 'distinction':('KEEP THE DISTINCTION CLEAR','divide'), 'desk':('THE ROLE OF THE DESKS','shelves'), 'publisher':('THE PUBLISHER’S POSITION','signature'), 'illustrations':('INPUTS ARE NOT OUTCOMES','projection'), 'tools':('A WORKING REFERENCE','abacus'), 'risk':('READ BOTH SIDES','seesaw'), 'certainty':('CONTEXT CHANGES CERTAINTY','steps'), 'misconceptions':('QUESTION THE ASSUMPTION','quotes'), 'independence':('A SEPARATE EDITORIAL VOICE','compass'), 'scope':('EACH DESK HAS ITS LIMITS','quadrant'), 'sources':('FOLLOW THE EVIDENCE','chain'), 'liability':('READ THE COMPLETE BOUNDARY','seal')},
 'terms':{
'rights':('MANDATORY PROTECTIONS','gate'), 'agreement':('THE DOCUMENT IN FRONT OF YOU','contract'), 'access':('ACCESS, NOT OWNERSHIP','key'), 'use':('THE CONDITIONS OF USE','split'), 'ownership':('WORDS, TOOLS AND IDENTITY','book'), 'contributions':('THE MATERIAL YOU SEND','letter'), 'tools':('USE WITH THE ASSUMPTIONS','caliper'), 'accounts':('THE CURRENT SITE STRUCTURE','window'), 'external':('LINKS BEYOND THE DOCUMENT','outward'), 'liability':('THE LIMITS AND EXCEPTIONS','bracket'), 'availability':('A SERVICE THAT CAN CHANGE','clock'), 'law':('LAW AND JURISDICTION','columns'), 'clauses':('THE SMALL PRINT, OPENLY','paragraph')}
}
DRAWINGS={
'envelope':'<path class="px-paper" d="M42 62l78-43 78 43v88H42z"/><path class="px-sheet" d="M66 28h100v99H66z"/><path d="M82 51h66M82 64h52M82 77h60"/><path class="px-face" d="M42 67l78 49 78-49v83H42z"/><path d="M42 150l58-46m98 46l-58-46"/><circle class="px-accent" cx="172" cy="37" r="17"/><path d="M163 37h18m-9-9v18"/>',
'dispatch':'<path d="M24 85h192M120 85V27M62 85v57m116-57v57"/><circle class="px-face" cx="120" cy="85" r="23"/><circle class="px-sheet" cx="24" cy="85" r="13"/><circle class="px-sheet" cx="216" cy="85" r="13"/><circle class="px-accent" cx="120" cy="27" r="13"/><circle class="px-paper" cx="62" cy="142" r="13"/><circle class="px-paper" cx="178" cy="142" r="13"/><path d="M110 85h20m-10-10v20"/>',
'checklist':'<path class="px-paper" d="M61 23l116 9-8 126-116-9z"/><path class="px-sheet" d="M72 16h105v132H72z"/><path class="px-face" d="M101 12h48v16h-48z"/><path d="M91 52l5 5 10-12m-15 36l5 5 10-12m-15 36l5 5 10-12M119 52h39m-39 29h39m-39 29h26"/>',
'signal':'<circle class="px-paper" cx="120" cy="90" r="52"/><circle class="px-face" cx="120" cy="90" r="28"/><circle class="px-accent" cx="120" cy="90" r="7"/><path d="M120 36V17m-54 73H35m139 0h31M81 51L63 33m96 18l18-18m-96 96l-18 18m96-18l18 18"/><path d="M30 58q-17 32 0 64m180-64q17 32 0 64"/>',
'conversation':'<path class="px-paper" d="M44 29h147v88h-45l-30 25v-25H44z"/><path class="px-sheet" d="M81 63h129v74h-26l-22 20v-20H81z"/><path d="M100 86h87m-87 17h68m-68 17h38M62 48h86"/><circle class="px-accent" cx="57" cy="138" r="13"/>',
'nib':'<path class="px-paper" d="M50 33h117v116H50z"/><path d="M65 111q18-27 26-5t25-8 29 8M67 129h62"/><path class="px-face" d="M145 16l39 23-40 70-34 19 1-39z"/><path d="M164 28l-37 66m-17 34l17-34m0 0l17 15"/><circle class="px-accent" cx="127" cy="94" r="5"/>',
'identity':'<rect class="px-paper" x="30" y="33" width="180" height="110" rx="13"/><circle class="px-face" cx="79" cy="74" r="19"/><path d="M47 120q32-41 64 0M132 62h56m-56 20h44m-44 20h56m-56 20h28"/><circle class="px-accent" cx="201" cy="33" r="13"/>',
'journey':'<path d="M37 107C62 13 176 12 201 104" stroke-dasharray="4 6"/><rect class="px-paper" x="22" y="80" width="60" height="66" rx="8"/><rect class="px-face" x="158" y="80" width="60" height="66" rx="8"/><path d="M82 110h76m-13-9l13 9-13 9M40 98h24m-24 12h17m110-12h35m-35 12h24"/><circle class="px-sheet" cx="120" cy="31" r="15"/>',
'ledger':'<path class="px-paper" d="M50 20h145v135H50z"/><path d="M75 20v135M50 52h145M50 80h145M50 108h145M50 136h145m-70-84v84m39-84v84"/><path class="px-face" d="M91 17h65v20H91z"/><circle class="px-accent" cx="195" cy="136" r="16"/>',
'dial':'<circle class="px-paper" cx="120" cy="87" r="63"/><circle class="px-face" cx="120" cy="87" r="45"/><path d="M120 24v13m63 50h-13m-50 63v-13M57 87h13m50 0l27-31"/><circle class="px-accent" cx="120" cy="87" r="10"/><path d="M83 49l8 8m58 58l8 8m0-74l-8 8m-58 58l-8 8"/>',
'frame':'<rect class="px-paper" x="44" y="32" width="155" height="112" rx="7"/><path d="M58 45h127v86H58zM72 62h99m-99 18h78m-78 18h90"/><circle class="px-face" cx="169" cy="126" r="26"/><path d="M153 126h32"/>',
'plug':'<path class="px-paper" d="M44 60h55v54H44zM149 60h49v54h-49z"/><path d="M99 74h21m-21 25h21m29-25h-15m15 25h-15M44 87H20m178 0h23M120 47v-20m0 119v-19"/><circle class="px-face" cx="126" cy="87" r="10"/>',
'network':'<path d="M120 28L43 123h154zM43 123l77-32 77 32M120 28v63"/><circle class="px-paper" cx="120" cy="28" r="20"/><circle class="px-face" cx="43" cy="123" r="20"/><circle class="px-face" cx="197" cy="123" r="20"/><circle class="px-sheet" cx="120" cy="91" r="17"/>',
'balance':'<path d="M120 22v119m-42 0h84M55 55l130-16M65 54l-25 54h50zm109-13l-26 54h52z"/><path class="px-paper" d="M40 108q25 27 50 0zm108-13q26 27 52 0z"/><circle class="px-accent" cx="120" cy="47" r="9"/>',
'hourglass':'<path class="px-paper" d="M77 29h87v21q0 20-39 38 39 19 39 40v17H77v-17q0-21 39-40-39-18-39-38z"/><path d="M65 22h110M65 151h110M91 48h58l-29 27zm0 82l29-26 29 26z"/><circle class="px-accent" cx="120" cy="89" r="5"/>',
'shield':'<path class="px-paper" d="M120 17l59 23v44c0 32-24 58-59 73-35-15-59-41-59-73V40z"/><path d="M120 32l44 18v34c0 24-18 45-44 58-26-13-44-34-44-58V50z"/><path class="px-face" d="M99 79h42v34H99z"/><path d="M107 79V68a13 13 0 0126 0v11"/>',
'globe':'<circle class="px-paper" cx="120" cy="86" r="61"/><ellipse cx="120" cy="86" rx="28" ry="61"/><ellipse cx="120" cy="86" rx="61" ry="26"/><path d="M59 86h122M120 25v122"/><circle class="px-accent" cx="157" cy="57" r="7"/><path d="M25 135q95 45 190-11"/>',
'shelter':'<path class="px-paper" d="M57 72l63-47 63 47v75H57z"/><path d="M39 82l81-62 81 62"/><circle class="px-face" cx="120" cy="88" r="17"/><path d="M90 137q30-42 60 0M38 145h164"/>',
'revision':'<path class="px-paper" d="M76 24h87v124H76z"/><path d="M92 51h54m-54 17h54m-54 17h35M46 77a75 75 0 01124-51m0-18v23h-23M193 95a75 75 0 01-124 51m0 18v-23h23"/>',
'arch':'<path class="px-paper" d="M59 148V80a61 61 0 01122 0v68z"/><path d="M78 148V80a42 42 0 0184 0v68M44 148h152"/><circle class="px-face" cx="120" cy="89" r="23"/><path d="M109 89l8 8 16-18"/>',
'boundary':'<path d="M24 86h192M120 22v128" stroke-dasharray="5 6"/><path class="px-paper" d="M36 49h59v74H36z"/><circle class="px-face" cx="170" cy="86" r="35"/><path d="M51 65h29m-29 17h29m-29 17h20M151 86h38M170 67v38"/>',
'folio':'<path class="px-paper" d="M58 36l121-12 12 123-121 12z"/><path class="px-sheet" d="M46 24h123v124H46z"/><path d="M64 49h87M64 69h69M64 89h87M64 109h52"/>',
'divide':'<path class="px-paper" d="M31 42h73v92H31z"/><path class="px-face" d="M140 42h73v92h-73z"/><path d="M120 23v130M48 64h39m-39 20h39m-39 20h26m80-40h40m-40 20h40m-40 20h26"/>',
'shelves':'<path d="M31 69h180M31 136h180M42 31v118m158-118v118"/><path class="px-paper" d="M54 29h25v40H54zm40 0h25v40H94zm44 0h43v40h-43zM54 89h62v47H54zm79 0h48v47h-48z"/><path d="M64 39v20m40-20v20m44-20h22m-105 61h40m38 0h28"/>',
'signature':'<path class="px-paper" d="M42 30h155v113H42z"/><path d="M61 115q21-42 29-16t28-7 22 18 37-18M61 51h100M61 68h63"/><circle class="px-face" cx="190" cy="136" r="24"/><path d="M176 136l10 8 16-19"/>',
'projection':'<path d="M36 27v119h169M56 127l41-32 38 10 54-67" stroke-dasharray="4 5"/><circle class="px-face" cx="56" cy="127" r="9"/><circle class="px-face" cx="97" cy="95" r="9"/><circle class="px-paper" cx="135" cy="105" r="9"/><path class="px-paper" d="M169 23h40v40h-40z"/><path d="M179 43h20m-10-10v20"/>',
'abacus':'<path class="px-paper" d="M42 31h155v116H42z"/><path d="M56 58h127M56 89h127M56 120h127"/><rect class="px-face" x="72" y="47" width="14" height="22" rx="5"/><rect class="px-face" x="107" y="78" width="14" height="22" rx="5"/><rect class="px-face" x="139" y="109" width="14" height="22" rx="5"/>',
'seesaw':'<path class="px-paper" d="M100 143l20-42 20 42z"/><path d="M35 65l170 30"/><circle class="px-face" cx="60" cy="52" r="22"/><path class="px-sheet" d="M157 49h41v41h-41z"/><path d="M25 149h190"/>',
'steps':'<path class="px-paper" d="M34 139V46h42v31h43v31h43v31z"/><path d="M34 46h42m0 31h43m0 31h43m0 31h45"/><circle class="px-face" cx="56" cy="28" r="10"/><circle class="px-face" cx="97" cy="59" r="10"/><circle class="px-face" cx="140" cy="90" r="10"/><circle class="px-face" cx="184" cy="121" r="10"/>',
'quotes':'<path class="px-paper" d="M43 38h64v92H43zM134 38h64v92h-64z"/><path d="M58 62h34M58 79h34M58 96h21m36-68v115m33-81h34m-34 17h34m-34 17h21"/><circle class="px-face" cx="120" cy="87" r="15"/><path d="M114 81h12m-12 12h12"/>',
'compass':'<circle class="px-paper" cx="120" cy="88" r="61"/><circle cx="120" cy="88" r="43"/><path class="px-face" d="M99 109l6-36 36-6-6 36z"/><path d="M120 15v18m0 110v18M47 88h18m110 0h18M99 109l42-42"/>',
'quadrant':'<path class="px-paper" d="M40 26h160v127H40z"/><path d="M120 26v127M40 89h160"/><circle cx="80" cy="58" r="17"/><path d="M149 42h25v30h-25zM64 111h33m-33 14h22m72-20l17 15-17 15-17-15z"/>',
'chain':'<path d="M39 119l44-35m35-18l44-26"/><rect class="px-paper" x="24" y="98" width="48" height="49" rx="8"/><rect class="px-face" x="93" y="58" width="48" height="49" rx="8"/><rect class="px-sheet" x="163" y="18" width="48" height="49" rx="8"/><path d="M36 115h23m46-40h23m46-40h23"/>',
'seal':'<path class="px-paper" d="M47 31h126v119H47z"/><path d="M64 53h91M64 73h64M64 93h74M64 130h51"/><circle class="px-face" cx="177" cy="118" r="34"/><circle cx="177" cy="118" r="24"/><path d="M164 118l8 9 18-22"/>',
'gate':'<path class="px-paper" d="M52 148V27h137v121H52z"/><path d="M74 148V48h93v100M120 48v100M38 148h166"/><circle class="px-face" cx="120" cy="95" r="20"/><path d="M110 95h20"/>',
'contract':'<path class="px-paper" d="M62 19h116v136H62z"/><path d="M80 43h78M80 63h78M80 83h62m-62 45q15-27 24-6t29-8M80 142h67"/><path class="px-face" d="M156 19h22v54l-11-8-11 8z"/>',
'key':'<circle class="px-paper" cx="81" cy="68" r="34"/><circle cx="81" cy="68" r="15"/><path class="px-face" d="M101 93l71 56 18-22-15-12-10 9-12-10 10-10-14-11-9 10-21-18z"/>',
'split':'<path class="px-paper" d="M41 29h66v116H41zM135 29h66v116h-66z"/><path d="M56 52h36M56 72h36M56 92h24m58-40h36m-36 20h36m-36 20h24M121 19v136"/><circle class="px-face" cx="121" cy="86" r="13"/>',
'book':'<path class="px-paper" d="M29 34q45-15 91 9v105q-46-24-91-9zM211 34q-45-15-91 9v105q46-24 91-9z"/><path d="M45 55q28-5 58 7M45 77q28-5 58 7M45 99q28-5 58 7m34-44q30-12 58-7m-58 29q30-12 58-7m-58 29q30-12 58-7"/>',
'letter':'<path class="px-paper" d="M35 62l87-46 87 46v89H35z"/><path class="px-sheet" d="M66 27h111v101H66z"/><path d="M83 48h76M83 65h76M83 82h52"/><path class="px-face" d="M35 68l87 50 87-50v83H35z"/><path d="M35 151l64-46m110 46l-64-46"/>',
'caliper':'<path class="px-paper" d="M45 65h155v21H45z"/><path d="M63 65V32h18v33m68 0V32h18v33M63 86v58m18-58v35m68-35v35m18-35v58M93 65v13m15-13v9m15-9v13m15-13v9"/><path class="px-face" d="M119 55h18v41h-18z"/>',
'window':'<rect class="px-paper" x="34" y="27" width="173" height="121" rx="10"/><path d="M34 53h173M49 40h1m12 0h1m12 0h1M57 76h71v48H57zM145 78h39m-39 18h39m-39 18h25"/><circle class="px-face" cx="92" cy="99" r="12"/>',
'outward':'<path class="px-paper" d="M39 53h114v97H39z"/><path d="M62 77h67m-67 20h45m-45 20h63M113 98l79-74m-46 0h46v46"/><circle class="px-face" cx="171" cy="128" r="20"/>',
'bracket':'<path class="px-paper" d="M72 29h96v118H72z"/><path d="M50 24H31v128h19m140-128h19v128h-19M90 55h60M90 77h60M90 99h43M90 121h52"/>',
'clock':'<circle class="px-paper" cx="120" cy="88" r="62"/><circle cx="120" cy="88" r="45"/><path d="M120 55v33l28 19M120 26V14m0 148v-12M58 88H46m148 0h-12"/><circle class="px-accent" cx="120" cy="88" r="6"/>',
'columns':'<path class="px-paper" d="M39 55l81-33 81 33zM40 143h160v12H40z"/><path class="px-face" d="M57 68h17v64H57zm54 0h17v64h-17zm54 0h17v64h-17z"/><path d="M31 61h178M50 137h140"/>',
'paragraph':'<path class="px-paper" d="M47 23h149v126H47z"/><path d="M77 47h87M77 67h87M77 87h87M77 107h61M62 37v98"/><path class="px-face" d="M151 102h34v48h-34z"/><path d="M162 113v24m10-24v24"/>'}

def artwork(kind,key,index):
 label,motif=ART[kind][key];uid='px-'+kind+'-'+key
 return '<div class="px-art px-art-'+motif+'" aria-hidden="true" data-service-art="'+uid+'"><svg viewBox="0 0 240 175" fill="none" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="'+uid+'-paper" x1="40" y1="20" x2="190" y2="150" gradientUnits="userSpaceOnUse"><stop stop-color="#fffdf8"/><stop offset="1" stop-color="#f8f0e3"/></linearGradient></defs><g class="px-orbit"><ellipse cx="120" cy="91" rx="108" ry="61" stroke-dasharray="2 7"/></g><g class="px-drawing" style="--px-paper-fill:url(#'+uid+'-paper)">'+DRAWINGS[motif]+'</g></svg></div>'

# Heading identity comes from shape and choreography, never a switch of typeface.
HEADING_DESIGNS={
 'contact':['ink','corners','ribbon','orbit','signal','flourish'],
 'privacy':['corners','signal','ink','orbit','ribbon','flourish','orbit','corners','signal','ink','orbit','ribbon','flourish'],
 'disclaimer':['corners','signal','ink','ribbon','corners','flourish','orbit','signal','orbit','ink','ribbon','corners','signal','flourish','ink'],
 'terms':['corners','ink','orbit','signal','ribbon','flourish','corners','orbit','signal','ribbon','ink','corners','flourish']}
HEADING_PATHS={
 'ink':'<path class="ph-line" d="M9 127Q230 117 584 125M42 135Q302 125 536 133"/><circle class="ph-dot" cx="20" cy="126" r="3"/>',
 'corners':'<path class="ph-wash" d="M12 15h560v111H12z"/><path class="ph-line" d="M4 38V7h45M551 7h42v31M593 107v30h-42M49 137H4v-30"/><path class="ph-detail" d="M569 16h13v13h-13z"/>',
 'orbit':'<ellipse class="ph-wash" cx="300" cy="73" rx="294" ry="65"/><ellipse class="ph-line" cx="300" cy="73" rx="294" ry="65"/><path class="ph-trace" d="M88 29Q288-14 519 38"/><circle class="ph-dot" cx="577" cy="48" r="4"/>',
 'ribbon':'<path class="ph-wash" d="M2 106L575 85l22 41-573 18z"/><path class="ph-line" d="M14 126l568-22"/><path class="ph-detail" d="M567 112l18 15-25 9"/>',
 'signal':'<path class="ph-wash" d="M0 9h15v125H0z"/><path class="ph-line" d="M2 9v125M13 28v91M32 131h560"/><path class="ph-trace" d="M32 131h560"/><circle class="ph-dot" cx="41" cy="131" r="3"/>',
 'flourish':'<path class="ph-line" d="M10 119Q80 142 165 123T340 125T540 122q25-8 39 1t-8 10"/><path class="ph-trace" d="M459 18q42-23 80-5t47 5"/><path class="ph-detail" d="M561 4l6 8-6 8-6-8z"/>'}
def heading_frame(title,design,role='section'):
 return '<div class="px-heading" data-heading-design="'+design+'" data-heading-role="'+role+'">'+title+'<svg class="px-heading-decor" viewBox="0 0 600 150" preserveAspectRatio="none" fill="none" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg">'+HEADING_PATHS[design]+'</svg></div>'

def decorate_service_page(text,kind):
 tree=Tree(text);edits=[]
 for node in tree.nodes:
  key=node['attrs'].get('data-service-section')
  if not key:continue
  header=next(n for n in tree.nodes if n['attrs'].get('class')=='sy-scene-heading' and node['open_end']<=n['start']<node['close_start']);title=text[header['open_end']:header['close_start']];index=node['attrs']['data-chapter'];label=ART[kind][key][0];design=HEADING_DESIGNS[kind][list(ART[kind]).index(key)]
  inner='<div class="px-title"><span class="px-eyebrow">'+html.escape(label)+'</span>'+heading_frame(title,design)+'</div>'+artwork(kind,key,index)
  edits.append((header['open_end'],header['close_start'],inner))
 for a,b,replacement in sorted(edits,reverse=True):text=text[:a]+replacement+text[b:]
 # Main page and financial hero headings use the same family, each with its own motion treatment.
 tree=Tree(text);edits=[]
 for node in tree.nodes:
  if node['attrs'].get('class')=='ps-page-title':edits.append((node['start'],node['end'],heading_frame(text[node['start']:node['end']],{'contact':'ink','privacy':'orbit','disclaimer':'signal','terms':'corners'}[kind],'page')))
  if node['tag']=='h1':edits.append((node['start'],node['end'],heading_frame(text[node['start']:node['end']],{'contact':'ribbon','privacy':'corners','disclaimer':'flourish','terms':'ink'}[kind],'hero')))
 for a,b,replacement in sorted(edits,reverse=True):text=text[:a]+replacement+text[b:]
 # A distinct, non-repeating large illustration identifies each document at its frontispiece.
 first=next(iter(ART[kind]));hero_art=artwork(kind,first,'00').replace('px-'+kind+'-'+first,'px-cover-'+kind+'-'+first).replace('class="px-art ','class="px-art px-cover-art ')
 start=text.index('<span class="ps-page-mark"');end=text.index('</span>',start)+7;text=text[:start]+hero_art+text[end:]
 # Collage only adjacent, prose-led sections. Reading order and all source nodes are retained.
 pairs={
  'contact':[],
  'privacy':[('advertising','external'),('providers','grounds'),('retention','rights'),('regional','children')],
  'disclaimer':[('rights','boundary'),('publisher','illustrations'),('risk','certainty')],
  'terms':[('rights','agreement'),('contributions','tools'),('accounts','external'),('liability','availability')]
 }
 for first,second in pairs[kind]:
  tree=Tree(text);a=next(n for n in tree.nodes if n['attrs'].get('data-service-section')==first);b=next(n for n in tree.nodes if n['attrs'].get('data-service-section')==second)
  assert not text[a['end']:b['start']].strip(),(kind,first,second,'Non-adjacent collage sections')
  text=text[:a['start']]+'<div class="px-collage px-collage-'+first+'-'+second+'" data-service-collage="true">'+text[a['start']:b['end']]+'</div>'+text[b['end']:]
 ambient='<div class="px-ambient" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>'
 needle='<div class="about-wrap">';assert needle in text;text=text.replace(needle,needle+ambient,1)
 return text
