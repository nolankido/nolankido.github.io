#!/usr/bin/env python3
"""Check quote coverage in the pinned Holmes benchmark without any model calls."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

EXPECTED = {
    "injections": "89698363909588430700f46ab248efb349b8a803eb750e143550a5b09c4988a4",
    "report": "3a25d17d41ded0c1773dd8fe85fed6682e3c82f8ea80ccf28ed0b89908c39733",
}


def load_pinned(path, kind):
    data = path.read_bytes()
    if sha256(data).hexdigest() != EXPECTED[kind]:
        raise ValueError(f"{path}: expected the pinned Holmes benchmark {kind} file")
    return json.loads(data)


def coverage(plants, findings):
    quotes_by_chapter = {}
    for finding in findings:
        for claim in finding["candidate"]["claims"]:
            source = claim["provenance"]
            chapter = source["book"], source["chapter_index"]
            quote = " ".join(source["quote"].split())
            quotes_by_chapter.setdefault(chapter, set()).add((quote, finding["verdict"]))

    rows = []
    for plant in plants:
        chapter = plant["book"], plant["chapter_index"]
        sentence = " ".join(plant["sentence"].split())
        full, partial = set(), set()
        for quote, verdict in quotes_by_chapter.get(chapter, ()):
            if sentence in quote:
                full.add(verdict)
            elif len(quote.split()) >= 6 and quote in sentence:
                partial.add(verdict)
        rows.append({
            "subject": plant["subject"],
            "predicate": plant["predicate"],
            "book": plant["book"],
            "chapter_index": plant["chapter_index"],
            "full_sentence_verdicts": sorted(full),
            "fragment_verdicts": sorted(partial),
        })
    return {
        "planted_sentences": len(plants),
        "saved_candidate_findings": len(findings),
        "full_sentence": sum(bool(row["full_sentence_verdicts"]) for row in rows),
        "full_or_fragment": sum(
            bool(row["full_sentence_verdicts"] or row["fragment_verdicts"]) for row in rows
        ),
        "full_sentence_in_contradiction": sum(
            "contradiction" in row["full_sentence_verdicts"] for row in rows
        ),
        "full_or_fragment_in_contradiction": sum(
            "contradiction" in row["full_sentence_verdicts"] + row["fragment_verdicts"]
            for row in rows
        ),
        "rows": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("injections", type=Path, help="pinned injections.json")
    parser.add_argument("report", type=Path, help="pinned report.json from the mutated series")
    args = parser.parse_args()
    try:
        plants = load_pinned(args.injections, "injections")
        report = load_pinned(args.report, "report")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(coverage(plants, report["findings"]), indent=2))


if __name__ == "__main__":
    main()
