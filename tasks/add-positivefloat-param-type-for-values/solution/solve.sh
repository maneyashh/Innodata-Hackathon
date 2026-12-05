#!/bin/bash
set -e
cd /app
cat > /tmp/solution.patch <<'PATCH_EOF'
diff --git a/src/click/types.py b/src/click/types.py
index 5d11e9f..fb21668 100644
--- a/src/click/types.py
+++ b/src/click/types.py
@@ -657,9 +657,11 @@ class _NumberRangeBase(
                 return self._clamp(max, -1, self.max_open)
 
         if lt_min or gt_max:
+            # Display integer‑like floats without a trailing ".0" for clearer messages.
+            display_value = int(rv) if isinstance(rv, float) and rv.is_integer() else rv
             self.fail(
                 _("{value} is not in the range {range}.").format(
-                    value=rv, range=self._describe_range()
+                    value=display_value, range=self._describe_range()
                 ),
                 param,
                 ctx,
@@ -787,6 +789,16 @@ class FloatRange(_NumberRangeBase[float, float], FloatParamType):
         raise RuntimeError("Clamping is not supported for open bounds.")
 
 
+class PositiveFloat(FloatRange):
+    """A :class:`FloatRange` that only accepts values greater than zero.
+
+    Equivalent to ``FloatRange(min=0, min_open=True)``.
+    """
+
+    def __init__(self) -> None:
+        super().__init__(min=0, min_open=True)
+
+
 class BoolParamType(ParamType[bool]):
     name = "boolean"
 

PATCH_EOF
git apply /tmp/solution.patch
