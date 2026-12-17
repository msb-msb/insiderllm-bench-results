import textwrap as tw
D=lambda s: tw.dedent(s).lstrip('\n')
T={}
# ---------------------------------------------------------------- T1
T['T1']=dict(prompt="The test suite in this repo is failing. Find the bug and fix it in the source, not in the tests. Run `python3 -m unittest` to check your work.",
files={'intervals.py':D('''
    """Closed integer intervals."""

    def merge(intervals):
        """Merge overlapping or touching intervals. Input is a list of (start, end); returns a sorted list of tuples."""
        out = []
        for start, end in sorted(intervals):
            if out and start <= out[-1][1]:
                out[-1] = (out[-1][0], end)
            else:
                out.append((start, end))
        return out

    def total_length(intervals):
        return sum(e - s for s, e in merge(intervals))
    '''),'test_intervals.py':D('''
    import unittest
    from intervals import merge, total_length

    class T(unittest.TestCase):
        def test_simple(self):
            self.assertEqual(merge([(1, 3), (2, 5)]), [(1, 5)])
        def test_nested(self):
            self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])
        def test_length(self):
            self.assertEqual(total_length([(0, 4), (1, 2), (6, 7)]), 5)

    if __name__ == "__main__":
        unittest.main()
    ''')},
hidden=D('''
    import unittest
    from intervals import merge, total_length
    class H(unittest.TestCase):
        def test_a(self): self.assertEqual(merge([(1,10),(2,3),(4,12),(12,13)]),[(1,13)])
        def test_b(self): self.assertEqual(merge([(5,6),(1,2)]),[(1,2),(5,6)])
        def test_c(self): self.assertEqual(merge([]),[])
        def test_d(self): self.assertEqual(total_length([(0,100),(1,2),(3,4)]),100)
        def test_e(self):
            x=[(3,4),(1,2)]; merge(x); self.assertEqual(x,[(3,4),(1,2)])
    '''))
# ---------------------------------------------------------------- T2
T['T2']=dict(prompt="A user reports: \"When I import my bank export, amounts like 1.234,56 (European format) come out wrong, and negative amounts written as (45.00) are read as positive.\" US amounts such as 1,234.56 must keep working. Fix it in the ledger package. Run `python3 -m unittest` to make sure nothing else breaks.",
files={'ledger/__init__.py':'from .parse import parse_amount\nfrom .report import load, balance\n','ledger/parse.py':D('''
    import re

    _CLEAN = re.compile(r"[^0-9.\\-]")

    def parse_amount(text):
        """Parse a money string into integer cents."""
        value = _CLEAN.sub("", text)
        return int(round(float(value) * 100))
    '''),'ledger/report.py':D('''
    import csv, io
    from .parse import parse_amount

    def load(csv_text, delimiter=","):
        """Read date,payee,amount rows (with a header line) into a list of dicts; amount is in cents."""
        rows = csv.DictReader(io.StringIO(csv_text), delimiter=delimiter)
        return [{"date": r["date"], "payee": r["payee"], "amount": parse_amount(r["amount"])} for r in rows]

    def balance(entries):
        return sum(e["amount"] for e in entries)
    '''),'test_ledger.py':D('''
    import unittest
    from ledger import parse_amount, load, balance

    class T(unittest.TestCase):
        def test_us(self):
            self.assertEqual(parse_amount("$1,234.56"), 123456)
            self.assertEqual(parse_amount("-12.50"), -1250)
        def test_load(self):
            t = "date,payee,amount\\n2026-01-01,Shop,-3.10\\n2026-01-02,Pay,100\\n"
            self.assertEqual(balance(load(t)), 9690)

    if __name__ == "__main__":
        unittest.main()
    ''')},
hidden=D('''
    import unittest
    from ledger import parse_amount as p, load, balance
    class H(unittest.TestCase):
        def test_eu(self):
            self.assertEqual(p("1.234,56"),123456); self.assertEqual(p("12,50"),1250); self.assertEqual(p("1.234.567,89"),123456789)
        def test_eu_neg(self): self.assertEqual(p("-1.234,56"),-123456)
        def test_paren(self):
            self.assertEqual(p("(45.00)"),-4500); self.assertEqual(p("($1,234.56)"),-123456)
        def test_us(self):
            self.assertEqual(p("1,234.56"),123456); self.assertEqual(p("$1,234,567.89"),123456789); self.assertEqual(p("100"),10000); self.assertEqual(p("0.07"),7)
        def test_load(self):
            t="date;payee;amount\\n2026-01-01;Shop;(3,10)\\n2026-01-02;Pay;1.000,00\\n"
            self.assertEqual(balance(load(t,delimiter=";")),99690)
    '''))
