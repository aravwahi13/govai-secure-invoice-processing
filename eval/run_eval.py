import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agents.graph import run_pipeline
samples = sorted((ROOT / "data" / "samples").glob("*.txt"))
states = [run_pipeline(path.stem, path.read_text(), "evaluation") for path in samples]
decisions = [state["decision"].decision.value for state in states]
completed = len(decisions)
summary = {decision: decisions.count(decision) for decision in sorted(set(decisions))}
(ROOT / "eval" / "results.md").write_text(
    "# Evaluation results\n\n"
    f"The offline pipeline completed **{completed}/{len(samples)}** supplied fixtures.\n\n"
    "| Decision | Count |\n|---|---:|\n"
    + "".join(f"| {decision} | {count} |\n" for decision, count in summary.items())
    + "\nThis is a deterministic smoke evaluation. It does not report model accuracy because the active provider is a fixture parser, not a trained or external LLM. A labelled 60+ PDF comparative corpus remains a Milestone 4 finishing task.\n"
)
print(f"Processed {completed}/{len(samples)} samples: {summary}")
