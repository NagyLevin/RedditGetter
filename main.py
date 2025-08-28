import argparse
import re
from pathlib import Path

# ======= DEFAULT DIRECTORIES =======
DEFAULT_INPUT  = Path("/mnt/c/Users/Levinwork/Documents/Nytud/2feladat/RedditGetter/input")
DEFAULT_OUTPUT = Path("/mnt/c/Users/Levinwork/Documents/Nytud/2feladat/RedditGetter/output")
# ===================================

SUB_PATTERN = re.compile(r"\br/([A-Za-z0-9_]+)\b")
USER_BY_PATTERN = re.compile(r"\bby\s+([A-Za-z0-9_]+)\s*:", re.IGNORECASE)
USER_LINESTART_PATTERN = re.compile(r"^\s*(?!Post\b)(?!comment\b)([A-Za-z0-9_]+)\s*:", re.IGNORECASE)

def load_existing(path: Path) -> list[str]:
    """Load existing items from a file into a list, preserving order."""
    if not path.exists():
        return []
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return []
    return [line.strip() for line in content.splitlines() if line.strip()]

def save_items(path: Path, items: list[str], sort: bool) -> None:
    """Save items to a file, either preserving order or sorted alphabetically."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = sorted(dict.fromkeys(items)) if sort else list(dict.fromkeys(items))
    path.write_text("\n".join(data) + ("\n" if data else ""), encoding="utf-8")

def collect_from_file(path: Path, subs: list[str], users: list[str]) -> None:
    """Extract subreddit and usernames from a single text file."""
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        print(f"Could not read file: {path} ({e})")
        return

    for line in text.splitlines():
        # ---- SUBREDDIT EXTRACTION ----
        for m in SUB_PATTERN.findall(line):
            name = m.lower().lstrip("/")
            if not name.startswith("r/"):
                name = "r/" + name
            subs.append(name)

        # ---- USERNAME EXTRACTION ----
        m1 = USER_BY_PATTERN.search(line)
        if m1:
            users.append(m1.group(1))
        m2 = USER_LINESTART_PATTERN.search(line)
        if m2:
            users.append(m2.group(1))

def main():
    ap = argparse.ArgumentParser(
        description="Extract subreddits and usernames from .txt files without duplicates."
    )
    ap.add_argument("--indir", type=Path, help="Input directory (default: DEFAULT_INPUT).")
    ap.add_argument("--recursive", "-r", action="store_true", help="Scan subdirectories recursively.")
    ap.add_argument("--outdir", type=Path, help="Output directory (default: DEFAULT_OUTPUT).")
    ap.add_argument("--sort", action="store_true", help="Sort output alphabetically instead of preserving order.")
    args = ap.parse_args()

    indir = args.indir or DEFAULT_INPUT
    outdir = args.outdir or DEFAULT_OUTPUT

    if not indir.exists() or not indir.is_dir():
        raise SystemExit(f"Error: {indir} is not a valid directory.")

    out_subs  = outdir / "msubs.txt"
    out_users = outdir / "musers.txt"

    pattern = "**/*.txt" if args.recursive else "*.txt"
    txt_files = sorted(indir.glob(pattern))
    if not txt_files:
        print("No .txt files found.")
        return

    subs_all  = load_existing(out_subs)
    users_all = load_existing(out_users)

    subs_new: list[str] = []
    users_new: list[str] = []

    for p in txt_files:
        collect_from_file(p, subs_new, users_new)

    # Merge new findings while preserving order
    subs_all.extend(x for x in subs_new if x not in subs_all)
    users_all.extend(x for x in users_new if x not in users_all)

    save_items(out_subs, subs_all, args.sort)
    save_items(out_users, users_all, args.sort)

    print(f"Done.\n  Subreddits -> {out_subs} (total {len(set(subs_all))})"
          f"\n  Users      -> {out_users} (total {len(set(users_all))})")

if __name__ == "__main__":
    main()
