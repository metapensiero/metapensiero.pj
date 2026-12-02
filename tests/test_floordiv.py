# -*- coding: utf-8 -*-
# :Project:  metapensiero.pj -- tests for floor division (// and //=)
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


def test_floordiv_basic():
    js = _translate("""
        x = 5 // 2
    """)
    assert 'Math.floor((5 / 2))' in js


def test_floordiv_binary_search_mid():
    js = _translate("""
        def binary_search(start, end):
            mid = (start + end) // 2
            return mid
    """)
    assert 'mid = Math.floor(((start + end) / 2));' in js


def test_floordiv_augassign():
    js = _translate("""
        x = 7
        x //= 2
    """)
    assert 'x = Math.floor((x / 2));' in js


def test_augassign_default_preserved():
    js = _translate("""
        x = 1
        x += 2
    """)
    assert 'x += 2;' in js


def test_floordiv_negative():
    js = _translate("""
        x = -5 // 2
    """)
    assert 'Math.floor(((- 5) / 2))' in js
