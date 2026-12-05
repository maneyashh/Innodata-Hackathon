#!/bin/bash
set -e
cd /app
cat > /tmp/solution.patch <<'PATCH_EOF'
diff --git a/src/click/exceptions.py b/src/click/exceptions.py
index 6272c38..e7f71c6 100644
--- a/src/click/exceptions.py
+++ b/src/click/exceptions.py
@@ -79,28 +79,32 @@ class UsageError(ClickException):
     ctx: Context | None
     cmd: t.Final[Command | None]
 
-    def __init__(self, message: str, ctx: Context | None = None) -> None:
+    def __init__(self, message: str, ctx: Context | None = None, hint: str | None = None) -> None:
         super().__init__(message)
         self.ctx = ctx
         self.cmd = self.ctx.command if self.ctx else None
+        self.hint = hint
 
     def show(self, file: t.IO[t.Any] | None = None) -> None:
         if file is None:
             file = get_text_stderr()
         color = None
-        hint = ""
-        if (
-            self.ctx is not None
-            and self.ctx.command.get_help_option(self.ctx) is not None
-        ):
-            help_names = self.ctx.command.get_help_option_names(self.ctx)
-            # Pick the longest name (like ``--help`` over ``-h``) for
-            # readability in error messages.
-            hint = _("Try '{command} {option}' for help.").format(
-                command=self.ctx.command_path,
-                option=max(help_names, key=len),
-            )
-            hint = f"{hint}\n"
+        if self.hint is not None:
+            hint = f"{self.hint}\n"
+        else:
+            hint = ""
+            if (
+                self.ctx is not None
+                and self.ctx.command.get_help_option(self.ctx) is not None
+            ):
+                help_names = self.ctx.command.get_help_option_names(self.ctx)
+                # Pick the longest name (like ``--help`` over ``-h``) for
+                # readability in error messages.
+                hint = _("Try '{command} {option}' for help.").format(
+                    command=self.ctx.command_path,
+                    option=max(help_names, key=len),
+                )
+                hint = f"{hint}\n"
         if self.ctx is not None:
             color = self.ctx.color
             echo(f"{self.ctx.get_usage()}\n{hint}", file=file, color=color)

PATCH_EOF
git apply /tmp/solution.patch
