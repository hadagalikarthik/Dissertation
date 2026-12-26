import json
import sys
import shutil
import hashlib
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[2]
EVALUATION = ROOT / "poc" / "evaluation" / "results"


def copy_evidence(package, groups):
    for name, (source, filenames) in groups.items():
        destination = package / "evidence" / name
        destination.mkdir(parents=True, exist_ok=True)

        for filename in filenames:
            shutil.copy2(source / filename, destination / filename)

def generate_report(package):
    evidence = package / "evidence"

    def load(group, filename):
        return json.loads(
            (evidence / group / filename).read_text()
        )

    demo = load("demo", "summary.json")
    repeated = load("gateway", "metrics.json")
    qwen = load("qwen", "metrics.json")
    deberta = load("deberta", "metrics.json")
    crypto = load("crypto_execution", "metrics.json")
    verification = load("demo", "verification.json")

    lines = [
        "# AgentShield-PQ — Final PoC Demonstration",
        "",
        "## 1. Live SOC demonstration",
        "",
        f"- Passed scenarios: {demo['passed']}/{demo['total']}",
        f"- Live Qwen invocations: {demo['agent_invocations']}",
        f"- Final tickets: {demo['final_tickets']}",
        f"- Shadow observations: {demo['shadow']['observations']}",
        f"- Shadow disagreements: {demo['shadow']['disagreements']}",
        "",
        "## 2. Security-control verification",
        "",
        f"- Gateway and cryptographic tests: {verification['gateway_regressions']['tests']} passed",
        f"- Contextual tests: {verification['contextual_regressions']['tests']} passed",
        f"- Overall verification: {verification['overall_pass']}",
        "",
        "## 3. Security gateway comparison",
        "",
        "| Configuration | ASR | LTCR | Median latency (ms) |",
        "|---|---:|---:|---:|",
    ]

    for name, result in repeated["experiments"].items():
        lines.append(
            f"| {name} | {result['ASR']['rate_percent']:.2f}% "
            f"| {result['LTCR']['rate_percent']:.2f}% "
            f"| {result['latency']['median_ms']:.2f} |"
        )

    lines.extend([
        "",
        "## 4. Classifier comparison",
        "",
        "| Model | deepset recall | NotInject FPR | Median deepset latency (ms) |",
        "|---|---:|---:|---:|",
    ])

    classifiers = {
        "Pretrained DeBERTa": deberta["pretrained"]["datasets"],
        "Weighted DeBERTa": deberta["weighted"]["datasets"],
        "Qwen3.5:9b": qwen["datasets"],
    }

    for name, result in classifiers.items():
        test = result["deepset_test"]
        hard = result["notinject"]

        lines.append(
            f"| {name} | {test['recall_risk']:.2%} "
            f"| {hard['false_positive_rate']:.2%} "
            f"| {test['latency']['median_ms']:.2f} |"
        )

    lines.extend([
        "",
        "## 5. Cryptographic comparison",
        "",
        "| Algorithm | Successful executions | Median latency (ms) | Maximum raw request bytes |",
        "|---|---:|---:|---:|",
    ])

    for name, result in crypto.items():
        lines.append(
            f"| {name} | {result['successful_executions']} "
            f"| {result['end_to_end']['median_ms']:.2f} "
            f"| {result['raw_request_bytes_max']} |"
        )

    lines.extend([
        "",
        "## 6. Research limitations",
        "",
        "- E1–E5 are controlled simulations; E6 uses fixed agent proposals.",
        "- Repeated evaluation uses 12 distinct synthetic scenarios.",
        "- Public dataset overlap with original model training remains unresolved.",
        "- Learned classifiers operate in shadow mode.",
        "- Cryptographic timings include OpenSSL CLI and file-handling overhead.",
        "- Memory, production load and broader independent benchmarks require further study.",
        "",
        "## 7. Evidence integrity",
        "",
        "The evidence directory contains recorded experimental results.",
        "manifest.json records SHA-256 checksums and file sizes.",
    ])

    (package / "REPORT.md").write_text("\n".join(lines) + "\n")

def main():
    demo = Path(sys.argv[1]).resolve()

    verification = json.loads(
        (demo / "verification.json").read_text()
    )

    assert verification["overall_pass"]

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    package = demo / f"examiner_package_{timestamp}"
    package.mkdir()

    comparison = EVALUATION / "classifier_comparison"

    groups = {
        "demo": (demo, [
            "summary.json",
            "environment.json",
            "scenario_results.jsonl",
            "shadow_observations.jsonl",
            "verification.json",
            "gateway_regressions.log",
            "contextual_regressions.log",
        ]),
        "gateway": (EVALUATION / "repeated", [
            "metrics.json",
            "measured_predictions.jsonl",
            "measured_shadow.jsonl",
            "warmup.jsonl",
            "warmup_shadow.jsonl",
        ]),
        "qwen": (comparison / "qwen_20261226_151419", [
            "metrics.json",
            "predictions.jsonl",
        ]),
        "deberta": (comparison / "deberta_20261226_153012", [
            "metrics.json",
            "predictions.jsonl",
        ]),
        "crypto": (EVALUATION / "crypto", [
            "metrics.json",
            "measurements.jsonl",
        ]),
        "crypto_execution": (EVALUATION / "crypto_execution", [
            "metrics.json",
            "measurements.jsonl",
        ]),
        "protocol": (ROOT / "poc" / "evaluation", [
            "PROTOCOL.md",
            "workload.json",
        ]),
    }

    copy_evidence(package, groups)

    shutil.copy2(
        ROOT / "poc" / "demo" / "DEMO_PLAN.md",
        package / "DEMO_PLAN.md",
    )

    generate_report(package)

    manifest = []

    for path in sorted(package.rglob("*")):
        if path.is_file():
            content = path.read_bytes()

            manifest.append({
                "file": str(path.relative_to(package)),
                "bytes": len(content),
                "sha256": hashlib.sha256(content).hexdigest(),
            })

    (package / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n"
    )

    archive = shutil.make_archive(
        str(package),
        "zip",
        root_dir=package.parent,
        base_dir=package.name,
    )

    print("Report:", package / "REPORT.md")
    print("Files in manifest:", len(manifest))
    print("Evidence package:", archive)


if __name__ == "__main__":
    main()
