"""Apply the publisher-provided and approved founder narrative to the existing About page."""
from pathlib import Path
import re
from bespoke_design import Tree
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'public/about/index.html';s=p.read_text()
sections=[n for n in Tree(s).nodes if n['tag']=='section' and 'ab-sec' in n['attrs'].get('class','').split()]
assert len(sections)==10
content=[
'''<h2>About <em>Scalar Yield</em></h2>
<p class="ab-lead">A personal ambition for a better life. A broader purpose: making financial understanding more accessible.</p>
<p>Scalar Yield is an independent publication founded by Kushal Kumar Daga to share what he learns about finance, business and the world around him. It brings together practical experience, financial education and clearly identified personal opinion.</p>
<p>Its starting point is everyday life: how households manage money, how small businesses operate, and how wider economic events connect with both. Its tools and data are there to help readers examine a question for themselves—not simply accept somebody else’s conclusion.</p>
<p>Scalar Yield does not promise wealth or prescribe one path to success. It is a place to learn, question assumptions and think independently. It is education and experience, not personalised advice.</p>''',
'''<h2>Purpose, mission <em>and vision</em></h2>
<p>One purpose connects the founder’s story, the publication and the tools being built around it.</p>
<ul class="pmv">
<li><h3>Purpose</h3><p>To make financial understanding more accessible, particularly to middle-class families, lower-income individuals and small businesses whose everyday questions deserve thoughtful attention.</p></li>
<li><h3>Mission</h3><p>To share learning from practical experience, explain relevant world events in plain language, distinguish personal opinion from reported facts, and provide tools that help readers explore their own questions.</p></li>
<li><h3>Vision</h3><p>A world where someone’s background or income does not determine their access to financial understanding—and where more people have the knowledge to work towards a better quality of life, without being promised a guaranteed outcome.</p></li>
</ul>''',
'''<h2>From Ambikapur, <em>with a bigger ambition</em></h2>
<div class="fs"><div>
<p class="ab-lead"><strong>Kushal Kumar Daga</strong> grew up in a middle-class family in Ambikapur, a small town in Chhattisgarh. A wealthy lifestyle was not something he grew up with—but it was something he wanted to build.</p>
<p>That ambition drew him towards finance. He spent much of his time learning about money, trying to understand how it is earned, managed and grown. He performed well academically and chose to pursue Chartered Accountancy—a path that connected his interest in finance with an understanding of how businesses and households function.</p>
<p>He worked hard and received an offer from one of the Big Four firms. It was an opportunity that could have taken him towards the professional life he had imagined. But his ambition was beginning to change.</p>
<p>Kushal still wanted a better standard of living. What changed was the scope of that ambition: he wanted more people to have the understanding and opportunities to build a better life, too.</p>
<p>Rather than take the Big Four opportunity, he chose to pursue his articleship at a small firm in his hometown. He wanted to learn close to local business owners, middle-class families and lower-income individuals—to understand their business operations, financial management and everyday realities beyond textbooks.</p>
<p>His questions went beyond how much someone earns. What do people with different financial circumstances do differently? What choices are genuinely available to them? And what can each learn from the other?</p>
<p>Scalar Yield grew out of the desire to share that learning as it develops: experiences from articleship, views on finance and business, and personal perspectives on events around the world. It is not about having every answer. It is about making the learning process useful to others.</p>
</div><div><ul class="fs-line">
<li><time>01 · The roots</time><b>Ambikapur, Chhattisgarh</b><span>A middle-class upbringing and a personal ambition to build a better standard of living.</span></li>
<li><time>02 · The direction</time><b>A path into finance</b><span>Strong academics, sustained interest in money and a decision to pursue Chartered Accountancy.</span></li>
<li><time>03 · The choice</time><b>Learning close to home</b><span>A small-firm articleship in his hometown, chosen over a Big Four offer to understand local businesses and households.</span></li>
<li><time>04 · The publication</time><b>Learning worth sharing</b><span>Scalar Yield: experience, education, personal opinion and tools for independent exploration.</span></li>
</ul><p>The story is about a direction and a purpose—not a claim that one qualification, job or financial decision guarantees success. Kushal’s perspectives can evolve as he learns.</p></div></div>''',
'''<h2>Who this is <em>for</em></h2>
<p>Financial questions do not begin at a particular income level. The publication is intended for readers who want to understand more, whatever their starting point.</p>
<ul class="who">
<li><span class="who-n">01</span><h3>Middle-class families</h3><p>People balancing everyday expenses, savings, borrowing and hopes for a better future.</p></li>
<li><span class="who-n">02</span><h3>Lower-income individuals</h3><p>Readers whose financial choices are shaped by limited resources and real constraints—not a lack of ambition.</p></li>
<li><span class="who-n">03</span><h3>Small businesses</h3><p>Owners and learners exploring business operations, cash flow, costs and financial management.</p></li>
<li><span class="who-n">04</span><h3>Students and early earners</h3><p>People building a foundation in finance and connecting academic concepts with practical questions.</p></li>
<li><span class="who-n">05</span><h3>Curious market readers</h3><p>Readers looking to understand instruments, historical observations and the limitations behind a number.</p></li>
<li><span class="who-n">06</span><h3>World observers</h3><p>People seeking concise context on global events and a clearly identified personal perspective alongside it.</p></li>
</ul>''',
'''<h2>How learning becomes <em>a publication</em></h2>
<p>Experience can start a question. It does not, by itself, prove a general rule. These are the principles for turning a question into something useful to share.</p>
<ul class="steps">
<li><b>Observe — Start with a real question</b><span>A practical experience, a financial concept or a world event provides the starting point. Personal observations are not presented as universal facts.</span></li>
<li><b>Research — Look beyond one experience</b><span>Check relevant sources and dates, consider the context and acknowledge gaps. Private client or household information is not material to publish without an appropriate basis.</span></li>
<li><b>Separate — Identify the kind of statement</b><span>Distinguish sourced facts, personal experience, interpretation, assumptions and opinion so the reader knows what they are looking at.</span></li>
<li><b>Explain — Make it understandable</b><span>Use concise summaries, plain-language explanations and visible calculations where relevant. A summary should not turn uncertainty into certainty.</span></li>
<li><b>Review — Stay open to correction</b><span>Consider credible corrections and new evidence. Learning continues after publication, and a perspective may change.</span></li>
</ul>''',
'''<h2>Four principles, <em>one clear boundary</em></h2>
<p>The aim is to share understanding without overstating what an experience, opinion or dataset can establish.</p>
<ul class="pg-rules">
<li><b>Experience is identified</b><span>Personal learning and observations are described as such, not turned into invented case studies or claims about everyone.</span></li>
<li><b>Facts and opinions are distinct</b><span>Reported information needs attributable context. Kushal’s interpretation is a perspective readers can question—not a substitute for evidence.</span></li>
<li><b>Limitations stay visible</b><span>Dates, assumptions, missing information and the difference between a saved snapshot and a live value matter.</span></li>
<li><b>Readers keep the decision</b><span>General education cannot account for every reader’s income, obligations, goals or risk. Tools do not turn general information into personal advice.</span></li>
</ul>''',
'''<div class="edu"><div><h2>Experience and education. <em>Not advice.</em></h2>
<p>Scalar Yield shares educational information, personal experience and opinion. It does not provide personalised financial, investment, tax or legal advice, and it does not manage readers’ money.</p>
<p>An experience from articleship is not an assessment of your circumstances. A calculator result is an illustration based on inputs and assumptions—not a recommendation. A view on a world event is an interpretation—not a prediction or a direction to act.</p>
<p>Readers remain responsible for their decisions. Where individual circumstances call for professional advice, consult a suitably qualified professional.</p></div><div><ul class="edu-list">
<li>No promises of wealth or a particular lifestyle</li><li>No guaranteed returns or outcomes</li><li>No personalised buy, sell or hold recommendations</li><li>No invented experience, qualifications or results</li><li>No access to readers’ money, accounts or credentials</li>
</ul></div></div>''',
'''<h2>What Scalar Yield <em>brings together</em></h2>
<p>One publication, several ways to learn. Editorial content develops alongside the existing tools and data; this is not a promise of a fixed publication schedule.</p>
<ul class="cover">
<li><span class="cv-ico" aria-hidden="true">01</span><div><h3>Experience, news and personal views</h3><p>The editorial vision is to share lessons from practical learning, concise summaries of events around the world, and Kushal’s clearly identified opinions. Reported facts, personal experience and commentary should remain distinct.</p></div></li>
<li><span class="cv-ico" aria-hidden="true">02</span><div><h3>Calculators</h3><p>Twenty-seven existing personal and corporate finance calculators help readers explore inputs, formulas and assumptions. Results are educational illustrations, not personalised recommendations.</p></div></li>
<li><span class="cv-ico" aria-hidden="true">03</span><div><h3>Instruments and historical data</h3><p>The selected instrument section contains 30,456 records across 18 category groupings and 69 lanes. Existing numerical values and dated charts are historical snapshots, not live quotes. Missing data and source limitations remain visible.</p></div></li>
<li><span class="cv-ico" aria-hidden="true">04</span><div><h3>Money Atlas and global context</h3><p>Country-level information and global financial context help readers explore how economic circumstances differ. Sources, dates, coverage and limitations should be read alongside the figures.</p></div></li>
</ul>''',
'''<h2>A personal voice. <em>An accountable publisher.</em></h2>
<p>Kushal Kumar Daga is the founder, writer and publisher of Scalar Yield. The publication reflects his curiosity, practical learning and perspectives—not the views of every person or organisation connected with his professional journey.</p>
<p>No display advertising is running on Scalar Yield. If advertising is enabled, it must be clearly distinguished from editorial content and must not buy favourable coverage, sponsored rankings or a predetermined conclusion.</p>
<p>The ambition to make financial understanding accessible does not justify exaggerated success stories, invented experience, undisclosed paid recommendations or get-rich-quick claims.</p>
<ul class="promi"><li><b>A named publisher</b><span>A person stands behind the publication and can be reached through the contact page.</span></li><li><b>Independence of perspective</b><span>A personal opinion is identified as a personal opinion, not presented as an employer’s or professional body’s position.</span></li></ul>''',
'''<h2>Tools can assist. <em>Responsibility stays human.</em></h2>
<p>Automated tools may assist with research organisation, drafting, validation and presentation. They do not create Kushal’s lived experience, establish a qualification or replace the need to check a claim. The named publisher remains accountable.</p>
<p>Material should be checked for evidence, originality, licensing, privacy, misleading claims and safety. Unverified drafts are not presented as personally reviewed work, and a lack of evidence is a reason to hold or revise material—not invent a result.</p>
<ul class="promi"><li><b>Experience is not generated</b><span>No fabricated anecdotes, client stories, quotations, qualifications or financial results.</span></li><li><b>Private means private</b><span>Learning from practical work does not make confidential business or household information public material.</span></li><li><b>Learning stays open</b><span>Questions, credible corrections and new evidence can improve what is published.</span></li></ul>'''
]
for node,body in reversed(list(zip(sections,content))):s=s[:node['open_end']]+'\n'+body+'\n'+s[node['close_start']:]
s=s.replace('Money decisions, settled by <span class="flip">arithmetic</span> — not opinion.','From Ambikapur.<br>For a wider <em>understanding.</em>')
s=s.replace('Clarity for every money move</p>','Experience. Education. Perspective.</p>',1)
s=re.sub(r'(<p class="hero-lede">).*?(</p>)',lambda m:m[1]+'<strong>Scalar Yield</strong> began with Kushal Kumar Daga’s ambition for a better life—and a growing desire to make financial understanding accessible to more people. Practical learning, personal perspectives and tools for thinking independently.'+m[2],s,count=1,flags=re.S)
s=s.replace('A source-led publisher’s perspective','Founded by Kushal Kumar Daga').replace('Education. Not stock tips.','Experience and education. Not advice.')
# A single founder note replaces unrelated rotating numerical illustrations.
a=s.index('<div class="note-track">');b=s.index('<div class="note-foot">',a)
s=s[:a]+'''<div class="author-note-static"><div class="note-pane"><p class="note-q">A bigger ambition, rooted at home.</p><div class="note-row"><span>Roots</span><b>Ambikapur, Chhattisgarh</b></div><div class="note-row"><span>Path</span><b>Chartered Accountancy</b></div><div class="note-row"><span>Learning</span><b>A small-firm articleship</b></div><div class="note-row"><span>Purpose</span><b>Understanding, shared</b></div><p class="note-fine">A founder’s journey—not a promise of wealth. The publication shares experience, education and personal opinion.</p></div></div></div>\n          '''+s[b:]
s=re.sub(r'<span class="note-ctl">.*?</span>','',s,count=1,flags=re.S);s=re.sub(r'<span class="note-dots".*?</span>','',s,count=1,flags=re.S);s=s.replace('From the money desk','Behind the publication',1).replace('the working, always shown','experience · education · perspective',1)
s=s.replace('A calculator that hides its formula is asking for faith.','Learning is more useful when it is shared.').replace('These desks are free, need no account and store nothing. If one produces a number you cannot reconcile, send the page, the inputs and the figure &mdash; it gets checked.','Have a question, a different perspective or a correction? Share the page and the point you would like us to examine. Thoughtful questions are part of how the publication learns.').replace('Write to the desk','Write to the publisher')
s=s.replace('About Scalar Yield: an independent financial-education publication by Kushal Kumar Daga. What it covers, how it is made, and the standards every page is held to.','Kushal Kumar Daga’s journey from Ambikapur, the purpose behind Scalar Yield, and its mission to share experience, financial education and personal perspectives.').replace('About Scalar Yield: an independent financial-education publication by Kushal Kumar Daga.','Meet Kushal Kumar Daga, the founder of Scalar Yield. From Ambikapur to a publication built around financial education, practical learning and personal perspective.')
assert len([n for n in Tree(s).nodes if n['tag']=='section' and 'ab-sec'in n['attrs'].get('class','').split()])==10
assert 'is a chartered accountant' not in s.lower() and 'Years spent checking' not in s
p.write_text(s)
print('Updated existing About source only.')
