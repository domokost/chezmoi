#!/usr/bin/env python3
"""Build the Tar Plymouth themes from the dotted logo files in tar-brandkit.

Usage: build.py [path/to/tar-brandkit]

  tar-dots        the mark with vermilion partners, field and bar under it
  tar-dots-paper  the same, all in paper: the quiet one
  tar-dots-fill   the mark is the progress bar: it lights from the top down

The script part is Omarchy's own omarchy.script with the logo, colours and
progress swapped, so unlocking works exactly as it does there.
"""
import pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
KIT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "~/Work/tar-brandkit").expanduser()
LOGOS = KIT / "iteration-10/logos/dots"
SOURCE = pathlib.Path("/usr/share/plymouth/themes/omarchy/omarchy.script")
GROUND, INK, TEXT, RULE, DIM = "#070809", "#f3f0e8", "#d8d0bf", "#26272a", "#33353a"
# 12/13 of the logo's units puts its dots, 6.5 units apart, on every sixth pixel
SCALE = 12 / 13


def png(svg, out, scale=1.0):
    subprocess.run(["rsvg-convert", "-z", str(scale), "-o", str(out)], input=svg.encode(), check=True)


def box(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'


def swap(text, old, new, count=1):
    if text.count(old) != count:
        sys.exit(f"omarchy.script has changed: expected {count} of {old!r}, found {text.count(old)}")
    return text.replace(old, new)


def logo(name):
    s = (LOGOS / f"tar-mark-dots-{name}.svg").read_text()
    if 'width="' not in s.split(">", 1)[0]:
        w, h = re.search(r'viewBox="\S+ \S+ (\S+) (\S+)"', s).groups()
        s = s.replace("<svg ", f'<svg width="{w}" height="{h}" ', 1)
    return s


def build(name, title, mark, fill=False):
    out = HERE / name
    out.mkdir(exist_ok=True)
    png(logo(mark), out / "logo.png", SCALE)
    png(logo(mark), out / "shutdown.png", SCALE)
    png(box(286, 48, f'<rect x="1" y="1" width="284" height="46" fill="#121315" stroke="{TEXT}" stroke-width="2"/>'), out / "entry.png")
    png(box(14, 14, f'<circle cx="7" cy="7" r="7" fill="{INK}"/>'), out / "bullet.png")
    png(box(84, 96, f'<path d="M20 44V30a22 22 0 0 1 44 0v14" fill="none" stroke="{TEXT}" stroke-width="10"/>'
                    f'<path fill-rule="evenodd" fill="{TEXT}" d="M0 40h84v56H0zM37 58v20h10V58z"/>'), out / "lock.png")
    png(box(300, 4, f'<rect width="300" height="4" fill="{RULE}"/>'), out / "progress_box.png")
    png(box(300, 4, f'<rect width="300" height="4" fill="{INK}"/>'), out / "progress_bar.png")

    s = SOURCE.read_text()
    s = swap(s, "# Omarchy Plymouth Theme Script", f"# {title}. Made by build.py from Omarchy's omarchy.script; change that, not this.")
    ground = ", ".join(f"{int(GROUND[i:i + 2], 16) / 255:.4f}" for i in (1, 3, 5))
    s = swap(s, "0.101, 0.105, 0.149", ground, 2)
    s = swap(s, "# ImageDir is /usr/share/plymouth/themes/omarchy (five", f"# ImageDir is /usr/share/plymouth/themes/{name} (five")
    # The logo file carries its own clear space, so the field needs little more
    s = swap(s, "logo.image.GetHeight() + 40;", "logo.image.GetHeight() + 8;")
    s = swap(s, "Image.Text(text, 1, 1, 1)", "Image.Text(text, 0.847, 0.816, 0.749)")
    if fill:
        dim = re.sub(r"#(F3F0E8|F06A44)", DIM, logo(mark), flags=re.I)
        png(dim, out / "unlit.png", SCALE)
        s = swap(s, "logo.sprite.SetOpacity(1);\n", """logo.sprite.SetOpacity(1);

# The unlit mark lies under the lit one, which is cropped to the progress. Other
# modes than boot and resume have no progress, and show it lit.
global.fills = (Plymouth.GetMode() == "boot" || Plymouth.GetMode() == "resume");
unlit.sprite = Sprite(Image("unlit.png"));
unlit.sprite.SetZ(-5);
unlit.sprite.SetOpacity(0);
if (global.fills) {
  unlit.sprite.SetOpacity(1);
  logo.sprite.SetOpacity(0);
}
""")
        top, tall = 44.34 * SCALE, 443.4 * SCALE
        a = s.index("    width = Math.Int(progress_bar.original_image")
        b = s.index("    progress_bar.sprite.SetImage(progress_bar.image);\n") + len("    progress_bar.sprite.SetImage(progress_bar.image);\n")
        s = s[:a] + f"""    if (global.fills) {{
      logo.lit = logo.image.Crop(0, 0, logo.image.GetWidth(), Math.Int({top:.1f} + {tall:.1f} * progress));
      logo.sprite.SetImage(logo.lit);
      logo.sprite.SetOpacity(1);
    }}
""" + s[b:]
        s = swap(s, "  progress_box.sprite.SetOpacity(1);\n  progress_bar.sprite.SetOpacity(1);\n", "")
        s = swap(s, "  logo.sprite.SetY(global.layout_height / 2 - logo.image.GetHeight() / 2);\n",
                 "  logo.sprite.SetY(global.layout_height / 2 - logo.image.GetHeight() / 2);\n"
                 "  unlit.sprite.SetX(logo.sprite.GetX());\n  unlit.sprite.SetY(logo.sprite.GetY());\n")
    (out / f"{name}.script").write_text(s)
    where = f"/usr/share/plymouth/themes/{name}"
    (out / f"{name}.plymouth").write_text(f"""[Plymouth Theme]
Name={title}
Description=The dotted Tar mark on Tar Dark.
ModuleName=script

[script]
ImageDir={where}
ScriptFile={where}/{name}.script
ConsoleLogBackgroundColor=0x{GROUND[1:]}
MonospaceFont=Cantarell 11
Font=Cantarell 11
""")


build("tar-dots", "Tar Dots", "accent-dark")
build("tar-dots-paper", "Tar Dots Paper", "dark")
build("tar-dots-fill", "Tar Dots Fill", "accent-dark", fill=True)
