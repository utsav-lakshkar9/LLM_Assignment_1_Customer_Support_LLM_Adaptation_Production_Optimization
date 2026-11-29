
from pathlib import Path
import os
import json
import csv
import time
import platform

# Allow CPU fallback for unsupported MPS operators
os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")

import torch
import transformers
from transformers import AutoTokenizer, AutoModelForCausalLM
from transformers import GenerationConfig


MODEL_NAME = "Qwen/Qwen2.5-3B-Instruct"
MODEL_DTYPE = torch.bfloat16
MAX_NEW_TOKENS = 512

BASE_PATH = Path(__file__).resolve().parent
OUTPUT_PATH = (
    BASE_PATH
    / "baseline_results"
    / f"max_tokens_{MAX_NEW_TOKENS}"
)
PROMPTS_PATH = BASE_PATH / "domain_prompts.json"
MODEL_REVISION = "aa8e72537993ba99e69dfaafa59ed015b17504d1"
LOCAL_FILES_ONLY = True

def select_device():
    if torch.cuda.is_available():
        device = torch.device("cuda")

    elif torch.backends.mps.is_available():
        device = torch.device("mps")

    else:
        device = torch.device("cpu")

    return device


def validate_precision(device):
    # Verify basic BF16 compatibility before loading the model
    try:
        test_tensor = torch.ones(
            (2, 2),
            dtype=MODEL_DTYPE,
            device=device
        )

        result = test_tensor @ test_tensor

        if device.type == "mps":
            torch.mps.synchronize()

        elif device.type == "cuda":
            torch.cuda.synchronize()

        del test_tensor, result

    except (RuntimeError, TypeError) as error:
        raise RuntimeError(
            f"BF16 is not supported correctly on {device}. "
            "Use a compatible PyTorch/macOS version or GPU."
        ) from error


def load_model(device):
    print("Loading Model:", MODEL_NAME)

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME,
        revision=MODEL_REVISION,
        local_files_only=LOCAL_FILES_ONLY
    )

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        revision=MODEL_REVISION,
        dtype=MODEL_DTYPE,
        low_cpu_mem_usage=True,
        attn_implementation="eager",
        local_files_only=LOCAL_FILES_ONLY
    )

    model = model.to(device)
    model.eval()

    print("Model Loaded Successfully.")

    return model, tokenizer


def generate_architecture_report(model, tokenizer, device):
    config = model.config

    total_parameters = sum(
        parameter.numel()
        for parameter in model.parameters()
    )

    parameter_memory = sum(
        parameter.numel() * parameter.element_size()
        for parameter in model.parameters()
    )

    architecture = {
        "model_name": MODEL_NAME,
        "model_revision": MODEL_REVISION,
        "architecture": config.architectures,
        "model_type": config.model_type,
        "total_parameters": total_parameters,
        "parameters_in_billions": round(
            total_parameters / 1e9, 3
        ),
        "decoder_layers": config.num_hidden_layers,
        "hidden_size": config.hidden_size,
        "intermediate_size": config.intermediate_size,
        "attention_heads": config.num_attention_heads,
        "key_value_heads": config.num_key_value_heads,
        "vocabulary_size": config.vocab_size,
        "tokenizer_vocabulary_size": tokenizer.vocab_size,
        "tokenizer_total_tokens": len(tokenizer),
        "maximum_position_embeddings":
            config.max_position_embeddings,
        "attention_implementation": getattr(
            config, "_attn_implementation", None
        ),
        "activation_function": config.hidden_act,
        "precision": str(next(model.parameters()).dtype),
        "parameter_memory_gb": round(
            parameter_memory / 1e9, 3
        ),
        "parameter_memory_gib": round(
            parameter_memory / (1024 ** 3), 3
        ),
        "quantized": bool(
            getattr(model, "is_quantized", False)
        ),
        "device": str(device),
        "platform": platform.platform(),
        "processor": platform.machine(),
        "pytorch_version": torch.__version__,
        "transformers_version": transformers.__version__,
        "decoding_strategy": "Greedy Decoding",
        "max_new_tokens": MAX_NEW_TOKENS,
        "system_prompt": None,
        "fine_tuned": False,
        "python_version": platform.python_version()
    }

    report_path = OUTPUT_PATH / "model_architecture.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(
            architecture,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("Architecture Report:", report_path.name)

    return architecture


def load_prompts():
    with open(PROMPTS_PATH, "r", encoding="utf-8") as file:
        prompts = json.load(file)

    if not isinstance(prompts, list) or len(prompts) != 3:
        raise ValueError(
            "Exactly three baseline prompts are required."
        )

    return prompts


