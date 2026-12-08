# Draft Cadence Lint

> **Live browser demo & full guide (zero upload):** [https://skill.knowhy.net/skills/draft-cadence-desk/](https://skill.knowhy.net/skills/draft-cadence-desk/) · [All 12 Offline Skills](https://skill.knowhy.net/)

A tiny local wording and sentence-length check for English and Simplified Chinese. It shows the original line and column and can flag repeated wording in CI.

![Example terminal run](preview.png)

```sh
python3 cadence_lint.py example-en.md --lang en
python3 cadence_lint.py example-zh.md --lang zh --json --fail-on strong
python3 selftest.py
```

Requires Python 3.9+. Input is a UTF-8 Markdown or text document up to 512,000 bytes. Exit 0 means the scan completed, 1 means a strong cue was found when that gate was enabled, and 2 means invalid input or usage. The examples are fictional. MIT licensed.

The full **Draft Cadence Desk** kit ($5 · 6 languages · Offline Workbench + Fact Guard) is a Knowhy Studio release. Check the official shops for listing availability on [Gumroad](https://orientai.gumroad.com), [Ko-fi](https://ko-fi.com/knowhy/shop), and [itch.io](https://knowhy.itch.io).
