#!/usr/bin/env python3
"""Flag a small set of wording and sentence-opening cues in one UTF-8 draft."""
import argparse
import json
from math import sqrt
from pathlib import Path
import re
import sys

PHRASES = {
    "en": ("a new chapter begins", "at the heart of it all", "a step in the right direction"),
    "zh": ("打开无限可能", "迈向全新篇章", "赋予全新意义"),
}
WORD = re.compile(r"[\u3400-\u9fff]|[A-Za-z0-9]+(?:['’][A-Za-z]+)*")


def scan(text, lang):
    text = text.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    protected = re.compile(r"(?m)^([ ]{0,3})(`{3,}|~{3,})[^\n]*\n[\s\S]*?(?:^[ ]{0,3}\2[^\n]*$|\Z)|`[^`\n]+`|https?://[^\s)]+|<!--\s*cadence:protect\s*-->[\s\S]*?(?:<!--\s*cadence:end\s*-->|\Z)|<[^>\n]+>")
    clean = protected.sub(lambda hit: re.sub(r"[^\n]", " ", hit.group()), text)
    findings = []
    for term in PHRASES[lang]:
        pattern = re.escape(term)
        if lang == "en":
            pattern = r"(?<![A-Za-z0-9])" + pattern + r"(?![A-Za-z0-9])"
        hits = list(re.finditer(pattern, clean, re.IGNORECASE))
        for hit in hits:
            findings.append({"line": clean.count("\n", 0, hit.start()) + 1,
                             "column": hit.start() - clean.rfind("\n", 0, hit.start()),
                             "phrase": text[hit.start():hit.end()],
                             "severity": "strong" if len(hits) > 1 else "hint"})
    findings.sort(key=lambda item: (item["line"], item["column"]))
    lengths = [len(WORD.findall(sentence)) for sentence in re.split(r"[.!?。！？]+|\n\s*\n", clean)]
    lengths = [length for length in lengths if length >= 4]
    count = len(lengths)
    mean = sum(lengths) / count if count else 0
    deviation = sqrt(sum((length - mean) ** 2 for length in lengths) / count) if count else 0
    return {"lang": lang, "findings": findings,
            "sentence_length": {"n": count, "mean": round(mean, 4), "sigma": round(deviation, 4),
                                "cv": round(deviation / mean, 4) if mean else 0}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", type=Path)
    parser.add_argument("--lang", choices=PHRASES, default="en")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--fail-on", choices=["strong"])
    args = parser.parse_args(argv)
    try:
        if args.draft.suffix.lower() not in {".md", ".markdown", ".txt"}:
            raise ValueError("Expected Markdown or TXT")
        with args.draft.open("rb") as source:
            raw = source.read(512001)
        if len(raw) > 512000:
            raise ValueError("Draft exceeds 512,000 bytes")
        draft = raw.decode("utf-8")
        if "\0" in draft:
            raise ValueError("NUL in draft")
        result = scan(draft, args.lang)
    except (OSError, ValueError) as error:
        print(f"cadence-lint: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        stats = result["sentence_length"]
        print(f'Sentence length   n={stats["n"]}  mean={stats["mean"]}  sigma={stats["sigma"]}  CV={stats["cv"]}')
        for item in result["findings"]:
            print(f'{item["line"]}:{item["column"]}  {item["severity"]:6}  {item["phrase"]}')
    return int(args.fail_on == "strong" and any(item["severity"] == "strong" for item in result["findings"]))


if __name__ == "__main__":
    sys.exit(main())
