#!/usr/bin/env python3
"""Fix assets paths in HTML files to use /static/manual/assets/"""

from pathlib import Path
import re
import json

MANUAL_DIR = Path(__file__).parent / "manual"

def fix_assets_paths():
    """Replace relative assets paths with /static/manual/assets/ paths."""
    
    if not MANUAL_DIR.exists():
        print(f"Error: {MANUAL_DIR} does not exist")
        return 1
    
    # Find all HTML files
    html_files = list(MANUAL_DIR.glob("**/*.html"))
    print(f"Found {len(html_files)} HTML files")
    
    replaced_count = 0
    total_replacements = 0
    
    for html_file in html_files:
        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Pattern 1: ./assets/ -> /static/manual/assets/
        # Match: href="./assets/ or src="./assets/
        pattern1 = re.compile(r'(href|src)=["\']\.+/assets/')
        replacements1 = pattern1.findall(content)
        content = pattern1.sub(r'\1="/static/manual/assets/', content)
        
        # Pattern 2: Handle any ../assets/ patterns
        pattern2 = re.compile(r'(href|src)=["\']\.\.+/assets/')
        replacements2 = pattern2.findall(content)
        content = pattern2.sub(r'\1="/static/manual/assets/', content)
        
        # Pattern 3: Fix config JSON with search path and base path
        # Find __config script and fix paths within it
        def fix_config_json(match):
            config_str = match.group(1)
            try:
                config = json.loads(config_str)
                
                # Fix search worker path
                if 'search' in config and config['search']:
                    config['search'] = config['search'].replace('./assets/', '/static/manual/assets/')
                
                # Fix base path for proper routing
                # If base is ".", change it to relative path that works with /static/manual/
                if 'base' in config and config['base'] == '.':
                    # Keep as is for now, the routing will handle it
                    pass
                
                return '{"annotate":' + json.dumps(config)[1:]  # Reconstruct with proper formatting
            except json.JSONDecodeError:
                return match.group(0)
        
        config_pattern = re.compile(r'<script id="__config" type="application/json">(.*?)</script>')
        config_matches = config_pattern.findall(content)
        
        if config_matches:
            for config_str in config_matches:
                try:
                    config = json.loads(config_str)
                    old_config = json.dumps(config)
                    
                    # Fix search worker path
                    if 'search' in config and config['search']:
                        config['search'] = config['search'].replace('./assets/', '/static/manual/assets/')
                    
                    new_config = json.dumps(config, ensure_ascii=False, separators=(',', ':'))
                    content = content.replace(
                        f'<script id="__config" type="application/json">{old_config}</script>',
                        f'<script id="__config" type="application/json">{new_config}</script>'
                    )
                    replacements1.append('config')  # Count as replacement
                except json.JSONDecodeError:
                    pass
        
        num_replacements = len(replacements1) + len(replacements2)
        total_replacements += num_replacements
        
        if content != original_content:
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(content)
            replaced_count += 1
            if num_replacements > 0:
                print(f"✓ Updated: {html_file.relative_to(MANUAL_DIR)} ({num_replacements} paths)")
    
    print(f"\n✅ Fixed {replaced_count} files with {total_replacements} total path replacements")
    return 0


if __name__ == '__main__':
    exit(fix_assets_paths())