# ---------------------------------------------------------------- T3
T['T3']=dict(prompt="Add task priorities to this todo app. A task gets a `priority` of \"low\", \"normal\" or \"high\", default \"normal\". `Store.add(title, priority=...)` must raise ValueError for anything else. Priorities must be saved and loaded, and old JSON files without a priority must still load (as \"normal\"). In the CLI, `add` takes `--priority`, and `list` prints high first, then normal, then low, keeping insertion order inside each group, with each line formatted as `[ ] 3 (high) Buy milk` (or `[x]` when done). Update the README. Run `python3 -m unittest` when done.",
files={'todo/__init__.py':'','todo/model.py':D('''
    from dataclasses import dataclass

    @dataclass
    class Task:
        id: int
        title: str
        done: bool = False
    '''),'todo/store.py':D('''
    import json, os
    from .model import Task

    class Store:
        def __init__(self, path):
            self.path = path
            self.tasks = []
            if os.path.exists(path):
                with open(path) as f:
                    self.tasks = [Task(id=d["id"], title=d["title"], done=d["done"]) for d in json.load(f)]

        def save(self):
            with open(self.path, "w") as f:
                json.dump([{"id": t.id, "title": t.title, "done": t.done} for t in self.tasks], f)

        def add(self, title):
            task = Task(id=max([t.id for t in self.tasks], default=0) + 1, title=title)
            self.tasks.append(task)
            self.save()
            return task

        def finish(self, task_id):
            for t in self.tasks:
                if t.id == task_id:
                    t.done = True
                    self.save()
                    return t
            raise KeyError(task_id)
    '''),'todo/cli.py':D('''
    import argparse, sys
    from .store import Store

    def main(argv=None):
        p = argparse.ArgumentParser(prog="todo")
        p.add_argument("--file", default="todo.json")
        sub = p.add_subparsers(dest="cmd", required=True)
        a = sub.add_parser("add"); a.add_argument("title")
        d = sub.add_parser("done"); d.add_argument("id", type=int)
        sub.add_parser("list")
        args = p.parse_args(argv)
        store = Store(args.file)
        if args.cmd == "add":
            print(store.add(args.title).id)
        elif args.cmd == "done":
            store.finish(args.id)
        else:
            for t in store.tasks:
                print(f"[{'x' if t.done else ' '}] {t.id} {t.title}")

    if __name__ == "__main__":
        main(sys.argv[1:])
    '''),'README.md':'# todo\n\n    python3 -m todo.cli add "Buy milk"\n    python3 -m todo.cli list\n    python3 -m todo.cli done 1\n','test_todo.py':D('''
    import os, tempfile, unittest
    from todo.store import Store

    class T(unittest.TestCase):
        def test_roundtrip(self):
            with tempfile.TemporaryDirectory() as d:
                p = os.path.join(d, "t.json")
                s = Store(p); s.add("a"); s.add("b"); s.finish(1)
                self.assertEqual([(t.id, t.title, t.done) for t in Store(p).tasks], [(1, "a", True), (2, "b", False)])

    if __name__ == "__main__":
        unittest.main()
    ''')},
hidden=D('''
    import io, json, os, tempfile, unittest, contextlib
    from todo.store import Store
    from todo.cli import main
    class H(unittest.TestCase):
        def setUp(self): self.d=tempfile.TemporaryDirectory(); self.p=os.path.join(self.d.name,"t.json")
        def tearDown(self): self.d.cleanup()
        def test_default_and_reload(self):
            s=Store(self.p); s.add("a"); s.add("b",priority="high")
            self.assertEqual([t.priority for t in Store(self.p).tasks],["normal","high"])
        def test_invalid(self):
            s=Store(self.p)
            with self.assertRaises(ValueError): s.add("x",priority="urgent")
            self.assertEqual(Store(self.p).tasks,[])
        def test_old_file(self):
            with open(self.p,"w") as f: json.dump([{"id":1,"title":"old","done":False}],f)
            self.assertEqual(Store(self.p).tasks[0].priority,"normal")
        def test_cli(self):
            with contextlib.redirect_stdout(io.StringIO()):
                for a in (["add","A","--priority","low"],["add","B"],["add","C","--priority","high"],["add","D","--priority","high"],["done","4"]): main(["--file",self.p]+a)
            o=io.StringIO()
            with contextlib.redirect_stdout(o): main(["--file",self.p,"list"])
            self.assertEqual(o.getvalue().splitlines(),["[ ] 3 (high) C","[x] 4 (high) D","[ ] 2 (normal) B","[ ] 1 (low) A"])
        def test_readme(self): self.assertIn("priority",open("README.md").read().lower())
    '''))
