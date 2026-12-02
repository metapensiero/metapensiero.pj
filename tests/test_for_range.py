# -*- coding: utf-8 -*-
# :Project:  metapensiero.pj -- tests for range() transformations
# :License:  GNU General Public License version 3 or later
#

import ast
import textwrap

from metapensiero.pj import transformations
from metapensiero.pj.js_ast import JSStatements
from metapensiero.pj.processor.transforming import Transformer
from metapensiero.pj.processor.util import Block


def _translate(src, es6=False):
    t = Transformer(transformations, JSStatements, es6=es6)
    jsast = t.transform_code(ast.parse(textwrap.dedent(src)))
    return Block(jsast).read()


def test_for_range_ascending():
    js = _translate("""
        for i in range(5):
            x = i
    """)
    assert '(i < _pj_a)' in js
    assert 'i += 1' in js


def test_for_range_positive_step():
    js = _translate("""
        for i in range(0, 10, 2):
            x = i
    """)
    assert '(i < _pj_a)' in js
    assert 'i += 2' in js


def test_for_range_descending():
    js = _translate("""
        for i in range(3, 1, -1):
            x = i
    """)
    assert 'for (var i = 3, _pj_a = 1; (i > _pj_a); i += (- 1))' in js


def test_for_range_descending_step():
    js = _translate("""
        for i in range(10, 0, -2):
            x = i
    """)
    assert 'for (var i = 10, _pj_a = 0; (i > _pj_a); i += (- 2))' in js


def test_for_range_dynamic_step():
    js = _translate("""
        for i in range(a, b, step):
            x = i
    """)
    assert '((_pj_b > 0) ? (i < _pj_a) : (i > _pj_a))' in js
    assert 'i += _pj_b' in js
