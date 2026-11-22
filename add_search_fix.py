#!/usr/bin/env python3
"""Add search.json path fix to all HTML files."""

from pathlib import Path

MANUAL_DIR = Path(__file__).parent / "manual"

def add_search_fix():
    """Add search.json path handling to HTML files."""
    
    if not MANUAL_DIR.exists():
        print(f"Error: {MANUAL_DIR} does not exist")
        return 1
    
    html_files = list(MANUAL_DIR.glob("**/*.html"))
    print(f"Found {len(html_files)} HTML files")
    
    # This script intercepts fetch calls for search.json and redirects to /static/manual/search.json
    search_fix_script = '''<script>
// Fix search.json path for /static/manual/ serving
(function() {
  const originalFetch = window.fetch;
  window.fetch = function(resource, config) {
    let url = resource;
    if (typeof resource === 'string') {
      // Handle both relative and config-based paths
      if (resource === './search.json' || 
          resource === 'search.json' ||
          resource.endsWith('/search.json')) {
        url = '/static/manual/search.json';
      }
    } else if (resource instanceof Request) {
      let reqUrl = resource.url;
      if (reqUrl === './search.json' || 
          reqUrl === 'search.json' ||
          reqUrl.endsWith('/search.json')) {
        resource = new Request('/static/manual/search.json', {
          method: resource.method,
          headers: resource.headers,
          body: resource.body,
          mode: resource.mode,
          credentials: resource.credentials,
          cache: resource.cache
        });
      }
      return originalFetch.call(this, resource, config);
    }
    return originalFetch.call(this, url, config);
  };
})();
</script>'''
    
    fixed_count = 0
    
    for html_file in html_files:
        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if fix already exists
        if '// Fix search.json path' in content:
            print(f"⊘ Already fixed: {html_file.relative_to(MANUAL_DIR)}")
            continue
        
        # Add the script before closing body tag
        if '</body>' in content:
            content = content.replace('</body>', search_fix_script + '\n</body>')
            
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            fixed_count += 1
            print(f"✓ Fixed: {html_file.relative_to(MANUAL_DIR)}")
    
    print(f"\n✅ Added search.json fix to {fixed_count} files")
    return 0


if __name__ == '__main__':
    exit(add_search_fix())
