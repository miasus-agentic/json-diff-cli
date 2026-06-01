# JSON Diff CLI

A powerful command-line tool for comparing JSON files and visualizing differences with color-coded output.

## Features

- 🔍 **Deep Comparison** - Recursively compares nested JSON structures
- 🎨 **Color-Coded Output** - Green for additions, red for deletions, yellow for changes
- 📊 **Multiple Output Formats** - Unified diff, side-by-side, or JSON patch format
- 🔧 **Flexible Comparison** - Ignore keys, compare arrays by order or content
- 💾 **Export Results** - Save diff output to file in various formats
- ⚡ **Fast & Lightweight** - Pure Python, no external dependencies

## Installation

```bash
# Clone the repository
git clone https://github.com/miasus-agentic/json-diff-cli.git
cd json-diff-cli

# Make executable
chmod +x json-diff.py

# Optional: Add to PATH
sudo ln -s $(pwd)/json-diff.py /usr/local/bin/json-diff
```

## Usage

### Basic Comparison

```bash
# Compare two JSON files
json-diff file1.json file2.json

# Compare JSON from URLs
json-diff https://api.example.com/v1/data https://api.example.com/v2/data

# Compare JSON strings
json-diff '{"a":1}' '{"a":2}'
```

### Advanced Options

```bash
# Ignore specific keys
json-diff file1.json file2.json --ignore timestamp,id

# Compare arrays by content (ignore order)
json-diff file1.json file2.json --unordered-arrays

# Output as JSON Patch (RFC 6902)
json-diff file1.json file2.json --format json-patch

# Side-by-side comparison
json-diff file1.json file2.json --format side-by-side

# Save output to file
json-diff file1.json file2.json --output diff.txt

# Show only differences (no context)
json-diff file1.json file2.json --no-context
```

## Output Formats

### Unified Diff (Default)
```
Comparing file1.json and file2.json

~ users[0].name
  - "John Doe"
  + "Jane Doe"

+ users[0].email
  + "jane@example.com"

- users[1]
  - {"name": "Bob", "age": 25}
```

### JSON Patch Format
```json
[
  {
    "op": "replace",
    "path": "/users/0/name",
    "value": "Jane Doe"
  },
  {
    "op": "add",
    "path": "/users/0/email",
    "value": "jane@example.com"
  },
  {
    "op": "remove",
    "path": "/users/1"
  }
]
```

### Side-by-Side Format
```
users[0].name          │ users[0].name
"John Doe"             │ "Jane Doe"
                       │ 
                       │ users[0].email
                       │ "jane@example.com"
                       │
users[1]               │
{"name": "Bob"...}     │
```

## Examples

### API Version Comparison
```bash
# Compare two API versions
json-diff \
  https://api.example.com/v1/schema \
  https://api.example.com/v2/schema \
  --ignore version,timestamp
```

### Configuration Validation
```bash
# Compare production vs staging config
json-diff prod-config.json staging-config.json --format json-patch
```

### Data Migration Verification
```bash
# Verify data migration
json-diff old-data.json new-data.json --unordered-arrays --ignore id,created_at
```

## Options

- `--format FORMAT` - Output format: `unified` (default), `json-patch`, `side-by-side`
- `--ignore KEYS` - Comma-separated list of keys to ignore
- `--unordered-arrays` - Compare arrays by content, ignoring order
- `--no-context` - Show only differences, no surrounding context
- `--output FILE` - Save output to file
- `--color / --no-color` - Enable/disable colored output
- `--indent N` - JSON indentation level (default: 2)
- `--sort-keys` - Sort object keys before comparison

## Use Cases

- **API Testing** - Compare API responses across versions
- **Configuration Management** - Validate config changes
- **Data Migration** - Verify data transformations
- **Code Review** - Review JSON schema changes
- **Debugging** - Identify unexpected data changes

## Exit Codes

- `0` - Files are identical
- `1` - Files differ
- `2` - Error (invalid JSON, file not found, etc.)

## License

MIT License - feel free to use and modify as needed.
