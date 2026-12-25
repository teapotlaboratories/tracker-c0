#!/usr/bin/env python3
"""Convert the HTML reports in docs/worklog/ to GitHub Markdown (stdlib only).

    python3 hardware/tools/docs/html2md.py docs/worklog/*.html

Writes <name>.md beside each <name>.html. Inline SVG diagrams, scripts and
controls have no Markdown form: they are dropped and counted in the output.
"""
import re, sys, os
from html.parser import HTMLParser

SKIP = {"style", "script", "svg", "nav", "button", "title", "select"}
VOID_SKIP = {"input", "link", "meta"}
VOID = {"img", "br", "hr", "source", "wbr", "col"}
BLOCK = {"p", "div", "section", "article", "header", "main", "figure", "figcaption", "footer", "aside", "details", "summary"}

class Conv(HTMLParser):
    def __init__(self, html_name):
        super().__init__(convert_charrefs=True)
        self.out = []; self.skip = 0; self.svg = 0; self.html_name = html_name
        self.lists = []; self.pre = 0; self.table = None; self.cell = None; self.href = []
        self.cls = []; self.shots = None; self.join = False; self.no = ""; self.cap = None; self.alink = []
    # --- text sinks
    def w(self, s):
        if self.cell is not None: self.cell.append(s)
        else: self.out.append(s)
    def nl(self, n=2):
        if self.cell is not None:
            if self.cell and not "".join(self.cell).endswith("<br>") and "".join(self.cell).strip(): self.cell.append("<br>")
            return
        self.out.append("\n" * n)
    def handle_starttag(self, t, a):
        a = dict(a)
        if t in VOID_SKIP: return
        if t in SKIP:
            if t == "svg" and not self.skip: self.svg += 1
            self.skip += 1; return
        if self.skip: return
        cl = a.get("class", "").split(); parent = self.cls[-1][1] if self.cls else []
        if t not in VOID: self.cls.append((t, cl, [0]))
        if a.get("id") and self.cell is None and t not in ("input",):
            self.nl(); self.w(f'<a id="{a["id"]}"></a>'); self.nl()
        if t == "span" and "tag" in cl: self.skip += 1; self.cls[-1] = ("#skip", cl, [0]); return
        if t == "span" and "no" in cl: self.cap = []; return
        if t == "span" and "chip" in cl and self.shots is not None: self.cap = []; return
        if t == "span" and "meta" in parent:
            self.cls[-2][2][0] += 1
            if self.cls[-2][2][0] > 1: self.w(" · ")
        if t == "span" and "pill" in cl and "ct" in parent: self.nl(); self.w("Status: ")
        if t == "div" and "shots" in cl: self.shots = []; return
        if t == "div" and "vh" in cl: self.nl(); self.w("**"); return
        if t == "div" and "v" in cl and "a" in parent: self.nl(1); self.w("- **"); return
        if t == "div" and "k" in cl and self.join: self.join = False; return
        if t in ("h1", "h2", "h3", "h4"):
            self.nl(); self.w("#" * int(t[1]) + " " + (self.no + ". " if self.no else "")); self.no = ""
        elif t in BLOCK: self.nl()
        elif t == "br": self.w("<br>" if self.cell is not None else "  \n")
        elif t in ("b", "strong"): self.w("**")
        elif t in ("i", "em"): self.w("*")
        elif t == "code" and not self.pre: self.w("`")
        elif t == "pre": self.pre += 1; self.nl(); self.w("```\n")
        elif t == "a":
            self.href.append(a.get("href", ""))
            if self.shots is None: self.alink.append(len(self.cell if self.cell is not None else self.out)); self.w("[")
            else: self.alink.append(None)
        elif t == "img":
            alt = (a.get("alt") or "").replace("\n", " ").replace("|", "/")
            if not a.get("src"): return
            if self.shots is not None: self.shots.append([a["src"], alt, ""]); return
            self.nl(); self.w(f"![{alt}]({a.get('src','')})"); self.nl()
        elif t in ("ul", "ol"): self.lists.append([t, 0]); self.nl()
        elif t == "li":
            if self.lists:
                self.lists[-1][1] += 1; k, n = self.lists[-1]
                self.nl(1); self.w("  " * (len(self.lists) - 1) + (f"{n}. " if k == "ol" else "- "))
        elif t == "table": self.nl(); self.table = []
        elif t == "tr" and self.table is not None: self.table.append([])
        elif t in ("td", "th") and self.table is not None: self.cell = []
        elif t == "hr": self.nl(); self.w("---"); self.nl()
        elif t == "sub": self.w("<sub>")
        elif t == "sup": self.w("<sup>")
    def handle_endtag(self, t):
        if t in SKIP:
            self.skip = max(0, self.skip - 1); return
        if self.skip: return
        cl = []
        if self.cls and self.cls[-1][0] == "#skip" and t == "span": self.cls.pop(); self.skip -= 1; return
        if self.cls and self.cls[-1][0] == t: cl = self.cls.pop()[1]
        if t == "span" and self.cap is not None and ("no" in cl or "chip" in cl):
            txt = "".join(self.cap).strip(); self.cap = None
            if "no" in cl: self.no = txt
            elif self.shots: self.shots[-1][2] = txt
            return
        if t == "div" and "shots" in cl and self.shots is not None:
            sh = self.shots; self.shots = None
            if sh:
                self.nl(); self.out.append("| " + " | ".join(x[2] or "&nbsp;" for x in sh) + " |\n|" + "---|" * len(sh) + "\n| " + " | ".join(f"![{x[1]}]({x[0]})" for x in sh) + " |\n"); self.nl()
            return
        if t == "div" and "vh" in cl: self.w("**"); self.nl(); return
        if t == "div" and "v" in cl and self.out and self.out[-1] != "\n\n" and "- **" in "".join(self.out[-4:]): self.w("**: "); self.join = True; return
        if t in ("h1", "h2", "h3", "h4") or t in BLOCK: self.nl()
        elif t in ("b", "strong"): self.w("**")
        elif t in ("i", "em"): self.w("*")
        elif t == "code" and not self.pre: self.w("`")
        elif t == "pre": self.pre -= 1; self.w("\n```"); self.nl()
        elif t == "a":
            h = self.href.pop() if self.href else ""; pos = self.alink.pop() if self.alink else None
            if pos is None: return
            buf = self.cell if self.cell is not None else self.out
            if "![" in "".join(buf[pos:]): del buf[pos]
            else: self.w(f"]({h})")
        elif t in ("ul", "ol"):
            if self.lists: self.lists.pop()
            self.nl()
        elif t in ("td", "th") and self.cell is not None:
            s = re.sub(r"\s+", " ", "".join(self.cell)).strip().replace("|", "\\|")
            s = re.sub(r"(<br>)+$", "", s)
            self.cell = None
            if self.table: self.table[-1].append(s)
        elif t == "table" and self.table is not None:
            rows = [r for r in self.table if r]; self.table = None
            if rows:
                n = max(len(r) for r in rows); rows = [r + [""] * (n - len(r)) for r in rows]
                self.out.append("| " + " | ".join(rows[0]) + " |\n|" + "---|" * n + "\n")
                for r in rows[1:]: self.out.append("| " + " | ".join(r) + " |\n")
            self.nl()
        elif t == "sub": self.w("</sub>")
        elif t == "sup": self.w("</sup>")
    def handle_data(self, d):
        if self.skip: return
        if self.cap is not None: self.cap.append(d); return
        if self.pre: self.w(d); return
        d = re.sub(r"\s+", " ", d)
        if self.cell is None and (not self.out or self.out[-1].endswith("\n")): d = d.lstrip()
        if d: self.w(d)

