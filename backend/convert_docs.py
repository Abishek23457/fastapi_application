
import markdown
import os
import re

# Read the markdown content
with open('../Project_Documentation.md', 'r', encoding='utf-8') as f:
    text = f.read()

# Convert markdown to HTML
# Adding mermaid support by just keeping the code blocks (Mermaid JS will handle them)
html = markdown.markdown(text, extensions=['fenced_code', 'tables', 'toc'])

# Add some professional CSS for better printing/Word import
styled_html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Project Documentation</title>
<script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
<script>mermaid.initialize({{startOnLoad:true}});</script>
<style>
    body {{
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        line-height: 1.6;
        color: #333;
        max-width: 900px;
        margin: 0 auto;
        padding: 40px;
        background-color: #fff;
    }}
    h1, h2, h3, h4 {{
        color: #1a5f7a;
        margin-top: 1.5em;
        margin-bottom: 0.5em;
        border-bottom: 1px solid #eee;
        padding-bottom: 0.3em;
    }}
    h1 {{ font-size: 2.5em; text-align: center; border-bottom: 2px solid #1a5f7a; }}
    h2 {{ font-size: 1.8em; }}
    pre {{
        background-color: #f8f9fa;
        padding: 15px;
        border-radius: 8px;
        border: 1px solid #e9ecef;
        overflow-x: auto;
        font-family: 'Cascadia Code', 'Courier New', Courier, monospace;
        font-size: 0.9em;
    }}
    code {{
        background-color: #f1f3f5;
        padding: 2px 4px;
        border-radius: 4px;
        font-family: inherit;
        font-size: 0.95em;
    }}
    img {{
        max-width: 100%;
        display: block;
        margin: 20px auto;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }}
    table {{
        border-collapse: collapse;
        width: 100%;
        margin: 20px 0;
    }}
    th, td {{
        border: 1px solid #dee2e6;
        padding: 12px;
        text-align: left;
    }}
    th {{
        background-color: #f8f9fa;
        font-weight: 600;
        color: #495057;
    }}
    blockquote {{
        border-left: 5px solid #1a5f7a;
        margin: 0;
        padding: 10px 20px;
        background-color: #f0f7f9;
        font-style: italic;
    }}
    hr {{
        border: 0;
        border-top: 1px solid #ddd;
        margin: 40px 0;
    }}
    .mermaid {{
        background: white;
        padding: 10px;
        border-radius: 8px;
    }}
    @media print {{
        body {{ padding: 0; }}
        .no-print {{ display: none; }}
        h1, h2, h3 {{ page-break-after: avoid; }}
        pre, img, table {{ page-break-inside: avoid; }}
    }}
</style>
</head>
<body>
{html}
</body>
</html>
"""

# Write to an HTML file
output_path = '../Project_Documentation_Final.html'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(styled_html)

# Estimate page count
# A rough estimate: ~2500 characters per page or ~250 words per page
word_count = len(text.split())
estimated_pages = max(1, word_count // 300) # Conservative estimate

print(f"Conversion complete: {output_path}")
print(f"Total Words: {word_count}")
print(f"Estimated Pages (Standard A4): ~{estimated_pages}")