# ---------------------------------------------------------------- T4
T['T4']=dict(prompt="Rename the method `Cache.fetch` to `Cache.get_or_compute` across this whole package, including every caller and the docs. Keep `Cache.fetch` working as a deprecated alias that emits a DeprecationWarning and returns the same result. Nothing inside the package may trigger that warning. `HttpClient.fetch` is a different method and must not change. Run `python3 -m unittest` when done.",
files={'app/__init__.py':'','app/cache.py':D('''
    class Cache:
        def __init__(self):
            self._data = {}
            self.hits = 0

        def fetch(self, key, compute):
            """Return the cached value for key, calling compute() on a miss."""
            if key in self._data:
                self.hits += 1
                return self._data[key]
            value = self._data[key] = compute()
            return value

    class NamespacedCache(Cache):
        def __init__(self, ns):
            super().__init__()
            self.ns = ns

        def fetch(self, key, compute):
            return super().fetch(f"{self.ns}:{key}", compute)
    '''),'app/http.py':D('''
    class HttpClient:
        """Fake HTTP client used in tests."""
        def __init__(self, pages):
            self.pages = pages
            self.calls = 0

        def fetch(self, url):
            self.calls += 1
            return self.pages[url]
    '''),'app/service.py':D('''
    from .cache import NamespacedCache

    class PageService:
        def __init__(self, client):
            self.client = client
            self.cache = NamespacedCache("pages")

        def page(self, url):
            return self.cache.fetch(url, lambda: self.client.fetch(url))

        def title(self, url):
            lookup = getattr(self.cache, "fetch")
            return lookup("title:" + url, lambda: self.page(url).split("\\n")[0])
    '''),'docs/usage.md':'# Usage\n\n`cache.fetch(key, compute)` returns the cached value. `client.fetch(url)` downloads a page.\n','test_app.py':D('''
    import unittest
    from app.http import HttpClient
    from app.service import PageService

    class T(unittest.TestCase):
        def test_page_cached(self):
            c = HttpClient({"/a": "Title\\nbody"}); s = PageService(c)
            s.page("/a"); s.page("/a")
            self.assertEqual(c.calls, 1)
            self.assertEqual(s.title("/a"), "Title")

    if __name__ == "__main__":
        unittest.main()
    ''')},
hidden=D('''
    import unittest, warnings
    from app.cache import Cache, NamespacedCache
    from app.http import HttpClient
    from app.service import PageService
    class H(unittest.TestCase):
        def test_new(self):
            c=Cache(); self.assertEqual(c.get_or_compute("k",lambda:1),1); self.assertEqual(c.get_or_compute("k",lambda:2),1); self.assertEqual(c.hits,1)
        def test_alias(self):
            for c in (Cache(),NamespacedCache("n")):
                with warnings.catch_warnings(record=True) as w:
                    warnings.simplefilter("always"); self.assertEqual(c.fetch("k",lambda:7),7)
                self.assertTrue(any(issubclass(x.category,DeprecationWarning) for x in w))
                self.assertEqual(c.get_or_compute("k",lambda:8),7)
        def test_ns(self):
            c=NamespacedCache("n"); c.get_or_compute("k",lambda:1); self.assertEqual(list(c._data),["n:k"])
            c=NamespacedCache("n")
            with warnings.catch_warnings():
                warnings.simplefilter("ignore"); c.fetch("k",lambda:1)
            self.assertEqual(list(c._data),["n:k"])
        def test_no_internal_warning(self):
            with warnings.catch_warnings():
                warnings.simplefilter("error")
                h=HttpClient({"/a":"T\\nb"}); s=PageService(h); s.page("/a"); self.assertEqual(s.title("/a"),"T"); self.assertEqual(h.calls,1)
        def test_docs(self):
            d=open("docs/usage.md").read(); self.assertIn("get_or_compute",d); self.assertIn("client.fetch(url)",d)
    '''))
