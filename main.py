import argparse
import re
from pathlib import Path

# ======= ALAPÉRTELMEZÉSEK =======
DEFAULT_INPUT  = Path("/mnt/c/Users/Levinwork/Documents/Nytud/2feladat/RedditGetter/input")   # ide írd a default bemeneti mappát
DEFAULT_OUTPUT = Path("/mnt/c/Users/Levinwork/Documents/Nytud/2feladat/RedditGetter/output")   # ide írd a default kimeneti mappát
# ===============================

SUB_PATTERN = re.compile(r"\br/([A-Za-z0-9_]+)\b")
USER_BY_PATTERN = re.compile(r"\bby\s+([A-Za-z0-9_]+)\s*:", re.IGNORECASE)
USER_LINESTART_PATTERN = re.compile(r"^\s*(?!Post\b)(?!comment\b)([A-Za-z0-9_]+)\s*:", re.IGNORECASE)

def load_existing(path: Path) -> set[str]:
    if not path.exists():
        return set()
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return set()
    return {line.strip() for line in content.splitlines() if line.strip()}

def save_sorted(path: Path, items: set[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)  # kimeneti mappát létrehozza, ha nincs
    path.write_text("\n".join(sorted(items)) + ("\n" if items else ""), encoding="utf-8")

def collect_from_file(path: Path, subs: set[str], users: set[str]) -> None:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        print(f"Nem sikerült beolvasni: {path} ({e})")
        return

    for line in text.splitlines():
        # ---- SUBREDDIT NORMALIZÁLÁS ----
        for m in SUB_PATTERN.findall(line):
            name = m.lower().lstrip("/")
            if not name.startswith("r/"):
                name = "r/" + name
            subs.add(name)

        # ---- USERNAMEK ----
        m1 = USER_BY_PATTERN.search(line)
        if m1:
            users.add(m1.group(1))
        m2 = USER_LINESTART_PATTERN.search(line)
        if m2:
            users.add(m2.group(1))


def main():
    ap = argparse.ArgumentParser(description="Szubredditek és felhasználónevek kigyűjtése .txt fájlokból, duplikációk nélkül.")
    ap.add_argument("--indir", type=Path, help="Bemeneti mappa (ha nincs megadva, DEFAULT_INPUT lesz).")
    ap.add_argument("--recursive", "-r", action="store_true", help="Alkönyvtárakat is bejár.")
    ap.add_argument("--outdir", type=Path, help="Kimeneti mappa (ha nincs megadva, DEFAULT_OUTPUT lesz).")
    args = ap.parse_args()

    indir = args.indir or DEFAULT_INPUT
    outdir = args.outdir or DEFAULT_OUTPUT

    if not indir.exists() or not indir.is_dir():
        raise SystemExit(f"Hiba: {indir} nem létező mappa.")

    out_subs  = outdir / "msubs.txt"
    out_users = outdir / "musers.txt"

    pattern = "**/*.txt" if args.recursive else "*.txt"
    txt_files = sorted(indir.glob(pattern))
    if not txt_files:
        print("Nem találtam .txt fájlokat.")
        return

    subs_all  = load_existing(out_subs)
    users_all = load_existing(out_users)

    subs_new: set[str] = set()
    users_new: set[str] = set()

    for p in txt_files:
        collect_from_file(p, subs_new, users_new)

    subs_all |= (subs_new - subs_all)
    users_all |= (users_new - users_all)

    save_sorted(out_subs, subs_all)
    save_sorted(out_users, users_all)

    print(f"Kész.\n  Szubredditek -> {out_subs} (összesen {len(subs_all)})"
          f"\n  Felhasználók -> {out_users} (összesen {len(users_all)})")

if __name__ == "__main__":
    main()
