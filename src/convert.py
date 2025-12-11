import json
import re
from pathlib import Path

from .utils import copy_image, ensure_dir, load_config, save_json

CONFIG_PATH = Path(__file__).parent / "config.yaml"

# REGEX PATTERNS
SECTION = re.compile(r'\\section\{([^}]*)\}')
SUBSECTION = re.compile(r'\\subsection\{([^}]*)\}')
BOLD = re.compile(r'\\textbf\{([^}]*)\}')
INLINE_MATH = re.compile(r'\$(.*?)\$')
DISPLAY_MATH = re.compile(r'\\\[(.*?)\\\]', re.DOTALL)
INCLUDE_GRAPHICS = re.compile(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}')

def read_tex(path):
    return Path(path).read_text(encoding='utf-8')


# -------------------------
# FIX: Handle \input{} files
# -------------------------
def read_tex_recursive(path, base_dir):
    text = Path(path).read_text(encoding='utf-8')

    includes = re.findall(r'\\input\{([^}]+)\}', text)
    for inc in includes:
        inc_path = Path(base_dir) / inc
        if inc_path.exists():
            included_text = read_tex_recursive(inc_path, base_dir)
            text = text.replace(f"\\input{{{inc}}}", included_text)
        else:
            print(f"[WARN] Included file not found: {inc_path}")

    return text


# -------------------------
# Extract LaTeX structure
# -------------------------
def extract_structures(text):
    pieces = []
    lines = text.splitlines()
    buffer = []

    for line in lines:
        s = SECTION.search(line)
        ss = SUBSECTION.search(line)
        ig = INCLUDE_GRAPHICS.search(line)
        dm = DISPLAY_MATH.search(line)

        if s:
            if buffer:
                pieces.append({'type': 'paragraph', 'content': '\n'.join(buffer)})
                buffer = []
            pieces.append({'type': 'section', 'title': s.group(1)})

        elif ss:
            if buffer:
                pieces.append({'type': 'paragraph', 'content': '\n'.join(buffer)})
                buffer = []
            pieces.append({'type': 'subsection', 'title': ss.group(1)})

        elif ig:
            if buffer:
                pieces.append({'type': 'paragraph', 'content': '\n'.join(buffer)})
                buffer = []
            pieces.append({'type': 'image', 'path': ig.group(1)})

        elif dm:
            if buffer:
                pieces.append({'type': 'paragraph', 'content': '\n'.join(buffer)})
                buffer = []
            pieces.append({'type': 'display_math', 'content': dm.group(1).strip()})

        else:
            buffer.append(line)

    if buffer:
        pieces.append({'type': 'paragraph', 'content': '\n'.join(buffer)})

    return pieces


# -------------------------
# Build HTML from pieces
# -------------------------
def build_html(page_title, pieces, config, tex_base, output_site_dir):
    template = Path(__file__).parent / "templates" / "page.html"
    css = Path(__file__).parent / "templates" / "css.css"

    html = template.read_text()

    # Sidebar
    sidebar_html = "<ul>"
    for i, p in enumerate(pieces):
        if p['type'] == 'section':
            sidebar_html += f'<li><a href="#sec-{i}">{p["title"]}</a></li>'
    sidebar_html += "</ul>"

    body_html = ""

    # Render each piece
    for i, p in enumerate(pieces):
        if p['type'] == 'section':
            body_html += f'<h2 id="sec-{i}">{p["title"]}</h2>\n'

        elif p['type'] == 'subsection':
            body_html += f'<h3>{p["title"]}</h3>\n'

        elif p['type'] == 'paragraph':
            content = p['content']

            # Bold
            content = re.sub(r'\\textbf\{([^}]*)\}', r'<b>\1</b>', content)

            # Inline math
            content = re.sub(r'\$(.*?)\$', r'\\(\1\\)', content)

            # Paragraphs
            paras = [para.strip() for para in content.split('\n\n') if para.strip()]
            for para in paras:
                body_html += f"<p>{para}</p>\n"

        # -------------------------
        # ⭐ FIXED: Display math uses numbered-equation class
        # -------------------------
        elif p['type'] == 'display_math':
            body_html += f'<div class="numbered-equation">\\[{p["content"]}\\]</div>\n'

        elif p['type'] == 'image':
            if config['options']['copy_images']:
                copied = copy_image(p['path'], Path(output_site_dir)/'images', tex_base)
                if copied:
                    body_html += (
                        f'<figure>'
                        f'<img src="images/{copied}" alt="{copied}">'
                        f'<figcaption>{copied}</figcaption>'
                        f'</figure>\n'
                    )
                else:
                    body_html += f'<p>[Image not found: {p["path"]}]</p>\n'
            else:
                body_html += f'<p>[Image: {p["path"]}]</p>\n'

    html = html.replace('{{PAGE_TITLE}}', page_title)
    html = html.replace('{{SIDEBAR}}', sidebar_html)
    html = html.replace('{{CONTENT}}', body_html)
    html = html.replace('{{CSS_PATH}}', 'css.css')

    # Write output
    Path(output_site_dir).mkdir(parents=True, exist_ok=True)
    out_file = Path(output_site_dir) / "index.html"
    out_file.write_text(html, encoding='utf-8')

    # Copy CSS
    css_dest = Path(output_site_dir) / "css.css"
    css_dest.write_text(css.read_text())

    return str(out_file)


# -------------------------
# MAIN ENTRYPOINT
# -------------------------
def convert_all():
    config = load_config(CONFIG_PATH)

    tex_root = Path(__file__).parent.joinpath(config['input']['tex_root']).resolve()
    tex_base = Path(__file__).parent.joinpath(config['input']['base_dir']).resolve()
    output_site = Path(__file__).parent.joinpath(config['output']['site_dir']).resolve()

    ensure_dir(output_site)

    # Read LaTeX with \input support
    text = read_tex_recursive(tex_root, tex_base)

    pieces = extract_structures(text)

    # Save intermediate JSON
    intermediate = {"source": str(tex_root), "pieces": pieces}
    save_json(
        str(Path(__file__).parent.joinpath(config['output']['build_dir']).resolve()) + "/intermediate.json",
        intermediate
    )

    # Build HTML output
    html_path = build_html(
        config['options']['html_title'],
        pieces,
        config,
        tex_base,
        output_site
    )

    print("HTML generated at:", html_path)
    return intermediate


if __name__ == "__main__":
    convert_all()
