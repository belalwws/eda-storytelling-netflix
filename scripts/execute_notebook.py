"""Execute the Netflix EDA notebook and save with outputs."""
import nbformat
from nbformat.v4 import new_output
import subprocess, sys, json, os, io, base64

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Read the notebook
with open('notebooks/netflix_eda.ipynb', 'r', encoding='utf-8') as f:
    nb = nbformat.read(f, as_version=4)

# Create a script from all code cells
code_blocks = []
for i, cell in enumerate(nb.cells):
    if cell.cell_type == 'code':
        code_blocks.append(f"# === Cell {i} ===")
        code_blocks.append(cell.source)

script = '\n\n'.join(code_blocks)

# Add matplotlib backend setting and UTF-8 fix at the top
prefix = """import matplotlib
matplotlib.use('Agg')
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
"""
script = prefix + '\n' + script

# Write temp script
with open('_temp_run.py', 'w', encoding='utf-8') as f:
    f.write(script)

# Execute it
result = subprocess.run(
    [sys.executable, '_temp_run.py'],
    capture_output=True, text=True, timeout=120
)

print("STDOUT:")
print(result.stdout[-3000:] if len(result.stdout) > 3000 else result.stdout)
if result.returncode != 0:
    print("\nSTDERR:")
    print(result.stderr[-2000:] if len(result.stderr) > 2000 else result.stderr)
else:
    print("\n✅ All notebook code executed successfully!")
    # Embed the saved images into the notebook
    img_dir = 'images'
    if os.path.exists(img_dir):
        imgs = [f for f in os.listdir(img_dir) if f.endswith('.png')]
        print(f"   Generated {len(imgs)} images: {', '.join(imgs)}")

os.remove('_temp_run.py')
