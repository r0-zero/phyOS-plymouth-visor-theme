# usage: build.py THEME OUTDIR
# Writes the theme's images, its .script and its .plymouth file into OUTDIR.
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
theme, out = sys.argv[1], sys.argv[2]
code = open(os.path.join(here, "common.py")).read() + "\n" + open(os.path.join(here, theme + ".py")).read()
ns = {"__name__": "theme"}
exec(compile(code, theme + ".py", "exec"), ns)
os.makedirs(out, exist_ok=True)
ns["make"](out, os.path.join(here, "phyos-logo.png"))
with open(os.path.join(out, theme + ".script"), "w") as f:
    script = ns["SCRIPT"].lstrip("\n")
    # the theme's opening comment first, then the shared helpers
    first, rest = script.split("\n\n", 1)
    f.write(first + "\n\n")
    f.write(open(os.path.join(here, "head.script")).read())
    f.write(rest)
    f.write(open(os.path.join(here, "prompts.script")).read())
with open(os.path.join(out, theme + ".plymouth"), "w") as f:
    f.write("[Plymouth Theme]\nName=%s\nDescription=%s\nModuleName=script\n\n[script]\n"
            "ImageDir=/usr/share/plymouth/themes/%s\nScriptFile=/usr/share/plymouth/themes/%s/%s.script\n"
            % (ns["TITLE"], ns["DESCRIPTION"], theme, theme, theme))
