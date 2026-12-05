#!/bin/bash
set -e
cd /app
cat > /tmp/solution.patch <<'PATCH_EOF'
diff --git a/src/click/testing.py b/src/click/testing.py
index ac9a93d..2abc820 100644
--- a/src/click/testing.py
+++ b/src/click/testing.py
@@ -253,6 +253,18 @@ def make_input_stream(
 
 
 class Result:
+    @property
+    def combined_output(self) -> str:
+        """Return the concatenated stdout and stderr as a single string.
+
+        The captured ``stdout_bytes`` and ``stderr_bytes`` are decoded using
+        UTF‑8 with ``replace`` error handling and then joined (stdout first,
+        followed by stderr). This is useful for tests that need to assert on the
+        total output irrespective of the stream.
+        """
+        stdout = getattr(self, "stdout_bytes", b"")
+        stderr = getattr(self, "stderr_bytes", b"")
+        return (stdout + stderr).decode("utf-8", "replace")
     """Holds the captured result of an invoked CLI script.
 
     :param runner: The runner that created the result

PATCH_EOF
git apply /tmp/solution.patch