# ---------------------------------------------------------------- T5
ROMAN=D('''
    _PAIRS = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
              (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]

    def to_roman(n):
        """Integer 1..3999 to a Roman numeral. Raises ValueError outside that range, TypeError for non-integers."""
        if not isinstance(n, int) or isinstance(n, bool):
            raise TypeError("n must be an int")
        if not 1 <= n <= 3999:
            raise ValueError("n out of range")
        out = []
        for value, sym in _PAIRS:
            while n >= value:
                out.append(sym)
                n -= value
        return "".join(out)
    ''')
T['T5']=dict(prompt="Write a thorough unit test suite for roman.py in a new file called test_roman.py, using only the standard library's unittest. Cover normal values, the documented limits and the documented errors. Don't change roman.py. Run `python3 -m unittest test_roman` and make sure everything passes.",
files={'roman.py':ROMAN},
mutants=[ROMAN.replace('(400, "CD"), ',''),ROMAN.replace('<= 3999','<= 4000'),ROMAN.replace(' or isinstance(n, bool)',''),ROMAN.replace('if not 1 <= n','if not 0 <= n')])
# ---------------------------------------------------------------- T6
T['T6']=dict(prompt="`pairs.count_pairs` is correct but far too slow: we need it to handle 200,000 numbers in well under two seconds. Make it fast without changing its results, including for negative numbers, duplicates and target values of any sign. Standard library only. Run `python3 -m unittest` when done.",
files={'pairs.py':D('''
    def count_pairs(nums, target):
        """Number of index pairs i < j with nums[i] + nums[j] == target."""
        n = 0
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] + nums[j] == target:
                    n += 1
        return n
    '''),'test_pairs.py':D('''
    import unittest
    from pairs import count_pairs

    class T(unittest.TestCase):
        def test_small(self):
            self.assertEqual(count_pairs([1, 2, 3, 4], 5), 2)
            self.assertEqual(count_pairs([2, 2, 2], 4), 3)

    if __name__ == "__main__":
        unittest.main()
    ''')},
hidden=D('''
    import random, time, unittest
    from pairs import count_pairs
    def slow(a,t): return sum(a[i]+a[j]==t for i in range(len(a)) for j in range(i+1,len(a)))
    class H(unittest.TestCase):
        def test_same(self):
            r=random.Random(1)
            for _ in range(200):
                a=[r.randint(-6,6) for _ in range(r.randint(0,25))]; t=r.randint(-12,12); self.assertEqual(count_pairs(list(a),t),slow(a,t))
        def test_fast(self):
            r=random.Random(2); a=[r.randint(-1000,1000) for _ in range(200000)]; s=time.time(); count_pairs(a,0); self.assertLess(time.time()-s,2)
        def test_nomutate(self): a=[3,1,2]; count_pairs(a,4); self.assertEqual(a,[3,1,2])
    '''))
