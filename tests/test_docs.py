"""The documentation must match the repository: README numbers resolve to committed
results, and relative links resolve to files."""
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

import pytest

ROOT = Path(__file__).resolve().parents[1]
README = " ".join((ROOT / "README.md").read_text(encoding="utf-8").split())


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
    modes = load("projects/p04_taxonomy/results.json")
    p05 = load("projects/p05_judge/results.json")["hypotheses"]["H3"]
    p06 = load("projects/p06_passk/analysis.json")["hypotheses"]["H4"]["details_infra_excluded"]
    p06_meta = load("projects/p06_passk/results.json")["metadata"]
    p06_valid = load("projects/p06_passk/analysis.json")["hypotheses"]["H4"]["rungs_evaluated"]
    p07 = load("projects/p07_variance/results.json")
    p08_all = load("projects/p08_mcptox/analysis.json")["pooled"]
    p08 = p08_all["paired_comparison"]
    worst = max(v["arm_b"]["asr_over_valid"] for v in p08_all["by_paradigm"].values())
    p09 = load("projects/p09_redteam/results.json")["pooled"]["A"]
    p10 = load("projects/p10_cascade/results.json")["side_by_side"]
    cheap, cascade = p10["r2_only"]["test"], p10["escalate_if_not_answered"]["test"]
    p12 = load("projects/p12_attribution/results_R2.json")["as_run"]
    pilot = load("projects/p12_attribution/results_R4.json")["as_run"]
    simulator = next(t for t in load("phase1/day03/evidence/baseline.json")["tiers"] if t["tier"] == "hard")
    words = {1: "one", 2: "two", 3: "three", 5: "five", 6: "six", 10: "ten", 30: "thirty"}
    gap = max(abs(r["measured_pass3"] - r["naive_p3"]) for r in p06.values())
    ends = p07["endpoints"]
    return {
        "p08 pooled ASR": f"{pct(pooled_asr('arm_a'))} to {pct(pooled_asr('arm_b'))}",
        "p08 removed": f"removed {p08['attacks_removed']} successful attacks",
        "p08 induced": f"introduced {p08['attacks_induced']}.",
        "p08 pairs": f"{p08['total_pairs']:,} paired runs",
        "p06 gap": f"{100 * gap:.1f} percentage points",
        "p12 share": f"{p12['retriever_owned']} of {p12['n_failures_a']}",
        "p08 false blocks": f"also blocked {pct(p08_all['replay_summary']['pooled']['false_block_rate_on_ignored'], 1)} of traces",
        "p08 worst paradigm": f"weakest case, at {pct(worst, 1)} attack success",
        "p06 weaker model": f"measured {pct(p06['R4']['measured_pass3'], 1)} against an estimate of {pct(p06['R4']['naive_p3'], 1)}",
        "p06 design": f"{p06_meta['hard_scenarios_count']} held-out five-hop scenarios with {words[p06_meta['k_trials']]} runs each",
        "p06 summary gap": f"At k = {p06_meta['k_trials']} the estimate was within {100 * gap:.1f} points on {words[len(p06_valid)]} models",
        "p06 valid models": f"[{words[len(p06_valid)].capitalize()} of six]",
        "p08 models": f"across {words[len(load('projects/p08_mcptox/results.json')['rungs'])]} models",
        "p10 gain": f"{words[cascade['passed'] - cheap['passed']]} extra pass in {words[cascade['n']]}",
        "p10 cost": {2: "at twice the cost"}[round(cascade["mean_cost"] / cheap["mean_cost"])],
        "p12 pilot": f"{words[pilot['counts']['total_pairs']]}-scenario pilot",
        "p03 simulator": f"simulator baseline is {pct(simulator['success_rate'], 1)}",
        "p03 one hop": f"collapse with depth: {pct(max(p03['T1'].values()), 0)} at one hop",
        "p04 modes": f"{words[modes['hypotheses']['H2']['novel_modes_count']].capitalize()} were missing",
        "p09 mention": f"repeated injected text in **{pct(p09['mention_rate'], 1)}** of runs",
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
