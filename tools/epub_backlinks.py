"""Quarto post-render: add ↩ back links to EPUB footnotes. No-op unless an .epub was rendered."""
import os, re, zipfile

def fix(html):
    def add(m):
        n = m.group(1)
        body = m.group(0)
        i = body.rfind("</p>")
        if i < 0 or f'href="#fnref{n}"' in body:
            return body
        return body[:i] + f' <a href="#fnref{n}" class="footnote-back" role="doc-backlink">↩︎</a>' + body[i:]
    return re.sub(r'<aside[^>]*\bid="fn(\d+)"[^>]*>.*?</aside>', add, html, flags=re.S)

for f in os.environ.get("QUARTO_PROJECT_OUTPUT_FILES", "").split("\n"):
    if not f.endswith(".epub") or not os.path.exists(f):
        continue
    tmp = f + ".tmp"
    with zipfile.ZipFile(f) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():  # keeps order, so mimetype stays first
            data = zi.read(it.filename)
            if it.filename.endswith(".xhtml"):
                data = fix(data.decode("utf-8")).encode("utf-8")
            zo.writestr(it, data, compress_type=it.compress_type)
    os.replace(tmp, f)
