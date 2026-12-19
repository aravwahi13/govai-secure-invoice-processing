"""Dry-run a policy against a score without starting the web application."""

import argparse

from governance.policy_engine import load_policy


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect GovAI policy thresholds")
    parser.add_argument("--score", type=int, required=True)
    args = parser.parse_args()
    policy = load_policy()
    if args.score >= policy["reject"]:
        outcome = "REJECT"
    elif args.score >= policy["human_review"]:
        outcome = "HUMAN_REVIEW"
    else:
        outcome = "AUTO_APPROVE"
    print(f"score={args.score} decision={outcome} thresholds={policy}")


if __name__ == "__main__":
    main()
