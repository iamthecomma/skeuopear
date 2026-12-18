#!/usr/bin/env python3
"""Merge KXMLGUI <ActionProperties> attributes into a ui.rc file (FILES1). One <Action name=…/> per name: an existing
entry keeps its other attributes and gets the missing ones; with --keep an attribute the file already sets wins (a
user's own choice), without it ours wins (image generator).
    merge_action_props.py FILE [--keep] 'NAME|ATTR=VALUE' ...    (VALUE may be empty; NAME may hold '::')"""
import re, sys


def merge(s, props, keep):
    m = re.search(r'(<ActionProperties[^>]*>)(.*?)(</ActionProperties>)', s, re.S)
    if not m:
        if '</gui>' not in s:
            return s
        s = s.replace('</gui>', ' <ActionProperties scheme="Default">\n </ActionProperties>\n</gui>')
        m = re.search(r'(<ActionProperties[^>]*>)(.*?)(</ActionProperties>)', s, re.S)
    body = m.group(2)
    for name, attrs in props.items():
        pat = re.compile(r'<Action\s+[^>]*name="%s"[^>]*/>' % re.escape(name))
        hit = pat.search(body)
        if hit:
            el = hit.group(0)
            for k, v in attrs.items():
                if re.search(r'\s%s="' % k, el):
                    if not keep:
                        el = re.sub(r'(\s%s=")[^"]*"' % k, lambda x: x.group(1) + v + '"', el)
                else:
                    el = el[:-2].rstrip() + f' {k}="{v}"/>'
            body = body[:hit.start()] + el + body[hit.end():]
            # a second entry for the same name would apply after ours: drop it
            rest = pat.sub('', body[hit.start() + len(el):])
            body = body[:hit.start() + len(el)] + re.sub(r'\n\s*\n', '\n', rest)
        else:
            body = body.rstrip(' ') + '  <Action name="%s" %s/>\n ' % (name, ' '.join(f'{k}="{v}"' for k, v in attrs.items()))
    return s[:m.start(2)] + body + s[m.end(2):]


def parse(args):
    props = {}
    for a in args:
        name, kv = a.split('|', 1)
        k, v = kv.split('=', 1)
        props.setdefault(name, {})[k] = v
    return props


if __name__ == '__main__':
    path = sys.argv[1]; keep = '--keep' in sys.argv
    props = parse([a for a in sys.argv[2:] if a != '--keep'])
    s = open(path, encoding='utf-8').read(); t = merge(s, props, keep)
    if t != s:
        open(path, 'w', encoding='utf-8').write(t)
