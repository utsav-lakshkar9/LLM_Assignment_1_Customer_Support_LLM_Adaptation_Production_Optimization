#!/usr/bin/env python3
"""Part C inference benchmarks for Assignment 1B.

Run on one CUDA GPU with the packages in requirements.txt. The script keeps the
target model, tokenizer, prompts, and timing protocol fixed across comparisons.
"""

import argparse
import csv
import gc
import json
import math
import platform
import random
import time
from pathlib import Path

import torch
import transformers
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
)


ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "part_c_results"
PROMPTS_PATH = ROOT / "domain_prompts.json"
PRODUCTION_PROMPTS_PATH = ROOT / "part_c_prompts_10.json"

MODEL_NAME = "Qwen/Qwen2.5-3B-Instruct"
MODEL_REVISION = "aa8e72537993ba99e69dfaafa59ed015b17504d1"
DRAFT_MODEL_NAME = "Qwen/Qwen2.5-0.5B-Instruct"
SEED = 42
MAX_NEW_TOKENS = 150
TEMPERATURES = (0.2, 0.7, 1.2)
STRATEGIES = (
    "greedy",
    "beam",
    "top_k",
    "top_p",
    "temperature_0.2",
    "temperature_0.7",
    "temperature_1.2",
)
STRATEGY_LABELS = {
    "greedy": "Greedy",
    "beam": "Beam Search (4)",
    "top_k": "Top-K (k=50)",
    "top_p": "Top-P (p=0.9)",
    "temperature_0.2": "Temperature 0.2",
    "temperature_0.7": "Temperature 0.7",
    "temperature_1.2": "Temperature 1.2",
}


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stage",
        choices=("decoding", "speculative", "quantization", "all"),
        default="all",
        help="Run one benchmark stage or all stages sequentially.",
    )
    parser.add_argument(
        "--best-strategy",
        choices=STRATEGIES,
        default="greedy",
        help="Strategy selected from Part C1 for the C2/C3 benchmarks.",
    )
    parser.add_argument(
        "--hourly-rate",
        type=float,
        default=12.0,
        help="Assumed INR/hour. Assignment reference rates: T4=3.50, A100=12.00.",
    )
    parser.add_argument(
        "--draft-model",
        default=DRAFT_MODEL_NAME,
        help="Smaller assistant model for speculative decoding.",
    )
    parser.add_argument(
        "--allow-download",
        action="store_true",
        help="Allow Hugging Face downloads; by default use cached model files only.",
    )
    return parser.parse_args()


def require_cuda():
    if not torch.cuda.is_available():
        raise RuntimeError(
            "Part C quantization/speculative benchmarks require CUDA and an NVIDIA GPU. "
            "Run this on the CUDA lab instance, not Apple MPS."
        )
    return torch.device("cuda:0")


def load_prompts(path, expected_count):
    prompts = json.loads(path.read_text(encoding="utf-8"))
    if len(prompts) != expected_count:
        raise ValueError(f"{path.name} must contain exactly {expected_count} prompts.")
    return prompts


def load_tokenizer(local_files_only):
    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME,
        revision=MODEL_REVISION,
        local_files_only=local_files_only,
    )
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    return tokenizer


def load_target(local_files_only, quantized=False):
    common = {
        "revision": MODEL_REVISION,
        "device_map": {"": 0},
        "attn_implementation": "sdpa",
        "local_files_only": local_files_only,
        "use_kernels": False,
    }
    if quantized:
        quant_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
        )
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME,
            quantization_config=quant_config,
            dtype=torch.bfloat16,
            **common,
        )
    else:
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME,
            dtype=torch.bfloat16,
            **common,
        )
    return model.eval()


def load_draft(model_name, local_files_only):
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        dtype=torch.bfloat16,
        device_map={"": 0},
        attn_implementation="sdpa",
        local_files_only=local_files_only,
        use_kernels=False,
    )
    return model.eval()


def format_prompt(tokenizer, prompt):
    text = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}],
        tokenize=False,
        add_generation_prompt=True,
    )
    # Mirror Part A/B: no system message, even if a template supplies one.
    if text.startswith("<|im_start|>system\n"):
        end = text.find("<|im_end|>")
        if end < 0:
            raise ValueError("Unexpected system message in the tokenizer chat template.")
        text = text[end + len("<|im_end|>"):].lstrip("\n")
    if "<|im_start|>system" in text:
        raise ValueError("Unexpected system message in formatted prompt.")
    return text


