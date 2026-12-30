"""User-authorised homepage-only hero removals; financial examples stay exact."""
import re

def simplify_home_hero(html):
 match=re.search(r'<section class="hero home-hero[^"]*"[^>]*>.*?</section>',html,re.S)
 assert match,'Homepage hero missing'
 old=match[0];new=old
 for pattern in [r'<div class="home-equation".*?</div>',r'<ul class="hero-trust".*?</ul>',r'<div class="note-top">.*?</div>',r'<span class="note-dots".*?</span>',r'<div class="note-prog".*?</div>']:
  new=re.sub(pattern,'',new,flags=re.S)
 assert re.findall(r'<div class="note-pane">(.*?)\n      </div>',old,re.S)==re.findall(r'<div class="note-pane">(.*?)\n      </div>',new,re.S),'Financial examples changed'
 assert old.count('class="note-pane"')==new.count('class="note-pane"')==12
 return html[:match.start()]+new+html[match.end():]
