"""Extract the tables embedded in the standalone manuscript."""
import argparse
import sys
import json
from pathlib import Path
import re

if sys.flags.optimize:
    raise SystemExit("Table validation requires Python without optimization.")

DRAFT = Path(__file__).resolve().parent
STUDY = DRAFT
PAPER = DRAFT / "paper.tex"


def source(path):
    return (STUDY / path).read_text(encoding="utf-8")


def capture(pattern, text):
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        raise ValueError(f"Missing data for {pattern}")
    return match.groups()


def tex_row(*cells):
    return " & ".join(str(cell) for cell in cells) + r" \\"


def results_and_checks():
    rest = source("reviews/progressions.md")
    w11, low, last11, six, first11, seven = capture(
        r"\|A　周長(\d+)\|成立\|円筒の最小色数は (\d+)≤n≤(\d+) で(\d+)、n≥(\d+) で(\d+)", rest)
    threshold, period = capture(r"全 m≥(\d+) で高さ(\d+)のトーラスが6", rest)
    w13, w17 = capture(r"\|周長 (\d+)・(\d+)\|成立", source("reviews/seeds.md"))
    w23, w31, w35 = capture(r"\|B　周長(\d+)・(\d+)・(\d+)\|成立", rest)
    w19, = capture(r"\|C　周長(\d+)\|成立", rest)
    free14 = capture(r"^exact-free-\d+\.txt (\d+) (\d+) P V E P5 C4 \d+ (\d+) (\d+) (\d+) colors .* PASS$",
                     source("reviews/witnesses.log"))
    assert free14[0] == w19
    heights = [tuple(int(cell) for cell in free14[1:])]
    check = source("reviews/physical-counts.md")
    for width, height, edges, paths, cycles in re.findall(
            r"^\| C(\d+)□P(\d+)（[^|]+ \| \d+ \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| 0〜5 \| PASS \|$", check, re.M):
        assert width == w19
        heights.append(tuple(int(cell.replace(",", "")) for cell in (height, edges, paths, cycles)))
    heights.sort()
    assert len(heights) == 3 and len(set(h[0] for h in heights)) == 3
    last19 = heights[-1][0]
    bounds = json.loads(source("windows/results.json"))["bounds"]
    n0 = bounds["N0"]
    assert n0 == 2 * bounds["margin_each_end"] + 5 + bounds["longest_path"]
    widths = ",".join((w13, w17, w23, w31, w35))
    data = [
        ("torus-twelve", "Torus", rf"$m\ge{threshold}$", f"$n={period}$", six),
        ("cylinder-upper", "Cylinder", rf"$m\ge{threshold}$", rf"$n\ge{low}$", six),
        ("fixed-widths", "Cylinder", rf"$m\in\{{{widths}\}}$", rf"$n\ge{low}$", six),
        ("eleven", "Cylinder", f"$m={w11}$", rf"${low}\le n\le{last11}$", six),
        ("eleven", "Cylinder", f"$m={w11}$", rf"$n\ge{first11}$", seven),
        ("nineteen-short", "Cylinder", f"$m={w19}$", rf"${low}\le N\le{last19}$", six),
        ("nineteen-periodic", "Torus", f"$m={w19}$", rf"$n\ge{low}$", seven),
        ("nineteen-free", "Cylinder", f"$m={w19}$", r"$N\ge N_0$", seven),
        ("optimal-threshold", "Cylinder", r"Integer $K_1\ge0$", rf"Fixed integer $K_2\ge{low}$", rf"$\min K_1={threshold}$"),
    ]
    seed_files = ["witnesses/w13.txt", "witnesses/w23.txt"]
    seeds = [source(path).strip().split("/") for path in seed_files]
    seed_rows = []
    for y, pair in enumerate(zip(*seeds, strict=True)):
        values = []
        for width, line in zip((w13, w23), pair):
            h, v = line.split("|")
            assert len(h) == len(v) == int(width) and set(h + v) <= set("012345")
            values.extend([rf"\texttt{{{h}}}", rf"\texttt{{{v}}}"])
        seed_rows.append(tex_row(y, *values))
    assert len(seed_rows) == int(period)
    return {
        "seeds": seed_rows,
        "results": [tex_row(rf"\ref{{{label}}}", *cells) for label, *cells in data],
        "witnesses": [tex_row(*[f"{number:,}" for number in row]) for row in heights],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace the embedded table rows")
    args = parser.parse_args()
    original = PAPER.read_text(encoding="utf-8")
    updated = original
    for name, rows in results_and_checks().items():
        start = f"% BEGIN generated {name}\n"
        end = f"% END generated {name}"
        if updated.count(start) != 1 or updated.count(end) != 1:
            raise ValueError(f"Missing or ambiguous table markers for {name}")
        before, old = updated.split(start)
        _, after = old.split(end)
        updated = before + start + "\n".join(rows) + "\n" + end + after
    if args.write:
        PAPER.write_text(updated, encoding="utf-8")
    elif updated != original:
        raise SystemExit("Embedded tables differ from their source data")
    print("All tables match the input records.")


if __name__ == "__main__":
    main()
