#!/bin/bash
set -e
cd /app
cat > /tmp/solution.patch <<'PATCH_EOF'
diff --git a/src/click/testing.py b/src/click/testing.py
index ac9a93d..9a2de92 100644
--- a/src/click/testing.py
+++ b/src/click/testing.py
@@ -458,6 +458,10 @@ class CliRunner:
         .. versionchanged:: 4.0
             Added the ``color`` parameter.
         """
+                # Accept a sequence of strings as input for convenience.
+        if isinstance(input, (list, tuple)):
+            # Convert the sequence to a single newline‑separated string.
+            input = "\n".join(map(str, input))
         bytes_input = make_input_stream(input, self.charset)
         echo_input = None
 

PATCH_EOF
git apply /tmp/solution.patch
