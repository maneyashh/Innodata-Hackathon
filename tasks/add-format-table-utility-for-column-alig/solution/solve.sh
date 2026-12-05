#!/bin/bash
set -e
cd /app
cat > /tmp/solution.patch <<'PATCH_EOF'
diff --git a/src/click/formatting.py b/src/click/formatting.py
index b9f86b7..15a0cf8 100644
--- a/src/click/formatting.py
+++ b/src/click/formatting.py
@@ -327,3 +327,31 @@ def join_options(options: cabc.Iterable[str]) -> tuple[str, bool]:
 
     rv.sort(key=lambda x: x[0])
     return ", ".join(x[1] for x in rv), any_prefix_is_slash
+
+def format_table(rows: cabc.Iterable[cabc.Iterable[str]], col_spacing: int = 2) -> str:
+    """Return a simple column‑aligned table string for help output.
+
+    Rows should be an iterable of iterables containing the column text.
+    Columns are padded to the width of the widest cell in each column.
+    ``col_spacing`` controls the number of spaces between columns.
+    """
+    rows = [list(r) for r in rows]
+    if not rows:
+        return ""
+    num_cols = max(len(r) for r in rows)
+    # Ensure each row has the same number of columns.
+    for r in rows:
+        while len(r) < num_cols:
+            r.append("")
+    col_widths = [0] * num_cols
+    for col in range(num_cols):
+        col_widths[col] = max(term_len(r[col]) for r in rows)
+    lines = []
+    for r in rows:
+        parts = []
+        for i, cell in enumerate(r):
+            padded = cell + " " * (col_widths[i] - term_len(cell))
+            parts.append(padded)
+        lines.append((" " * col_spacing).join(parts).rstrip())
+    return "\n".join(lines) + "\n"
+

PATCH_EOF
git apply /tmp/solution.patch
