#!/usr/bin/env python3
"""Guards the article contract: a good article must pass, and each broken one must fail.

    python3 tests/test_article_contract.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import article_contract as ac
import _contract_fixture as fx

fails = 0

def expect_reject(name, mutate):
    global fails
    kw = dict(fx.KW)
    mutate(kw)
    try:
        ac.Article(**kw)
    except ac.ContractError:
        print('  ok   rejects %s' % name)
        return
    print('  FAIL should have rejected %s' % name)
    fails += 1

def expect_accept():
    global fails
    try:
        page = ac.build(ac.Article(**fx.KW))
    except ac.ContractError as e:
        print('  FAIL good article rejected: %s' % e)
        fails += 1
        return
    print('  ok   accepts the complete article (%d bytes)' % len(page))
    if page.count('<h1') != 1:
        print('  FAIL rendered page has %d h1' % page.count('<h1')); fails += 1

print('article contract')
expect_accept()
expect_reject('a title over 62 characters', lambda k: k.update(title='x' * 70))
expect_reject('a description over 158 characters', lambda k: k.update(description='y' * 200))
expect_reject('no sources', lambda k: k.update(sources=[]))
expect_reject('a non-question heading', lambda k: k.update(body=[('A statement', ['word ' * 60])] + fx.body[1:]))
expect_reject('a BLUF that is too short', lambda k: k.update(body=[(fx.body[0][0], ['Too short.'])] + fx.body[1:]))
expect_reject('a body under 720 words', lambda k: k.update(body=fx.body[:2]))
expect_reject('a bad slug', lambda k: k.update(slug='Not A Slug'))
expect_reject('a malformed date', lambda k: k.update(reviewed='5 Nov 2026'))
print('\n%s' % ('all contract tests pass' if not fails else '%d FAILURES' % fails))
sys.exit(1 if fails else 0)