def generation_options(strategy):
    common = {"max_new_tokens": MAX_NEW_TOKENS, "use_cache": True}
    if strategy == "greedy":
        return {**common, "do_sample": False, "num_beams": 1}
    if strategy == "beam":
        return {
            **common,
            "do_sample": False,
            "num_beams": 4,
            "early_stopping": True,
        }
    if strategy == "top_k":
        return {
            **common,
            "do_sample": True,
            "temperature": 1.0,
            "top_k": 50,
            "top_p": 1.0,
        }
    if strategy == "top_p":
        return {
            **common,
            "do_sample": True,
            "temperature": 1.0,
            "top_k": 0,
            "top_p": 0.9,
        }
    if strategy.startswith("temperature_"):
        temperature = float(strategy.split("_", 1)[1])
        return {
            **common,
            "do_sample": True,
            "temperature": temperature,
            "top_k": 0,
            "top_p": 1.0,
        }
    raise ValueError(f"Unknown decoding strategy: {strategy}")


def sync():
    torch.cuda.synchronize()


def seeded(seed):
    random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def generate_one(model, tokenizer, prompt, strategy, assistant_model=None, seed=SEED):
    if assistant_model is not None and strategy == "beam":
        raise ValueError(
            "Transformers assisted/speculative generation does not support beam search. "
            "Choose a greedy or sampling strategy for C2/C3."
        )
    formatted = format_prompt(tokenizer, prompt)
    inputs = tokenizer(
        formatted,
        return_tensors="pt",
        add_special_tokens=False,
    ).to(torch.device("cuda:0"))
    input_tokens = inputs["input_ids"].shape[1]
    options = generation_options(strategy)
    options["pad_token_id"] = tokenizer.pad_token_id
    if model.generation_config.eos_token_id is not None:
        options["eos_token_id"] = model.generation_config.eos_token_id
    if assistant_model is not None:
        options["assistant_model"] = assistant_model

    seeded(seed)
    sync()
    started = time.perf_counter()
    with torch.inference_mode():
        output = model.generate(**inputs, **options)
    sync()
    elapsed = time.perf_counter() - started

    generated = output[0, input_tokens:]
    token_count = int(generated.numel())
    text = tokenizer.decode(generated, skip_special_tokens=True).strip()
    return {
        "response": text,
        "generated_tokens": token_count,
        "latency_seconds": elapsed,
        "tokens_per_second": token_count / elapsed if elapsed else 0.0,
    }


def warm_up(model, tokenizer, assistant_model=None):
    generate_one(
        model,
        tokenizer,
        "Say hello briefly.",
        "greedy",
        assistant_model=assistant_model,
        seed=SEED,
    )
    sync()


def reset_peak_memory():
    torch.cuda.reset_peak_memory_stats()


def peak_memory_gb():
    return torch.cuda.max_memory_allocated() / 1e9


def run_decoding(model, tokenizer, prompts):
    warm_up(model, tokenizer)
    rows = []
    for strategy in STRATEGIES:
        for prompt in prompts:
            result = generate_one(
                model,
                tokenizer,
                prompt["prompt"],
                strategy,
                seed=SEED,
            )
            rows.append({
                "prompt_id": prompt["prompt_id"],
                "category": prompt["category"],
                "prompt": prompt["prompt"],
                "strategy": strategy,
                "strategy_label": STRATEGY_LABELS[strategy],
                **result,
            })
            print(
                f"{strategy:17s} P{prompt['prompt_id']}: "
                f"{result['tokens_per_second']:.2f} tok/s, "
                f"{result['latency_seconds']:.2f}s"
            )
    write_jsonl(OUTPUT_DIR / "decoding_results.jsonl", rows)
    write_csv(OUTPUT_DIR / "decoding_results.csv", rows)
    return rows


