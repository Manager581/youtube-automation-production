"""bundle.py SRC OUT: one standalone file = the scene plus every kit helper it really uses, one statement per line. Prints the true line count."""
import ast, sys, os
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kit"); src, out = sys.argv[1:3]
class Strip(ast.NodeTransformer):   # comments and docstrings do not count as code
    def visit_FunctionDef(s, n): s.generic_visit(n); (n.body.pop(0) if len(n.body) > 1 and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) else None); return n
    visit_ClassDef = visit_FunctionDef
class Unroll(ast.NodeTransformer):   # a list built only for its side effects is really a loop, so write it as one
    def stmts(s, e):
        if isinstance(e, ast.Tuple): return [q for x in e.elts for q in s.stmts(x)]
        if isinstance(e, ast.Constant): return []
        if isinstance(e, ast.IfExp): b, o = s.stmts(e.body), s.stmts(e.orelse); return [ast.If(e.test, b or [ast.Pass()], o)]
        if isinstance(e, (ast.ListComp, ast.List)) and not (isinstance(e, ast.List)): 
            body = s.stmts(e.elt)
            for g in e.generators[::-1]:
                if g.ifs: body = [ast.If(g.ifs[0] if len(g.ifs) == 1 else ast.BoolOp(ast.And(), g.ifs), body, [])]
                body = [ast.For(g.target, g.iter, body, [])]
            return body
        return [ast.Expr(e)]
    def visit_Assign(s, n):   # a, b = 1, 2 becomes two assignments when neither side depends on the other
        t = n.targets[0]
        if len(n.targets) == 1 and isinstance(t, ast.Tuple) and isinstance(n.value, ast.Tuple) and len(t.elts) == len(n.value.elts) and not any(isinstance(e, ast.Starred) for e in t.elts+n.value.elts):
            lhs = {x.id for e in t.elts for x in ast.walk(e) if isinstance(x, ast.Name)}; rhs = {x.id for x in ast.walk(n.value) if isinstance(x, ast.Name)}
            if not lhs & rhs: return [ast.Assign([a], v) for a, v in zip(t.elts, n.value.elts)]
        return n
    def visit_Expr(s, n): return s.stmts(n.value) if isinstance(n.value, (ast.ListComp, ast.IfExp, ast.Tuple)) else n
names = lambda n: {x.id for x in ast.walk(n) if isinstance(x, ast.Name)} | {x.id for x in ast.walk(n) if isinstance(x, ast.Name)}
tree = Strip().visit(ast.parse(open(src).read())); body = [n for n in tree.body if not (isinstance(n, ast.ImportFrom) and n.module in ("bl","extra","nature")) and not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]
if len(sys.argv) > 3: # kit helpers wanted
    defs, imps, order = {}, [], []
    for f in ("bl.py","extra.py"):
        for n in Strip().visit(ast.parse(open(f"{K}/{f}").read())).body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)): defs[n.name] = n; order.append(n.name)
            elif isinstance(n, ast.Assign): [defs.setdefault(t.id, n) for t in ast.walk(n) if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store)]; order.append(id(n)); defs[id(n)] = n
            elif isinstance(n, (ast.Import, ast.ImportFrom)) and not (isinstance(n, ast.ImportFrom) and n.module in ("bl",)): imps.append(n)
    need, todo = set(), set().union(*[names(n) for n in body])
    while todo:
        x = todo.pop()
        if x in defs and x not in need: need.add(x); todo |= names(defs[x])
    used = {id(defs[x]) for x in need}; pre = []; [pre.append(defs[k]) for k in order if id(defs[k]) in used and defs[k] not in pre]; allu = set().union(*[names(n) for n in pre+body]); keep = []
    for n in imps:
        n.names = [a for a in n.names if (a.asname or a.name.split(".")[0]) in allu]; (keep.append(n) if n.names and ast.unparse(n) not in map(ast.unparse, keep) else None)
    body = keep+pre+body
body = Unroll().visit(ast.Module(body, [])).body; txt = "\n".join(ast.unparse(ast.fix_missing_locations(n)) for n in body); txt = "\n".join(l for l in txt.split("\n") if l.strip()); open(out,"w").write(txt+"\n"); print(os.path.basename(out), len(txt.split("\n")), "lines")
