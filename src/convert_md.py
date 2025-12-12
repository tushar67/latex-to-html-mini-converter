import re
from pathlib import Path

from .utils import ensure_dir, load_config

# -----------------------------
# Regex patterns
# -----------------------------
SECTION = re.compile(r'\\section\{([^}]*)\}')
SUBSECTION = re.compile(r'\\subsection\{([^}]*)\}')
INLINE_MATH = re.compile(r'\$(.*?)\$')
DISPLAY_MATH = re.compile(r'\\\[(.*?)\\\]', re.DOTALL)

# Extract full figure environment including image + caption
FIGURE_ENV = re.compile(
    r"\\begin\{figure\}[\s\S]*?\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}[\s\S]*?\\caption\{([^}]*)\}[\s\S]*?\\end\{figure\}",
    re.MULTILINE
)


# -----------------------------
# Helpers
# -----------------------------
def strip_preamble(text):
    """Remove everything before the first \\section{."""
    idx = text.find("\\section{")
    return text[idx:] if idx != -1 else text


def read_tex(path):
    return Path(path).read_text(encoding='utf-8')


# -----------------------------
# Main extraction logic
# -----------------------------
def extract_sections(text):
    text = strip_preamble(text)

    # Extract figure blocks first
    figure_matches = FIGURE_ENV.findall(text)

    # Remove figure environments from text
    text = FIGURE_ENV.sub("", text)

    # Convert display math to $$ ... $$
    text = DISPLAY_MATH.sub(lambda m: f"$$\n{m.group(1).strip()}\n$$", text)

    # Convert inline math $...$
    text = INLINE_MATH.sub(lambda m: f"${m.group(1)}$", text)

    # Convert \textbf
    text = re.sub(r'\\textbf\{([^}]*)\}', r'**\1**', text)

    # Split into lines
    lines = text.splitlines()

    pages = []
    current_page = None

    for line in lines:
        sec_match = SECTION.search(line)
        sub_match = SUBSECTION.search(line)

        if sec_match:
            # Start new Markdown page
            title = sec_match.group(1).strip()

            if current_page:
                pages.append(current_page)

            current_page = {
                "title": title,
                "content": []
            }

        elif sub_match:
            subtitle = sub_match.group(1).strip()
            current_page["content"].append(f"### {subtitle}\n")

        else:
            if current_page:
                if line.strip():
                    current_page["content"].append(line + "\n")

    # Append last page
    if current_page:
        pages.append(current_page)

    # Add figures to the last page (or the first if none present)
    if pages:
        for img, cap in figure_matches:
            md = f"![{cap.strip()}]({img.strip()})\n\n"
            pages[-1]["content"].append(md)

    return pages


# -----------------------------
# Build Markdown files
# -----------------------------
def build_markdown(pages, docs_dir):
    ensure_dir(docs_dir)

    generated_files = []

    for p in pages:
        filename = p["title"].lower().replace(" ", "_") + ".md"
        out_path = Path(docs_dir) / filename

        md = f"# {p['title']}\n\n"
        md += "".join(p["content"])

        out_path.write_text(md, encoding="utf-8")
        generated_files.append((p["title"], filename))

    return generated_files


# -----------------------------
# Main function
# -----------------------------
def convert_all():
    CONFIG_PATH = Path(__file__).parent / "config.yaml"
    config = load_config(CONFIG_PATH)

    tex_root = Path(__file__).parent / config["input"]["tex_root"]
    docs_dir = Path(__file__).parent.parent / "docs"

    print("Reading:", tex_root)
    text = read_tex(tex_root)

    pages = extract_sections(text)

    generated = build_markdown(pages, docs_dir)

    print("\nGenerated Markdown pages:")
    for title, fname in generated:
        print(f"  - {title}: {fname}")

    print("\nAdd these to the 'nav:' section of mkdocs.yml.\n")


if __name__ == "__main__":
    convert_all()