def run_speculative(model, tokenizer, draft, prompts, strategy, stage_name):
    rows = []
    for prompt in prompts:
        plain = generate_one(model, tokenizer, prompt["prompt"], strategy, seed=SEED)
        speculative = generate_one(
            model,
            tokenizer,
            prompt["prompt"],
            strategy,
            assistant_model=draft,
            seed=SEED,
        )
        rows.append({
            "stage": stage_name,
            "prompt_id": prompt["prompt_id"],
            "category": prompt["category"],
            "prompt": prompt["prompt"],
            "strategy": strategy,
            "plain_response": plain["response"],
            "speculative_response": speculative["response"],
            "responses_identical": plain["response"] == speculative["response"],
            "plain_generated_tokens": plain["generated_tokens"],
            "speculative_generated_tokens": speculative["generated_tokens"],
            "plain_latency_seconds": plain["latency_seconds"],
            "speculative_latency_seconds": speculative["latency_seconds"],
            "plain_tokens_per_second": plain["tokens_per_second"],
            "speculative_tokens_per_second": speculative["tokens_per_second"],
            "throughput_change_percent": percent_change(
                speculative["tokens_per_second"], plain["tokens_per_second"]
            ),
            "latency_change_percent": percent_change(
                speculative["latency_seconds"], plain["latency_seconds"]
            ),
        })
        print(
            f"{stage_name} P{prompt['prompt_id']}: "
            f"{plain['tokens_per_second']:.2f} -> "
            f"{speculative['tokens_per_second']:.2f} tok/s; "
            f"text identical={rows[-1]['responses_identical']}"
        )
    return rows


def run_quantization(tokenizer, prompts, strategy, local_files_only, draft_name):
    configurations = []

    model = load_target(local_files_only, quantized=False)
    warm_up(model, tokenizer)
    reset_peak_memory()
    bf16_rows = run_single_config(model, tokenizer, prompts, strategy, "bf16")
    configurations.append(summarize_config("bfloat16", bf16_rows, peak_memory_gb()))
    del model
    gc.collect()
    torch.cuda.empty_cache()

    model = load_target(local_files_only, quantized=True)
    warm_up(model, tokenizer)
    reset_peak_memory()
    nf4_rows = run_single_config(model, tokenizer, prompts, strategy, "nf4")
    configurations.append(summarize_config("4-bit NF4", nf4_rows, peak_memory_gb()))

    draft = load_draft(draft_name, local_files_only)
    warm_up(model, tokenizer, draft)
    reset_peak_memory()
    nf4_spec_rows = run_single_config(
        model,
        tokenizer,
        prompts,
        strategy,
        "nf4_speculative",
        assistant_model=draft,
    )
    configurations.append(
        summarize_config("4-bit NF4 + speculative", nf4_spec_rows, peak_memory_gb())
    )

    all_rows = bf16_rows + nf4_rows + nf4_spec_rows
    write_jsonl(OUTPUT_DIR / "quantization_results.jsonl", all_rows)
    write_csv(OUTPUT_DIR / "quantization_results.csv", all_rows)
    return configurations


def run_single_config(model, tokenizer, prompts, strategy, label, assistant_model=None):
    rows = []
    for prompt in prompts:
        result = generate_one(
            model,
            tokenizer,
            prompt["prompt"],
            strategy,
            assistant_model=assistant_model,
            seed=SEED,
        )
        rows.append({
            "configuration": label,
            "prompt_id": prompt["prompt_id"],
            "category": prompt["category"],
            "prompt": prompt["prompt"],
            "strategy": strategy,
            **result,
        })
        print(
            f"{label:20s} P{prompt['prompt_id']}: "
            f"{result['tokens_per_second']:.2f} tok/s, "
            f"{result['latency_seconds']:.2f}s"
        )
    return rows


def summarize_config(name, rows, memory_gb):
    total_tokens = sum(row["generated_tokens"] for row in rows)
    total_seconds = sum(row["latency_seconds"] for row in rows)
    throughput = total_tokens / total_seconds if total_seconds else 0.0
    return {
        "configuration": name,
        "peak_vram_gb": memory_gb,
        "total_generated_tokens": total_tokens,
        "total_generation_seconds": total_seconds,
        "throughput_tokens_per_second": throughput,
    }


def add_cost(configurations, hourly_rate):
    for row in configurations:
        throughput = row["throughput_tokens_per_second"]
        row["hourly_rate_inr"] = hourly_rate
        row["cost_per_1m_tokens_inr"] = (
            (1_000_000 / throughput) / 3600 * hourly_rate
            if throughput > 0 else math.inf
        )
    return configurations


