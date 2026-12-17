import sys; sys.path.insert(0, '.')
from tests.test_remediation import _result
from kdd.integrations.llm_rewrite import enrich
from kdd.models import FixKind
r = _result()
sug = [f for f in r.fixes if f.kind is FixKind.SUGGESTION]
print("="*50); print("BEFORE (worded suggestion):"); print("="*50)
for f in sug: print(" -", f.explanation)
class StubRewriter:
    def rewrite(self, fix, context): return "Use `authenticate()` instead of `login()`."
n = enrich(r.fixes, StubRewriter())
print("\n"+"="*50); print(f"AFTER ({n} rewritten):"); print("="*50)
for f in sug: print(" -", f.explanation)
