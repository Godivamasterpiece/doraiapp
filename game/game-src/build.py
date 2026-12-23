"""Validate the trusted card definitions and assemble a standalone game."""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from cards import deck
from judge import evaluate

src = Path(__file__).resolve().parent
html = (src / 'template.html').read_text()
for card in deck:
    tests = card['tests']
    rows = evaluate(card['code'], tests)
    if not all(ok for ok, _ in rows):
        raise ValueError((card['title'], rows))
    for line, replacement in card['bugs']:
        variant = card['code'].splitlines()
        variant[line - 1] = replacement
        if all(ok for ok, _ in evaluate('\n'.join(variant), tests)):
            raise ValueError((card['title'], replacement))
for name in ['style.css', 'layout.js', 'state.js', 'rail.js']:
    marker = '/*' + Path(name).stem.upper() + '*/'
    html = html.replace(marker, (src / name).read_text())
html = html.replace('#JUDGE', (src / 'judge.py').read_text())
data = json.dumps(deck, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
html = html.replace('/*DECK*/', data)
(src.parent / 'prototype.html').write_text(html)
print(len(deck), 'cards,', sum(len(c['tests']) for c in deck), 'cases,',
      sum(len(c['bugs']) for c in deck), 'bugs verified')
