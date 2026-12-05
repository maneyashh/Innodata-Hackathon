#!/bin/bash
set -e
cd /app
cat > /tmp/solution.patch <<'PATCH_EOF'
diff --git a/src/click/core.py b/src/click/core.py
index c3efc74..46f07ed 100644
--- a/src/click/core.py
+++ b/src/click/core.py
@@ -3216,6 +3216,15 @@ class Option(Parameter):
         """
         return self.is_flag and isinstance(self.type, types.BoolParamType)
 
+    @property
+    def is_count_flag(self) -> bool:
+        """``True`` when this option was created with ``count=True``.
+
+        Mirrors the ``count`` attribute set during construction. This provides a
+        clear, public way to query whether an option acts as a counter.
+        """
+        return bool(self.count)
+
     @property
     def flag_activation_value(self) -> t.Any:
         """Value the function receives when this flag is activated on the command line.

PATCH_EOF
git apply /tmp/solution.patch
