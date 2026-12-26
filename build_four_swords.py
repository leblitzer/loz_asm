"""Build the ASM sources with cc65; no post-link ROM patching."""
import argparse
from pathlib import Path
import hashlib
import shutil
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent

def find_tool(name):
    for suffix in ("", ".exe"):
        candidate = ROOT / "ext" / (name + suffix)
        if candidate.is_file():
            return str(candidate)
    path = shutil.which(name)
    if path:
        return path
    raise SystemExit(f"Install cc65 or put {name} in ext/.")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, nargs="?", help="Personal original NES ROM (for binary resources)")
    parser.add_argument("--no-extract", action="store_true", help="Reuse previously extracted resources")
    args = parser.parse_args()
    bin_dir, obj_dir = ROOT / "bin", ROOT / "obj"
    bin_dir.mkdir(exist_ok=True)
    obj_dir.mkdir(exist_ok=True)
    header = bin_dir / "OriginalNesHeader.bin"
    blocks = list(ET.parse(ROOT / "src/bins.xml").getroot())
    if not args.no_extract:
        if args.rom is None:
            parser.error("Provide your original ROM or use --no-extract after the initial build.")
        image = args.rom.read_bytes()
        if len(image) != 131088 or image[:4] != b"NES\x1a" or image[4] != 8 or image[5] != 0 or image[6] & 4:
            raise SystemExit("Expected an iNES ROM with 8 PRG banks, no trainer or CHR ROM.")
        header.write_bytes(image[:16])
        for block in blocks:
            offset, length = int(block.attrib["Offset"]) + 16, int(block.attrib["Length"])
            path = bin_dir / block.attrib["FileName"]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(image[offset:offset+length])
    elif not header.is_file() or any(not (bin_dir / b.attrib["FileName"]).is_file() or (bin_dir / b.attrib["FileName"]).stat().st_size != int(b.attrib["Length"]) for b in blocks):
        raise SystemExit("Missing or incomplete extracted resources. Run once with your original ROM.")
    ca65, ld65 = find_tool("ca65"), find_tool("ld65")
    objects = []
    for source in sorted((ROOT / "src").glob("*.asm")):
        obj = obj_dir / (source.stem + ".o")
        subprocess.run([ca65, str(source), "-g", "-o", str(obj), "--bin-include-dir", str(bin_dir)], check=True, cwd=ROOT)
        objects.append(str(obj))
    raw = bin_dir / "Z-four-swords.bin"
    subprocess.run([ld65, "-o", str(raw), "-C", str(ROOT / "src/Z.cfg"), "-m", str(obj_dir / "four-swords.map"), "--dbgfile", str(obj_dir / "four-swords.dbg"), *objects], check=True, cwd=ROOT)
    result = header.read_bytes() + raw.read_bytes()
    if len(result) != 131088:
        raise SystemExit("Unexpected ROM size.")
    output = bin_dir / "Z-four-swords.nes"
    output.write_bytes(result)
    print("SHA-256:", hashlib.sha256(result).hexdigest())
    print("Output:", output)

if __name__ == "__main__":
    main()
