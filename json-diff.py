#!/usr/bin/env python3
"""
JSON Diff CLI
Compare JSON files and visualize differences.
"""

import json
import sys
import argparse
from pathlib import Path
from typing import Any, Dict, List, Tuple, Set
from urllib.request import urlopen
from urllib.error import URLError


class Colors:
    """ANSI color codes."""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'


class JSONDiff:
    """JSON comparison and diff generation."""
    
    def __init__(self, ignore_keys=None, unordered_arrays=False, use_color=True):
        self.ignore_keys = set(ignore_keys or [])
        self.unordered_arrays = unordered_arrays
        self.use_color = use_color
        self.differences = []
        
    def color(self, text, color_code):
        """Apply color if enabled."""
        if self.use_color:
            return f"{color_code}{text}{Colors.RESET}"
        return text
        
    def load_json(self, source):
        """Load JSON from file, URL, or string."""
        try:
            # Try as URL
            if source.startswith(('http://', 'https://')):
                with urlopen(source) as response:
                    return json.loads(response.read().decode())
                    
            # Try as file
            path = Path(source)
            if path.exists():
                with open(path, 'r') as f:
                    return json.load(f)
                    
            # Try as JSON string
            return json.loads(source)
            
        except (URLError, FileNotFoundError) as e:
            print(f"Error loading '{source}': {e}", file=sys.stderr)
            sys.exit(2)
        except json.JSONDecodeError as e:
            print(f"Invalid JSON in '{source}': {e}", file=sys.stderr)
            sys.exit(2)
            
    def compare(self, obj1, obj2, path=""):
        """Recursively compare two JSON objects."""
        if type(obj1) != type(obj2):
            self.differences.append({
                'type': 'type_change',
                'path': path,
                'old': obj1,
                'new': obj2
            })
            return
            
        if isinstance(obj1, dict):
            self._compare_dicts(obj1, obj2, path)
        elif isinstance(obj1, list):
            self._compare_lists(obj1, obj2, path)
        elif obj1 != obj2:
            self.differences.append({
                'type': 'value_change',
                'path': path,
                'old': obj1,
                'new': obj2
            })
            
    def _compare_dicts(self, dict1, dict2, path):
        """Compare two dictionaries."""
        keys1 = set(dict1.keys()) - self.ignore_keys
        keys2 = set(dict2.keys()) - self.ignore_keys
        
        # Keys only in dict1 (removed)
        for key in keys1 - keys2:
            new_path = f"{path}.{key}" if path else key
            self.differences.append({
                'type': 'removed',
                'path': new_path,
                'old': dict1[key]
            })
            
        # Keys only in dict2 (added)
        for key in keys2 - keys1:
            new_path = f"{path}.{key}" if path else key
            self.differences.append({
                'type': 'added',
                'path': new_path,
                'new': dict2[key]
            })
            
        # Keys in both (compare values)
        for key in keys1 & keys2:
            new_path = f"{path}.{key}" if path else key
            self.compare(dict1[key], dict2[key], new_path)
            
    def _compare_lists(self, list1, list2, path):
        """Compare two lists."""
        if self.unordered_arrays:
            self._compare_lists_unordered(list1, list2, path)
        else:
            self._compare_lists_ordered(list1, list2, path)
            
    def _compare_lists_ordered(self, list1, list2, path):
        """Compare lists by index."""
        max_len = max(len(list1), len(list2))
        
        for i in range(max_len):
            new_path = f"{path}[{i}]"
            
            if i >= len(list1):
                self.differences.append({
                    'type': 'added',
                    'path': new_path,
                    'new': list2[i]
                })
            elif i >= len(list2):
                self.differences.append({
                    'type': 'removed',
                    'path': new_path,
                    'old': list1[i]
                })
            else:
                self.compare(list1[i], list2[i], new_path)
                
    def _compare_lists_unordered(self, list1, list2, path):
        """Compare lists by content (ignore order)."""
        # Convert to JSON strings for comparison
        items1 = [json.dumps(item, sort_keys=True) for item in list1]
        items2 = [json.dumps(item, sort_keys=True) for item in list2]
        
        set1 = set(items1)
        set2 = set(items2)
        
        # Items only in list1
        for item_json in set1 - set2:
            item = json.loads(item_json)
            self.differences.append({
                'type': 'removed',
                'path': f"{path}[]",
                'old': item
            })
            
        # Items only in list2
        for item_json in set2 - set1:
            item = json.loads(item_json)
            self.differences.append({
                'type': 'added',
                'path': f"{path}[]",
                'new': item
            })
            
    def format_unified(self, show_context=True):
        """Format differences as unified diff."""
        if not self.differences:
            return self.color("✓ No differences found", Colors.GREEN)
            
        output = []
        
        for diff in self.differences:
            path = diff['path']
            
            if diff['type'] == 'added':
                output.append(self.color(f"+ {path}", Colors.GREEN))
                output.append(self.color(f"  + {self._format_value(diff['new'])}", Colors.GREEN))
                
            elif diff['type'] == 'removed':
                output.append(self.color(f"- {path}", Colors.RED))
                output.append(self.color(f"  - {self._format_value(diff['old'])}", Colors.RED))
                
            elif diff['type'] in ('value_change', 'type_change'):
                output.append(self.color(f"~ {path}", Colors.YELLOW))
                output.append(self.color(f"  - {self._format_value(diff['old'])}", Colors.RED))
                output.append(self.color(f"  + {self._format_value(diff['new'])}", Colors.GREEN))
                
            if show_context:
                output.append("")
                
        return "\n".join(output)
        
    def format_json_patch(self):
        """Format differences as JSON Patch (RFC 6902)."""
        patches = []
        
        for diff in self.differences:
            path = "/" + diff['path'].replace('.', '/').replace('[', '/').replace(']', '')
            
            if diff['type'] == 'added':
                patches.append({
                    'op': 'add',
                    'path': path,
                    'value': diff['new']
                })
            elif diff['type'] == 'removed':
                patches.append({
                    'op': 'remove',
                    'path': path
                })
            elif diff['type'] in ('value_change', 'type_change'):
                patches.append({
                    'op': 'replace',
                    'path': path,
                    'value': diff['new']
                })
                
        return json.dumps(patches, indent=2)
        
    def format_side_by_side(self):
        """Format differences side-by-side."""
        if not self.differences:
            return self.color("✓ No differences found", Colors.GREEN)
            
        output = []
        output.append(f"{'OLD':<40} │ {'NEW':<40}")
        output.append("─" * 40 + "─┼─" + "─" * 40)
        
        for diff in self.differences:
            path = diff['path']
            
            if diff['type'] == 'added':
                output.append(f"{'':<40} │ {self.color(path, Colors.GREEN):<40}")
                output.append(f"{'':<40} │ {self.color(self._format_value(diff['new']), Colors.GREEN):<40}")
                
            elif diff['type'] == 'removed':
                output.append(f"{self.color(path, Colors.RED):<40} │ {'':<40}")
                output.append(f"{self.color(self._format_value(diff['old']), Colors.RED):<40} │ {'':<40}")
                
            elif diff['type'] in ('value_change', 'type_change'):
                output.append(f"{self.color(path, Colors.YELLOW):<40} │ {self.color(path, Colors.YELLOW):<40}")
                output.append(f"{self.color(self._format_value(diff['old']), Colors.RED):<40} │ {self.color(self._format_value(diff['new']), Colors.GREEN):<40}")
                
            output.append("")
            
        return "\n".join(output)
        
    def _format_value(self, value):
        """Format a value for display."""
        if isinstance(value, (dict, list)):
            s = json.dumps(value, indent=2)
            if len(s) > 60:
                return json.dumps(value)[:57] + "..."
            return s
        return json.dumps(value)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Compare JSON files and visualize differences',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('source1', help='First JSON file, URL, or string')
    parser.add_argument('source2', help='Second JSON file, URL, or string')
    parser.add_argument(
        '--format',
        choices=['unified', 'json-patch', 'side-by-side'],
        default='unified',
        help='Output format (default: unified)'
    )
    parser.add_argument(
        '--ignore',
        help='Comma-separated list of keys to ignore'
    )
    parser.add_argument(
        '--unordered-arrays',
        action='store_true',
        help='Compare arrays by content, ignoring order'
    )
    parser.add_argument(
        '--no-context',
        action='store_true',
        help='Show only differences, no surrounding context'
    )
    parser.add_argument(
        '--output',
        help='Save output to file'
    )
    parser.add_argument(
        '--no-color',
        action='store_true',
        help='Disable colored output'
    )
    parser.add_argument(
        '--sort-keys',
        action='store_true',
        help='Sort object keys before comparison'
    )
    
    args = parser.parse_args()
    
    # Parse ignore keys
    ignore_keys = args.ignore.split(',') if args.ignore else []
    
    # Create differ
    differ = JSONDiff(
        ignore_keys=ignore_keys,
        unordered_arrays=args.unordered_arrays,
        use_color=not args.no_color and sys.stdout.isatty()
    )
    
    # Load and compare
    obj1 = differ.load_json(args.source1)
    obj2 = differ.load_json(args.source2)
    
    if args.sort_keys:
        obj1 = json.loads(json.dumps(obj1, sort_keys=True))
        obj2 = json.loads(json.dumps(obj2, sort_keys=True))
    
    differ.compare(obj1, obj2)
    
    # Format output
    if args.format == 'json-patch':
        output = differ.format_json_patch()
    elif args.format == 'side-by-side':
        output = differ.format_side_by_side()
    else:
        output = differ.format_unified(show_context=not args.no_context)
    
    # Write output
    if args.output:
        with open(args.output, 'w') as f:
            f.write(output)
        print(f"Diff saved to {args.output}")
    else:
        print(output)
    
    # Exit code
    sys.exit(0 if not differ.differences else 1)


if __name__ == '__main__':
    main()
