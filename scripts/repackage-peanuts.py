#!/usr/bin/env python3
"""Repackage and validate a Banners-Turnip Mesa build for the Peanuts Native loader."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

def run(*args: str) -> str:
    return subprocess.check_output(args, text=True, stderr=subprocess.STDOUT)

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--mesa-commit", required=True)
    ap.add_argument("--recipe-commit", required=True)
    args = ap.parse_args()
    if not args.input.is_file():
        raise SystemExit(f"Input package not found: {args.input}")

    with zipfile.ZipFile(args.input) as src:
        bad = src.testzip()
        if bad:
            raise SystemExit(f"Corrupt source ZIP member: {bad}")
        names = src.namelist()
        if "meta.json" not in names or "libvulkan_freedreno.so" not in names:
            raise SystemExit(f"Unexpected upstream package members: {names}")
        meta = json.loads(src.read("meta.json"))
        library = src.read("libvulkan_freedreno.so")

    if len(library) < 1_000_000:
        raise SystemExit(f"Library unexpectedly small: {len(library)} bytes")

    with tempfile.TemporaryDirectory() as td:
        lib_path = Path(td) / "vulkan.ad0xxx.so"
        lib_path.write_bytes(library)
        elf = run("llvm-readelf", "-h", str(lib_path))
        if "ELF64" not in elf or "AArch64" not in elf:
            raise SystemExit("Driver is not an ELF64 AArch64 shared library")
        symbols = run("llvm-readelf", "--dyn-syms", str(lib_path))
        if not re.search(r"\b(HMI|vk_icdGetInstanceProcAddr)\b", symbols):
            raise SystemExit("Android Vulkan HAL entry point was not found")
        phdr = run("llvm-readelf", "-lW", str(lib_path))
        loads = [line.split() for line in phdr.splitlines() if line.lstrip().startswith("LOAD")]
        if not loads:
            raise SystemExit("ELF has no PT_LOAD segments")
        for fields in loads:
            offset, vaddr, align = int(fields[1], 16), int(fields[2], 16), int(fields[-1], 16)
            if align < 0x4000 or align % 0x4000:
                raise SystemExit(f"PT_LOAD is not 16-KiB compatible: align={align:#x}")
            if (offset - vaddr) % align:
                raise SystemExit(f"PT_LOAD offset/vaddr mismatch for alignment {align:#x}")

    output_meta = {
        "schemaVersion": 1,
        "name": f"Turnip-Peanuts-A830-MesaMain-{args.mesa_commit[:10]}",
        "description": (
            "Experimental Adreno 830 build from Mesa main; includes the A830-specific "
            "has_fs_tex_prefetch adjustment. CI build only; device compatibility and "
            "performance still require on-device testing."
        ),
        "author": "Lixmodz",
        "packageVersion": "1",
        "vendor": "Mesa",
        "driverVersion": meta.get("driverVersion", "Vulkan version not reported"),
        "minApi": 34,
        "libraryName": "vulkan.ad0xxx.so",
        "mesaCommit": args.mesa_commit,
        "buildRecipe": "The412Banner/Banners-Turnip",
        "buildRecipeCommit": args.recipe_commit,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        out.writestr("vulkan.ad0xxx.so", library)
        out.writestr("meta.json", json.dumps(output_meta, indent=2) + "\n")
    with zipfile.ZipFile(args.output) as check:
        if check.testzip() is not None:
            raise SystemExit("Repacked driver ZIP failed CRC validation")
        if set(check.namelist()) != {"vulkan.ad0xxx.so", "meta.json"}:
            raise SystemExit(f"Unexpected final package structure: {check.namelist()}")
        final_meta = json.loads(check.read("meta.json"))
        if final_meta["libraryName"] != "vulkan.ad0xxx.so":
            raise SystemExit("Final meta.json libraryName mismatch")
    digest = sha256(args.output.read_bytes())
    print(f"Validated package: {args.output}")
    print(f"Library size: {len(library)} bytes")
    print(f"Driver SHA-256: {sha256(library)}")
    print(f"ZIP SHA-256: {digest}")
    print(f"Mesa commit: {args.mesa_commit}")
    print(f"Build recipe commit: {args.recipe_commit}")

if __name__ == "__main__":
    main()
