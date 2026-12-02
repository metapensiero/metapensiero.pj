# -*- coding: utf-8 -*-
# :Project:  metapensiero.pj -- tests for method first argument names
# :License:  GNU General Public License version 3 or later
#

import ast
import textwrap

import pytest

from metapensiero.pj import transformations
from metapensiero.pj.js_ast import JSStatements
from metapensiero.pj.processor.exceptions import UnsupportedSyntaxError
from metapensiero.pj.processor.transforming import Transformer
from metapensiero.pj.processor.util import Block


def _translate(src, es6=True):
    t = Transformer(transformations, JSStatements, es6=es6)
    jsast = t.transform_code(ast.parse(textwrap.dedent(src)))
    return Block(jsast).read()


def test_classmethod_cls_arg():
    js = _translate("""
        class Foo:
            @classmethod
            def create(cls, x):
                return new(cls(x))
    """)
    assert 'static create(x) {' in js
    assert 'return new this(x);' in js


def test_method_custom_self_name():
    js = _translate("""
        class Foo:
            def __init__(me, x):
                me.x = x

            def add(this, y):
                return (this.x + y)
    """)
    assert 'constructor(x) {' in js
    assert 'this.x = x;' in js
    assert 'add(y) {' in js
    assert 'return (this.x + y);' in js


def test_nested_func_with_custom_self_name():
    js = _translate("""
        class Foo:
            def outer(me, x):
                def inner(y):
                    return me.x + y
                def shadowed(me):
                    return me + 1
                return inner(x) + shadowed(x)
    """)
    assert 'inner = (y) => {' in js
    assert 'return (this.x + y);' in js
    assert 'shadowed = (me) => {' in js
    assert 'return (me + 1);' in js


def test_method_no_args_unsupported():
    with pytest.raises(UnsupportedSyntaxError):
        _translate("""
            class Foo:
                def bar():
                    pass
        """)


def test_self_name_does_not_leak_to_sibling_functions():
    js = _translate("""
        class Foo:
            @classmethod
            def create(cls):
                return new(cls())

        def identity(cls):
            return cls
    """)
    assert 'static create() {' in js
    assert 'return new this();' in js
    assert 'function identity(cls) {' in js
    assert 'return cls;' in js
