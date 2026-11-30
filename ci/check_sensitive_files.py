"""Heuristic guard for common secret-bearing filenames and obvious credential strings."""
from __future__ import annotations
from pathlib import Path
import re
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
FORBIDDEN={".env","id_rsa","id_ed25519","credentials.json","secrets.json"}
PATTERNS=[re.compile(r"(?i)(?:api[_-]?key|api[_-]?secret|secret[_-]?key)\s*[:=]\s*['\"]?[A-Za-z0-9_./+=-]{20,}"),re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")]
def paths():
 try:
  out=subprocess.check_output(["git","ls-files","-co","--exclude-standard"],cwd=ROOT,text=True)
  return [ROOT/p for p in out.splitlines() if (ROOT/p).is_file()]
 except (OSError,subprocess.CalledProcessError):
  return [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts]
def main():
 bad=[]
 for p in paths():
  if p.name.lower() in FORBIDDEN: bad.append(f"forbidden secret filename: {p.relative_to(ROOT)}"); continue
  try: text=p.read_text(encoding="utf-8")
  except (UnicodeError,OSError): continue
  if any(rx.search(text) for rx in PATTERNS): bad.append(f"possible credential material: {p.relative_to(ROOT)}")
 if bad: print("\n".join(bad),file=sys.stderr); return 1
 print("Sensitive-file heuristic scan passed (not a substitute for dedicated secret scanning).")
 return 0
if __name__=="__main__": raise SystemExit(main())
