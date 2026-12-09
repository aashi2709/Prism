from pathlib import Path
from transformers import AutoTokenizer
import csv
import hashlib
import json
import statistics

ROOT = Path("research/e2_persona_policy")
PROMPT_DIR = ROOT / "dry_run_prompts_v1"
TOKENIZER_DIR = ROOT / "tokenizer_qwen3_8b"
ENV_DIR = ROOT / "environment"

NUM_CTX = 8192
NUM_PREDICT = 1024
THINKING = False

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def file_hash(path):
    return sha256(path.read_bytes())

tokenizer = AutoTokenizer.from_pretrained(
    str(TOKENIZER_DIR),
    local_files_only=True,
    use_fast=True,
)

if not tokenizer.is_fast:
    raise RuntimeError("Expected fast tokenizer; audit stopped.")

manifest_path = PROMPT_DIR / "prompt_manifest.csv"
with manifest_path.open(encoding="utf-8", newline="") as f:
    manifest = list(csv.DictReader(f))

if len(manifest) != 44:
    raise RuntimeError(f"Expected 44 prompts, found {len(manifest)}")

results = []

for row in manifest:
    prompt_path = PROMPT_DIR / row["prompt_file"]
    prompt = prompt_path.read_text(encoding="utf-8")

    actual_prompt_hash = file_hash(prompt_path)
    if actual_prompt_hash != row["prompt_sha256"]:
        raise RuntimeError(
            f"Prompt hash mismatch: {row['prompt_file']}"
        )

    # Exact message structure derived from the installed Ollama Modelfile.
    # Thinking is explicitly disabled using /no_think.
    rendered = (
        "<|im_start|>user\n"
        + prompt
        + " /no_think"
        + "<|im_end|>"
        + "<|im_start|>assistant\n"
        + "<think>\n\n</think>\n\n"
    )

    token_ids = tokenizer.encode(
        rendered,
        add_special_tokens=False,
    )

    results.append({
        "query_id": row["query_id"],
        "condition": row["condition"],
        "prompt_file": row["prompt_file"],
        "raw_prompt_tokens": len(
            tokenizer.encode(prompt, add_special_tokens=False)
        ),
        "rendered_input_tokens": len(token_ids),
        "prompt_sha256": actual_prompt_hash,
        "rendered_input_sha256": sha256(rendered.encode("utf-8")),
        "context_limit": NUM_CTX,
        "output_reserve": NUM_PREDICT,
        "remaining_after_output_reserve": (
            NUM_CTX - NUM_PREDICT - len(token_ids)
        ),
    })

counts = [r["rendered_input_tokens"] for r in results]
max_row = max(results, key=lambda r: r["rendered_input_tokens"])
min_row = min(results, key=lambda r: r["rendered_input_tokens"])

out_csv = ROOT / "rendered_token_audit.csv"
with out_csv.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
    writer.writeheader()
    writer.writerows(results)

tokenizer_files = {}
for name in [
    "tokenizer.json",
    "tokenizer_config.json",
    "vocab.json",
    "merges.txt",
]:
    path = TOKENIZER_DIR / name
    tokenizer_files[name] = file_hash(path)

modelfile = ENV_DIR / "ollama_modelfile_qwen3_8b.txt"

summary = {
    "status": "DRY_RUN_ONLY",
    "generation_performed": False,
    "ollama_endpoint_called": False,
    "model": "qwen3:8b",
    "tokenizer_repository": "Qwen/Qwen3-8B",
    "tokenizer_revision": "b968826d9c46dd6066d109eabc6255188de91218",
    "tokenizer_class": type(tokenizer).__name__,
    "tokenizer_is_fast": tokenizer.is_fast,
    "tokenizer_vocab_size": tokenizer.vocab_size,
    "tokenizer_files_sha256": tokenizer_files,
    "ollama_modelfile_sha256": file_hash(modelfile),
    "thinking": "disabled",
    "rendering": (
        "Ollama user message + /no_think + assistant prefix "
        "+ empty thinking block"
    ),
    "num_ctx_proposed": NUM_CTX,
    "num_predict_proposed": NUM_PREDICT,
    "prompt_count": len(results),
    "minimum_rendered_tokens": min(counts),
    "maximum_rendered_tokens": max(counts),
    "mean_rendered_tokens": round(statistics.mean(counts), 2),
    "maximum_prompt": max_row["prompt_file"],
    "minimum_prompt": min_row["prompt_file"],
    "input_budget_after_output_reserve": NUM_CTX - NUM_PREDICT,
    "minimum_remaining_context": min(
        r["remaining_after_output_reserve"] for r in results
    ),
    "all_prompts_fit_proposed_budget": all(
        r["rendered_input_tokens"] + NUM_PREDICT <= NUM_CTX
        for r in results
    ),
}

out_json = ROOT / "rendered_token_audit_summary.json"
out_json.write_text(
    json.dumps(summary, indent=2) + "\n",
    encoding="utf-8",
)

print("E2 RENDERED TOKEN AUDIT: PASS")
print("Prompts measured:", len(results))
print("Tokenizer:", type(tokenizer).__name__)
print("Fast tokenizer:", tokenizer.is_fast)
print("Minimum rendered tokens:", min(counts), min_row["prompt_file"])
print("Maximum rendered tokens:", max(counts), max_row["prompt_file"])
print("Mean rendered tokens:", round(statistics.mean(counts), 2))
print("Proposed context:", NUM_CTX)
print("Proposed output reserve:", NUM_PREDICT)
print("All prompts fit proposed budget:", summary["all_prompts_fit_proposed_budget"])
print("CSV:", out_csv)
print("Summary:", out_json)
print("Generation performed: NO")
