#!/usr/bin/env python3
"""Convert TOC.md to zensical build compatible nav format."""

import re
from pathlib import Path
from typing import Any


def parse_toc(toc_path: str) -> list[dict[str, Any]]:
    """Parse TOC.md and convert to zensical nav format.
    
    Args:
        toc_path: Path to TOC.md file
        
    Returns:
        List of navigation items compatible with zensical build
    """
    with open(toc_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    nav = []
    current_parent = None
    
    for line in lines:
        # Skip empty lines and headers
        if not line.strip() or line.startswith('#'):
            continue
        
        # Match markdown list items: - [title](path)
        match = re.match(r'^(\s*)-\s+\[(.+?)\]\((.+?)\)$', line.rstrip())
        if not match:
            continue
        
        indent = len(match.group(1))
        title = match.group(2)
        path = match.group(3)
        
        # Top-level item (no indent)
        if indent == 0:
            nav_item = {title: path}
            nav.append(nav_item)
            current_parent = nav_item
        # Sub-level item (has indent)
        else:
            if current_parent is None:
                continue
            
            # Get the parent key (usually the first key in the dict)
            parent_key = list(current_parent.keys())[0]
            
            # Initialize nested list if it doesn't exist
            if not isinstance(current_parent[parent_key], list):
                parent_value = current_parent[parent_key]
                current_parent[parent_key] = [
                    {parent_key: parent_value}
                ]
            
            # Add sub-item
            current_parent[parent_key].append({title: path})
    
    return nav


def format_nav_toml(nav: list[dict[str, Any]]) -> str:
    """Format navigation list as TOML array.
    
    Args:
        nav: List of navigation items
        
    Returns:
        TOML formatted nav array
    """
    lines = ['nav = [']
    
    for item in nav:
        for key, value in item.items():
            if isinstance(value, str):
                # Remove 'pages/' prefix from path
                path = value.replace('pages/', '')
                # Simple item
                lines.append(f'  {{ "{key}" = "{path}" }},')
            elif isinstance(value, list):
                # Parent with children
                lines.append(f'  {{ "{key}" = [')
                for sub_item in value:
                    for sub_key, sub_value in sub_item.items():
                        # Remove 'pages/' prefix from path
                        path = sub_value.replace('pages/', '')
                        lines.append(f'    {{ "{sub_key}" = "{path}" }},')
                lines.append('  ] },')
    
    lines.append(']')
    return '\n'.join(lines)


def main():
    """Main entry point."""
    toc_path = Path(__file__).parent / 'TOC.md'
    output_path = Path(__file__).parent / 'zensical.toml'
    
    if not toc_path.exists():
        print(f"Error: {toc_path} not found")
        return 1
    
    print(f"Parsing {toc_path}...")
    nav = parse_toc(str(toc_path))
    
    # Generate the full zensical.toml content
    toml_content = f"""[project]
site_url = "https://geocoder-book.example.com/"
site_name = "지오코더 설명서"
site_description = "지오코더 웹 서비스 및 API 완벽 사용 설명서"
site_author = "지오코더팀"
docs_dir = "pages"

copyright = "Copyright &copy; 2026 지오코더"

# repo_url = "https://github.com/user/repo"
# repo_name = "user/repo"
# edit_uri = "edit/main/pages/"

{format_nav_toml(nav)}

[project.theme]
language = "ko"
features = [
  "announce.dismiss",
  "content.code.annotate",
  "content.code.copy",
  "content.code.select",
  "content.footnote.tooltips",
  "content.tabs.link",
  "content.tooltips",
  "navigation.footer",
  "navigation.indexes",
  "navigation.instant",
  "navigation.instant.prefetch",
  "navigation.path",
  "navigation.sections",
  "navigation.top",
  "navigation.tracking",
  "search.highlight",
]

[[project.theme.palette]]
media = "(prefers-color-scheme)"
toggle.icon = "lucide/sun-moon"
toggle.name = "라이트 모드로 전환"

[[project.theme.palette]]
media = "(prefers-color-scheme: light)"
scheme = "default"
toggle.icon = "lucide/sun"
toggle.name = "다크 모드로 전환"

[[project.theme.palette]]
media = "(prefers-color-scheme: dark)"
scheme = "slate"
toggle.icon = "lucide/moon"
toggle.name = "시스템 설정으로 전환"

[project.markdown_extensions]
abbr = {{}}
admonition = {{}}
attr_list = {{}}
def_list = {{}}
footnotes = {{}}
md_in_html = {{}}
toc.permalink = true
pymdownx.arithmatex.generic = true
pymdownx.betterem = {{}}
pymdownx.caret = {{}}
pymdownx.details = {{}}
pymdownx.emoji.emoji_generator = "zensical.extensions.emoji.to_svg"
pymdownx.emoji.emoji_index = "zensical.extensions.emoji.twemoji"
pymdownx.highlight.anchor_linenums = true
pymdownx.highlight.line_spans = "__span"
pymdownx.highlight.pygments_lang_class = true
pymdownx.inlinehilite = {{}}
pymdownx.keys = {{}}
pymdownx.magiclink = {{}}
pymdownx.mark = {{}}
pymdownx.smartsymbols = {{}}
pymdownx.superfences.custom_fences = [
  {{ name = "mermaid", class = "mermaid", format = "pymdownx.superfences.fence_code_format" }},
]
pymdownx.tabbed.alternate_style = true
pymdownx.tabbed.combine_header_slug = true
pymdownx.tasklist.custom_checkbox = true
pymdownx.tilde = {{}}
"""
    
    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(toml_content)
    
    print(f"✓ Successfully created {output_path}")
    print(f"\nGenerated nav structure:")
    for item in nav:
        for key, value in item.items():
            if isinstance(value, str):
                print(f"  - {key} -> {value}")
            elif isinstance(value, list):
                print(f"  - {key}")
                for sub_item in value:
                    for sub_key, sub_value in sub_item.items():
                        print(f"      - {sub_key} -> {sub_value}")
    
    return 0


if __name__ == '__main__':
    exit(main())
