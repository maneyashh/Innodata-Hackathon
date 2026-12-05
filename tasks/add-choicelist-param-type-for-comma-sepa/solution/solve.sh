#!/bin/bash
set -e
cd /app
cat > /tmp/solution.patch <<'PATCH_EOF'
diff --git a/src/click/types.py b/src/click/types.py
index 5d11e9f..7d0f999 100644
--- a/src/click/types.py
+++ b/src/click/types.py
@@ -497,6 +497,51 @@ class Choice(ParamType[_ValueT_co], t.Generic[_ValueT_co]):
         return [CompletionItem(c) for c in matched]
 
 
+class ChoiceList(ParamType[list[_ValueT_co]]):
+    """Accept a delimited string of choices and return a list of the original
+    choice values.
+
+    The delimiter defaults to a comma (`,`). Each split part is validated
+    against *choices* using the same rules as :class:`Choice`, including
+    case‑sensitivity handling.
+    """
+
+    name = "choicelist"
+
+    def __init__(
+        self,
+        choices: cabc.Iterable[_ValueT_co],
+        case_sensitive: bool = True,
+        separator: str = ",",
+    ) -> None:
+        self._choice = Choice(choices, case_sensitive=case_sensitive)
+        self.separator = separator
+
+    def convert(
+        self, value: t.Any, param: Parameter | None, ctx: Context | None
+    ) -> list[_ValueT_co]:
+        # If the value is already an iterable of items, use it directly.
+        if isinstance(value, (list, tuple)):
+            raw_items = list(value)
+        else:
+            # Split a string on the separator, strip whitespace, ignore empties.
+            if isinstance(value, str):
+                raw_items = [v.strip() for v in value.split(self.separator) if v.strip()]
+            else:
+                # Let the underlying Choice raise an appropriate error.
+                raw_items = [value]
+
+        result: list[_ValueT_co] = []
+        for item in raw_items:
+            # Re‑use the internal Choice instance for validation and conversion.
+            result.append(self._choice.convert(item, param, ctx))
+        return result
+
+    def __repr__(self) -> str:
+        return f"ChoiceList({list(self._choice.choices)})"
+
+
+
 class DateTimeInfoDict(ParamTypeInfoDict):
     formats: cabc.Sequence[str]
 

PATCH_EOF
git apply /tmp/solution.patch
