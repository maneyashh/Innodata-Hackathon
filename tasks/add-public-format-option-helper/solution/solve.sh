#!/bin/bash
set -e
cd /app
cat > /tmp/solution.patch <<'PATCH_EOF'
diff --git a/src/click/formatting.py b/src/click/formatting.py
index b9f86b7..d3df665 100644
--- a/src/click/formatting.py
+++ b/src/click/formatting.py
@@ -308,6 +308,14 @@ class HelpFormatter:
         return "".join(self.buffer)
 
 
+def format_option(option: str, is_flag: bool = False) -> str:
+    """Return a formatted representation of an option.
+
+    If *is_flag* is ``True`` the string ``" (flag)"`` is appended.
+    """
+    return f"{option}{' (flag)' if is_flag else ''}"
+
+
 def join_options(options: cabc.Iterable[str]) -> tuple[str, bool]:
     """Given a list of option strings this joins them in the most appropriate
     way and returns them in the form ``(formatted_string,

PATCH_EOF
git apply /tmp/solution.patch
