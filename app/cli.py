import argparse
import json
import sys
from pathlib import Path
from app.core import rhyme_engine


def analyze_text(text: str):
    return rhyme_engine.analyze_lyrics(text)


def load_file(path: str) -> str:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return p.read_text(encoding='utf-8')


def main(argv=None):
    parser = argparse.ArgumentParser(prog='thai_rhyme_cli')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--text','-t',help='Lyrics text (use \n for newlines)')
    group.add_argument('--file','-f',help='Path to a text file containing lyrics')
    parser.add_argument('--out','-o',help='Optional output file to write JSON report')
    parser.add_argument('--pretty',action='store_true',help='Pretty-print JSON output')
    args = parser.parse_args(argv)
    try:
        if args.file:
            text = load_file(args.file)
        else:
            text = args.text
        report = analyze_text(text)
        out_str = json.dumps(report, ensure_ascii=False, indent=2 if args.pretty else None)
        if args.out:
            Path(args.out).write_text(out_str, encoding='utf-8')
        else:
            print(out_str)
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2

if __name__ == '__main__':
    raise SystemExit(main())
