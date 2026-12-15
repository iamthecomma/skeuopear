#!/usr/bin/env python3
"""Syntax-check KWin effect scripts (QJSEngine, body never runs): jscheck.py main.js ..."""
import sys
from PySide6.QtCore import QCoreApplication
from PySide6.QtQml import QJSEngine
app = QCoreApplication([]); e = QJSEngine(); bad = 0
for f in sys.argv[1:]:
    r = e.evaluate("(function(){ return;\n" + open(f).read() + "\n})", f)
    bad += r.isError(); print(f, ("SYNTAX ERROR " + r.toString()) if r.isError() else "ok")
sys.exit(bad)
