"""Offline fictional experiment. Every role has a plausible title and a different decision."""

from copy import deepcopy
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
from assessment import freeze
from review_pool import review


def sample():
    original = json.loads((ROOT / "examples/assessment.json").read_text(encoding="utf-8"))
    roles = []
    hits = []
    labels = []
    for i, (name, history, label) in enumerate((
        ("Visits Coordinator", "tracked", "positive"),
        ("School Events Host", "new", "positive"),
        ("School Concert Organist", "tracked", "control"),
        ("School Visits Coordinator", "new", "unknown"),
    )):
        item = deepcopy(original)
        url = f"https://jobs.example.org/museum/{i}"
        item["employer"].update(url=url, role=name, key=f"opening-{i}")
        item.update(history=history)
        needs = item["employer"]["requirements"]
        if i < 2:
            # These venues supply their own first aider.
            needs.pop(3)
            item["matches"].pop(3)
        if i == 2:
            needs[1].update(need="Play the organ in live performances", basis="Duties. Accompany the choir")
            item["matches"][1].update(match="missing", evidence=[], why="No instrumental work shown.")
        item["sha256"] = freeze(item["employer"])
        roles.append(item)
        hits.append(dict(url=url, employer_url=url, source="employer"))
        labels.append(dict(id=f"ref-{i}", label=label, url=url))
    mirror = dict(url="https://board.example.org/schools/8", aliases=[hits[1]["url"]])
    trace = dict(queries=[
        dict(id="a", lens="activity", query="group visits", hits=hits),
        dict(id="b", lens="sector", query="school events", hits=[mirror]),
        dict(id="c", lens="sector", query="community festivals", hits=[]),
    ])
    labels.append(dict(id="miss", label="positive", url="https://jobs.example.org/museum/9"))
    return trace, roles, dict(roles=labels)


if __name__ == "__main__":
    print(json.dumps(review(*sample()), indent=2))
