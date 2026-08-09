"""Patch gem5 MinorCPU.py FloatSimdFU opLat/issueLat for one experiment.
Run from the gem5 repository root. Always commit or back up before patching.
"""
import argparse
import pathlib
import re

parser = argparse.ArgumentParser()
parser.add_argument("--minor-cpu", default="src/cpu/minor/MinorCPU.py")
parser.add_argument("--opLat", type=int, required=True)
parser.add_argument("--issueLat", type=int, required=True)
args = parser.parse_args()

if args.opLat + args.issueLat != 7:
    raise SystemExit("Assignment requires opLat + issueLat = 7")

path = pathlib.Path(args.minor_cpu)
text = path.read_text()
pattern = re.compile(r"(class MinorDefaultFloatSimdFU\(MinorFU\):.*?timings = \[MinorFUTiming\(description=['\"]FloatSimd['\"].*?\]\n)(\s*opLat\s*=\s*\d+)(\n)", re.S)
replacement = rf"\1    issueLat = {args.issueLat}\n    opLat = {args.opLat}\3"
new_text, count = pattern.subn(replacement, text, count=1)
if count != 1:
    raise SystemExit("Could not locate MinorDefaultFloatSimdFU block")
path.write_text(new_text)
print(f"Updated FloatSimdFU: opLat={args.opLat}, issueLat={args.issueLat}")
