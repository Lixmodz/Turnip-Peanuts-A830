#!/usr/bin/env python3
"""Apply the A830 fragment-texture-prefetch workaround to the pinned Mesa tree.

The upstream helper's exact list-string anchor drifted from the pinned Mesa
source. This version scopes the edit to the Adreno 830 add_gpus() block and
fails closed if the expected structure is not present.
"""
from pathlib import Path
import re
import sys

path = Path("src/freedreno/common/freedreno_devices.py")
text = path.read_text()
anchor = 'GPUId(chip_id=0xffff44050000, name="Adreno (TM) 830")'
pos = text.find(anchor)
if pos < 0:
    sys.exit("ERROR: Adreno 830 GPU entry not found")

start = text.rfind("add_gpus([", 0, pos)
end_marker = text.find("\n    ))", pos)
if start < 0 or end_marker < 0:
    sys.exit("ERROR: could not isolate Adreno 830 add_gpus block")
end = end_marker + len("\n    ))")
block = text[start:end]

if "has_fs_tex_prefetch" in block:
    print("A830 prefetch workaround already present")
else:
    pattern = re.compile(
        r"(\[\s*a7xx_base,\s*a7xx_gen3,\s*a8xx_base,\s*a8xx_gen1)\s*\]"
    )
    patched, count = pattern.subn(
        r"\1, GPUProps(has_fs_tex_prefetch = False)]", block, count=1
    )
    if count != 1:
        sys.exit("ERROR: A830 props list did not match expected Gen8 inheritance")
    text = text[:start] + patched + text[end:]
    compile(text, str(path), "exec")
    path.write_text(text)
    print("Applied has_fs_tex_prefetch = False to Adreno 830 only")

# Verify the final A830 block, not another GPU's settings.
pos = text.find(anchor)
start = text.rfind("add_gpus([", 0, pos)
end_marker = text.find("\n    ))", pos)
block = text[start:end_marker + len("\n    ))")]
if "GPUProps(has_fs_tex_prefetch = False)" not in block:
    sys.exit("ERROR: A830 tuning verification failed")
print("A830 tuning verification passed")
