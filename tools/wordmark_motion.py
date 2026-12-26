"""Decorate only the existing linked SCALAR YIELD wordmark, never the logo icon."""
import re
ART='''<svg class="sy-wordmark-motion" data-header-name-motion="true" aria-hidden="true" focusable="false" viewBox="0 0 800 120" preserveAspectRatio="none"><defs><radialGradient id="sy-name-ball" cx="28%" cy="24%" r="76%"><stop offset="0" stop-color="#fff4df"/><stop offset=".3" stop-color="#e3bb83"/><stop offset=".7" stop-color="#bb6e3c"/><stop offset="1" stop-color="#743b24"/></radialGradient><path id="sy-name-orbit-one" d="M8 60a392 48 0 1 0 784 0a392 48 0 1 0 -784 0"/><path id="sy-name-orbit-two" d="M20 81C146 4 646 4 780 39C654 116 154 116 20 81Z"/></defs><use class="wm-ring" href="#sy-name-orbit-one"/><use class="wm-ring wm-ring-two" href="#sy-name-orbit-two"/><path class="wm-stream" d="M45 88C190 115 612 2 755 32"/><circle class="wm-ball" r="6"><animateMotion dur="17s" repeatCount="indefinite"><mpath href="#sy-name-orbit-one"/></animateMotion></circle><circle class="wm-ball wm-ball-small" r="4"><animateMotion dur="23s" begin="-9s" repeatCount="indefinite"><mpath href="#sy-name-orbit-two"/></animateMotion></circle><circle class="wm-ball wm-ball-small" r="3.5"><animateMotion dur="17s" begin="-8.5s" repeatCount="indefinite"><mpath href="#sy-name-orbit-one"/></animateMotion></circle></svg>'''

def add_wordmark_motion(text):
 if 'data-header-name-motion="true"' in text:return text
 pattern=r'(<a\b[^>]*class=["\'][^"\']*\btopbar-title\b[^"\']*["\'][^>]*>)'
 result,n=re.subn(pattern,lambda m:m[1]+ART,text,count=1)
 assert n==1,'Expected the existing linked header name'
 return result