def percent_change(new, old):
    if old == 0:
        return 0.0
    return (new - old) / old * 100


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_cost_summary(configurations):
    path = OUTPUT_DIR / "cost_summary.csv"
    write_csv(path, configurations)
    lines = [
        "# Part C3 — Production Cost Summary",
        "",
        "Cost = (1,000,000 / aggregate generated tokens per second) / 3,600 "
        "* assumed hourly GPU rate.",
        "",
        "| Configuration | Peak VRAM (GB) | Throughput (tok/s) | Cost / 1M tokens (INR) |",
        "|---|---:|---:|---:|",
    ]
    for row in configurations:
        lines.append(
            f"| {row['configuration']} | {row['peak_vram_gb']:.2f} | "
            f"{row['throughput_tokens_per_second']:.2f} | "
            f"{row['cost_per_1m_tokens_inr']:.2f} |"
        )
    lines.extend([
        "",
        "The hourly rate is an assignment reference assumption, not a claim about "
        "the actual RTX PRO 6000 lab billing rate.",
    ])
    (OUTPUT_DIR / "cost_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    args = parse_args()
    if args.hourly_rate <= 0:
        raise ValueError("--hourly-rate must be positive.")
    if args.best_strategy == "beam" and args.stage in (
        "speculative", "quantization", "all"
    ):
        raise ValueError(
            "Beam search cannot be combined with Transformers assisted generation. "
            "Run C1 separately, then select a greedy or sampling strategy for C2/C3."
        )
    require_cuda()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    local_files_only = not args.allow_download
    tokenizer = load_tokenizer(local_files_only)
    three_prompts = load_prompts(PROMPTS_PATH, 3)
    ten_prompts = load_prompts(PRODUCTION_PROMPTS_PATH, 10)
    metadata = {
        "stage": args.stage,
        "target_model": MODEL_NAME,
        "target_model_revision": MODEL_REVISION,
        "draft_model": args.draft_model,
        "best_strategy_for_c2_c3": args.best_strategy,
        "max_new_tokens": MAX_NEW_TOKENS,
        "temperature_values": list(TEMPERATURES),
        "sampling_seed": SEED,
        "gpu": torch.cuda.get_device_name(0),
        "gpu_total_memory_gb": round(
            torch.cuda.get_device_properties(0).total_memory / 1e9, 2
        ),
        "pytorch_version": torch.__version__,
        "transformers_version": transformers.__version__,
        "python_version": platform.python_version(),
        "hourly_rate_inr_assumption": args.hourly_rate,
        "prompts": {
            "decoding_and_speculative": str(PROMPTS_PATH.name),
            "quantization": str(PRODUCTION_PROMPTS_PATH.name),
        },
    }
    (OUTPUT_DIR / "run_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )

    if args.stage in ("decoding", "all"):
        print("\n=== C1: Decoding strategies (3 prompts, max_new_tokens=150) ===")
        model = load_target(local_files_only, quantized=False)
        run_decoding(model, tokenizer, three_prompts)
        del model
        gc.collect()
        torch.cuda.empty_cache()

    if args.stage in ("speculative", "all"):
        print("\n=== C2: Speculative decoding (3 prompts) ===")
        model = load_target(local_files_only, quantized=False)
        draft = load_draft(args.draft_model, local_files_only)
        warm_up(model, tokenizer, draft)
        reset_peak_memory()
        rows = run_speculative(
            model, tokenizer, draft, three_prompts, args.best_strategy, "bf16"
        )
        write_jsonl(OUTPUT_DIR / "speculative_results.jsonl", rows)
        write_csv(OUTPUT_DIR / "speculative_results.csv", rows)
        print(f"Peak combined BF16 target+draft VRAM: {peak_memory_gb():.2f} GB")
        del model, draft
        gc.collect()
        torch.cuda.empty_cache()

    if args.stage in ("quantization", "all"):
        print("\n=== C3: 10-prompt quantization and cost benchmark ===")
        print(
            f"Using best strategy '{args.best_strategy}' and assumed rate "
            f"₹{args.hourly_rate:.2f}/hour."
        )
        configurations = run_quantization(
            tokenizer,
            ten_prompts,
            args.best_strategy,
            local_files_only,
            args.draft_model,
        )
        configurations = add_cost(configurations, args.hourly_rate)
        write_cost_summary(configurations)
        print(json.dumps(configurations, indent=2))


if __name__ == "__main__":
    main()
