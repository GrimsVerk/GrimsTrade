"""Several weather modes in one process on one core: multi.py mode,start,end [mode,start,end ...]  (+ runs chained one after another)"""

import datetime as T
import sys
import threading

import sat
import wx


def ch(c):
    for j in c.split("+"):
        m, a, b = j.split(",")
        a, b = T.date.fromisoformat(a), T.date.fromisoformat(b)
        (sat if m == "sa" else wx).main(*(() if m == "sa" else (m,)), a, b)


t = [threading.Thread(target=ch, args=(c,)) for c in sys.argv[1:]]
[x.start() for x in t]
[x.join() for x in t]