def tidy(s):
    for m in ("**", "*", "`"):
        e = re.escape(m)
        s = re.sub(rf"{e}\s+([^\n*`]*?)\s*{e}", lambda g: m + g.group(1) + m, s) if False else s
    s = re.sub(r"\*\*([ \t]*)([^*\n]+?)([ \t]*)\*\*", r"\1**\2**\3", s)
    s = re.sub(r"(?m)^(Drag the slider|Twelve KiCad raytraced views|0°$).*\n", "", s)
    s = s.replace("; click any card image to open it full size", "")
    s = re.sub(r"[ \t]+\n", lambda g: "  \n" if g.group(0).startswith("  ") and False else "\n", s)
    L = s.split("\n"); keep = []; last = ""
    for i, ln in enumerate(L):
        t = ln.strip()
        if t == "beforeafter": continue
        if t in ("before", "after"):
            nxt = next((x.strip() for x in L[i + 1:] if x.strip()), "")
            if not (last.startswith("![") or nxt.startswith("![")): continue
            ln = f"*{t}*"
        if t: last = t
        keep.append(ln)
    s = "\n".join(keep)
    s = re.sub(r"\n{3,}", "\n\n", s)
    s = re.sub(r"\*\*\*\*", "", s)
    return s.strip() + "\n"

for path in sys.argv[1:]:
    c = Conv(os.path.basename(path)); c.feed(open(path, encoding="utf-8").read())
    md = tidy("".join(c.out))
    note = f"\n---\n\nMarkdown version of [`{c.html_name}`]({c.html_name}), made with `hardware/tools/docs/html2md.py`."
    if c.svg: note += f" The HTML version has {c.svg} inline diagram{'s' if c.svg > 1 else ''} and interactive before/after views that are not shown here."
    out = path[:-5] + ".md"; open(out, "w", encoding="utf-8").write(md + note + "\n")
    print(out, len(md.splitlines()), "lines;", c.svg, "svg dropped")
