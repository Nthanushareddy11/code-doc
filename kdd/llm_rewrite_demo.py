"""Shows the LLM fix rewriter turning a worded suggestion into a concrete edit."""
import sys; sys.path.insert(0, '.')
from tests.test_remediation import _result
from kdd.integrations.llm_rewrite import enrich
from kdd.models import FixKind

r = _result()
suggestions = [f for f in r.fixes if f.kind is FixKind.SUGGESTION]

print("="*60)
print("BEFORE  (worded suggestion, human must decide):")
print("="*60)
for f in suggestions:
    print(" •", f.explanation)

class StubRewriter:            # stands in for the real LLM (no API key needed)
    def rewrite(self, fix, context):
        return "Use `authenticate()` instead of `login()`."

n = enrich(r.fixes, StubRewriter())

print("\n" + "="*60)
print(f"AFTER   (LLM rewriter turned {n} suggestion(s) into concrete edits):")
print("="*60)
for f in suggestions:
    print(" •", f.explanation)