def create_prompt(prompt, tokenizer):
    # User prompt only; no system prompt or corpus context
    messages = [
        {
            "role": "user",
            "content": prompt
        }
    ]

    formatted_prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    # Some chat templates inject a default system prompt.
    # Explicitly remove it to meet the baseline requirement.
    if formatted_prompt.startswith("<|im_start|>system\n"):
        system_end = formatted_prompt.find("<|im_end|>")

        if system_end == -1:
            raise ValueError(
                "Unexpected system prompt formatting."
            )

        formatted_prompt = formatted_prompt[
            system_end + len("<|im_end|>"):
        ].lstrip("\n")

    if "<|im_start|>system" in formatted_prompt:
        raise ValueError(
            "System prompt detected in baseline input."
        )

    return formatted_prompt


def synchronize_device(device):
    if device.type == "mps":
        torch.mps.synchronize()

    elif device.type == "cuda":
        torch.cuda.synchronize()


def generate_response(prompt, model, tokenizer, device):
    formatted_prompt = create_prompt(
        prompt,
        tokenizer
    )

    inputs = tokenizer(
        formatted_prompt,
        return_tensors="pt",
        add_special_tokens=False
    ).to(device)

    input_tokens = inputs["input_ids"].shape[1]

    # Explicit configuration avoids inherited sampling settings
    generation_config = GenerationConfig(
        max_new_tokens=MAX_NEW_TOKENS,
        do_sample=False,
        num_beams=1,
        temperature=None,
        top_p=None,
        top_k=None,
        use_cache=True,
        eos_token_id=model.generation_config.eos_token_id,
        pad_token_id=(
            tokenizer.pad_token_id
            if tokenizer.pad_token_id is not None
            else tokenizer.eos_token_id
        )
    )   

    synchronize_device(device)

    start_time = time.perf_counter()

    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            generation_config=generation_config
        )

    synchronize_device(device)

    end_time = time.perf_counter()

    # Extract only newly generated tokens
    generated_ids = outputs[0][input_tokens:]

    generated_tokens = len(generated_ids)

    response = tokenizer.decode(
        generated_ids.cpu(),
        skip_special_tokens=True
    ).strip()

    inference_time = end_time - start_time

    tokens_per_second = (
        generated_tokens / inference_time
        if inference_time > 0 else 0
    )

    eos_ids = generation_config.eos_token_id

    if isinstance(eos_ids, int):
        eos_ids = [eos_ids]

    ended_with_eos = (
        generated_tokens > 0
        and int(generated_ids[-1].item()) in (eos_ids or [])
    )

    if ended_with_eos:
        stop_reason = "EOS"
    elif generated_tokens >= MAX_NEW_TOKENS:
        stop_reason = "Token Limit"
    else:
        stop_reason = "Other"

    return {
        "formatted_prompt": formatted_prompt,
        "response": response,
        "input_tokens": input_tokens,
        "generated_tokens": generated_tokens,
        "inference_time_seconds": round(
            inference_time, 4
        ),
        "tokens_per_second": round(
            tokens_per_second, 4
        ),
        "stop_reason": stop_reason
    }


def run_baseline_inference(
    prompts, model, tokenizer, device
):
    results = []

    for item in prompts:
        print(
            f"Running Prompt {item['prompt_id']}: "
            f"{item['category']}"
        )

        output = generate_response(
            item["prompt"],
            model,
            tokenizer,
            device
        )

        record = {
            "prompt_id": item["prompt_id"],
            "category": item["category"],
            "model_name": MODEL_NAME,            
            "model_revision": MODEL_REVISION,
            "device": str(device),
            "precision": str(MODEL_DTYPE),
            "decoding_strategy": "Greedy Decoding",
            "max_new_tokens": MAX_NEW_TOKENS,
            "system_prompt": None,
            "prompt": item["prompt"],
            **output
        }

        results.append(record)

    return results


def save_baseline_results(results):
    json_path = OUTPUT_PATH / "baseline_outputs.json"
    csv_path = OUTPUT_PATH / "baseline_outputs.csv"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    with open(
        csv_path,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )

        writer.writeheader()
        writer.writerows(results)

    print("JSON Report:", json_path.name)
    print("CSV Report:", csv_path.name)


def main():
    OUTPUT_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    device = select_device()

    print("========== BASELINE INFERENCE ==========")
    print("Device:", device)
    print("Precision:", MODEL_DTYPE)

    if device.type == "cpu":
        print("Warning: GPU unavailable. CPU inference may be slow.")

    validate_precision(device)

    prompts = load_prompts()

    model, tokenizer = load_model(device)

    generate_architecture_report(
        model,
        tokenizer,
        device
    )

    results = run_baseline_inference(
        prompts,
        model,
        tokenizer,
        device
    )

    save_baseline_results(results)

    print("\n========== FINAL SUMMARY ==========")
    print("Total Prompts:", len(prompts))
    print("Generated Responses:", len(results))
    print("Output Directory:", OUTPUT_PATH)
    print("Baseline Inference Completed Successfully.")


if __name__ == "__main__":
    main()
