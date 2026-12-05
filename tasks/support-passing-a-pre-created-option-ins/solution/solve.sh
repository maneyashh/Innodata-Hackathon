#!/bin/bash
set -e
cd /app
cat > /tmp/solution.patch <<'PATCH_EOF'
diff --git a/src/click/decorators.py b/src/click/decorators.py
index c1f2d56..246c7cc 100644
--- a/src/click/decorators.py
+++ b/src/click/decorators.py
@@ -346,11 +346,16 @@ def argument(
 
 
 def option(
-    *param_decls: str, cls: type[Option] | None = None, **attrs: t.Any
+    *param_decls: str,
+    cls: type[Option] | None = None,
+    param: Option | None = None,
+    **attrs: t.Any,
 ) -> t.Callable[[FC], FC]:
-    """Attaches an option to the command.  All positional arguments are
+    """Attaches an option to the command. All positional arguments are
     passed as parameter declarations to :class:`Option`; all keyword
-    arguments are forwarded unchanged (except ``cls``).
+    arguments are forwarded unchanged (except ``cls`` and ``param``).
+    If ``param`` is provided, it must be an :class:`Option` instance and
+    no other positional arguments or keyword attributes may be given.
     This is equivalent to creating an :class:`Option` instance manually
     and attaching it to the :attr:`Command.params` list.
 
@@ -359,15 +364,22 @@ def option(
 
     :param cls: the option class to instantiate.  This defaults to
                 :class:`Option`.
+    :param param: an already‑created :class:`Option` instance to attach.
     :param param_decls: Passed as positional arguments to the constructor of
         ``cls``.
     :param attrs: Passed as keyword arguments to the constructor of ``cls``.
     """
-    if cls is None:
-        cls = Option
+    if param is not None:
+        if param_decls or attrs:
+            raise TypeError("When 'param' is provided, no other arguments may be given")
+        opt = param
+    else:
+        if cls is None:
+            cls = Option
+        opt = cls(param_decls, **attrs)
 
     def decorator(f: FC) -> FC:
-        _param_memo(f, cls(param_decls, **attrs))
+        _param_memo(f, opt)
         return f
 
     return decorator

PATCH_EOF
git apply /tmp/solution.patch
