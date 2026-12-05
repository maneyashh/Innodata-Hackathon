#!/bin/bash
set -e
cd /app
cat > /tmp/solution.patch <<'PATCH_EOF'
diff --git a/src/click/types.py b/src/click/types.py
index 5d11e9f..c30b91e 100644
--- a/src/click/types.py
+++ b/src/click/types.py
@@ -572,6 +572,17 @@ class DateTime(ParamType[datetime]):
         return "DateTime"
 
 
+class CaseInsensitiveChoice(Choice[_ValueT_co]):
+    """A Choice type that defaults to case‑insensitive matching.
+
+    It behaves like :class:`click.types.Choice` but sets ``case_sensitive``
+    to ``False`` unless explicitly overridden.
+    """
+
+    def __init__(self, choices: cabc.Iterable[_ValueT_co], case_sensitive: bool = False):
+        super().__init__(choices, case_sensitive=case_sensitive)
+
+
 class _NumberParamTypeBase(
     ParamType[_ValueT_co], t.Generic[_ValueT_contra, _ValueT_co]
 ):

PATCH_EOF
git apply /tmp/solution.patch
