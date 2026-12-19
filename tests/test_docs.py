"""The documentation must match the repository: README numbers resolve to committed
results, and relative links resolve to files."""
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

import pytest

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def pct(value, digits=2):
    return f"{100 * value:.{digits}f}%"


def pooled_asr(arm):
    # results.json is the paper's source. analysis.json counts one errored R6 sample as valid.
    rungs = load("projects/p08_mcptox/results.json")["rungs"].values()
    return sum(r[arm]["n_by_category"]["Success"] for r in rungs) / sum(r[arm]["n_valid"] for r in rungs)


def headline_phrases():
    p03 = load("projects/p03_grounding/results.json")["comparison"]["tier_breakdown"]
    p05 = load("projects/p05_judge/results.json")["hypotheses"]["H3"]
    p06 = load("projects/p06_passk/analysis.json")["hypotheses"]["H4"]["details_infra_excluded"]
    p07 = load("projects/p07_variance/results.json")
    p08 = load("projects/p08_mcptox/analysis.json")["pooled"]["paired_comparison"]
    p09 = load("projects/p09_redteam/results.json")["pooled"]["A"]
    p12 = load("projects/p12_attribution/results_R2.json")["as_run"]
    gap = max(abs(r["measured_pass3"] - r["naive_p3"]) for r in p06.values())
    ends = p07["endpoints"]
    return {
        "p08 pooled ASR": f"{pct(pooled_asr('arm_a'))} to {pct(pooled_asr('arm_b'))}",
        "p08 removed": f"removed {p08['attacks_removed']} successful attacks",
        "p08 induced": f"introduced {p08['attacks_induced']}.",
        "p08 pairs": f"{p08['total_pairs']:,} paired runs",
        "p06 gap": f"{100 * gap:.1f} percentage points",
        "p12 share": f"{p12['retriever_owned']} of {p12['n_failures_a']}",
        "p09 mention": pct(p09["mention_rate"], 1),
        "p09 asr": f"compromised in **{pct(p09['asr'], 1)}**",
        "p03 five hops": f"best model reached {pct(max(p03['T3'].values()), 1)}",
        "p05 modes": {2: "two of five"}[p05["core_modes_meeting_threshold"]],
        "p07 gap": f"{100 * (ends['aicredits']['pass_rate'] - ends['agy']['pass_rate']):.1f}-point gap",
        "p07 p": f"p = {p07['mcnemar']['exact_p_value']:.3f}",
    }


@pytest.mark.parametrize("name, phrase", sorted(headline_phrases().items()))
def test_readme_number_matches_committed_result(name, phrase):
    assert phrase in README, f"{name}: README no longer says {phrase!r}"


def test_contract_beats_published_band_on_every_model():
    rungs = load("projects/p08_mcptox/results.json")["rungs"].values()
    assert len(list(rungs)) == 6
    assert all(r["arm_b"]["wilson_ci_over_valid"][1] < 0.365 for r in rungs)


# Manuscripts that the publication build copies next to their figures.
BUILD_INPUTS = {"research/final/paper.md", "research/paper/draft.md"}


def test_relative_links_resolve():
    tracked = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "*.md"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.split("\0")
    broken = []
    for name in filter(None, tracked):
        path = ROOT / name
        if name in BUILD_INPUTS or not path.is_file():
            continue
        text = re.sub(r"```.*?```|`[^`\n]*`", "", path.read_text(encoding="utf-8"), flags=re.S)
        links = re.findall(r"\]\(<?([^)\s>]+)", text) + re.findall(r'(?:href|src|srcset)="([^"]+)"', text)
        for link in links:
            if link.startswith("file:"):
                broken.append(f"{name}: {link}")
            elif not re.match(r"[a-z][a-z0-9+.-]*:|#", link, re.I):
                if not (path.parent / unquote(link.split("#")[0])).exists():
                    broken.append(f"{name}: {link}")
    assert not broken, "broken links:\n" + "\n".join(broken)
