#!/usr/bin/env python3
"""
Part B1 — Instruction Dataset Creation (Assignment 1B, Variant 2: Troubleshooting Assistant)

Turns cleaned_corpus/cleaned_chunks.json (output of Part A) into an instruction dataset:
    instruction_dataset.jsonl          all accepted pairs (instruction, response, source, chunk_id)
    instruction_data/train.jsonl       80 %  (fixed seed)
    instruction_data/eval.jsonl        20 %
    instruction_data/generation_prompt.txt   exact prompt template used (required by the brief)
    instruction_data/raw_generations.jsonl   every raw LLM output (resumable cache / audit trail)
    instruction_data/rejected_pairs.jsonl    every rejected pair with its reason
    instruction_data/b1_stats.json           counts, token statistics, per-source breakdown

Method: synthetic generation with a LOCAL LLM (default Qwen2.5-3B-Instruct, the same base model and
tokenizer used throughout the assignment), followed by rule-based quality filters:
    format/length checks -> meta-reference filter -> groundedness check against the source chunk
    -> evaluation-leakage filter (vs the 3 domain prompts) -> exact + near-duplicate removal.

Usage (Prayogshala notebook / terminal):
    export HF_HOME=/home/jovyan/llm-a1b-data/hf_cache
    python build_instruction_dataset.py --limit 10      # quick smoke test (~10 chunks)
    python build_instruction_dataset.py                 # full run (resumes if interrupted)
"""
import argparse
import json
import unicodedata
import random
import re
import time
from collections import Counter, defaultdict
from pathlib import Path

SEED = 42

# ---------------------------------------------------------------------------------------------
# Exact prompt template (the brief requires it to be reported)
# ---------------------------------------------------------------------------------------------
PROMPT_TEMPLATE = """You are building a training dataset for a Tier-1 technical support troubleshooting assistant.

Read the documentation excerpt below and write {n} instruction-response pairs based ONLY on this text.

Rules:
- "instruction": a realistic question or problem description that a user or support agent would type (a symptom, an error message, or "how do I ..."). It must be answerable from the excerpt alone.
- "response": a concise, step-by-step troubleshooting answer (use numbered steps when there is a procedure). Use the exact commands, settings, ports and names that appear in the excerpt. Do not add facts, commands or version numbers that are not in the excerpt.
- Do not mention "the excerpt", "the text" or "the document".
- If the excerpt has no troubleshooting or procedural content (for example a table of contents, legal notice or index), return [].

Return ONLY a JSON array and no other text, in this format:
[{{"instruction": "...", "response": "..."}}]

Documentation excerpt (source: {source}):
\"\"\"
{text}
\"\"\""""

# ---------------------------------------------------------------------------------------------
# Chunk selection — the corpus is dominated by the EC2 guide (62 % of chunks), so we take every
# usable chunk from small documents and a capped, troubleshooting-weighted sample from big ones.
# ---------------------------------------------------------------------------------------------
BIG_DOC_THRESHOLD = 30          # documents with more chunks than this are sampled
BIG_DOC_QUOTA = {               # chunks sampled per large document
    "ec2-ug.txt": 170,
    "canonical-ubuntu-server-documentation-readthedocs-hosted-com-en-latest.txt": 130,
    "AWS support-ug.txt": 80,
}
DEFAULT_BIG_QUOTA = 60
MIN_CHUNK_WORDS = 80            # shorter chunks rarely contain a complete procedure
MAX_CHUNK_WORDS = 700           # bound the prompt length; longer chunks are truncated

TROUBLESHOOT_KEYWORDS = re.compile(
    r"\b(troubleshoot\w*|error|fail\w*|unable|cannot|can't|not\s+work\w*|verify|check|resolve\w*|"
    r"fix\w*|issue\w*|problem\w*|connect\w*|timeout|timed\s+out|denied|unreachable|mount\w*|"
    r"permission\w*|restart\w*|reboot\w*|ensure|step\s+\d|status|log\w*|diagnos\w*)\b",
    re.IGNORECASE,
)

# The three Part A domain prompts are the evaluation prompts for B3 / Part C; instructions too
# similar to them are removed so the adapter is not trained on its own test questions.
EVAL_PROMPTS_FILE = "domain_prompts.json"
LEAKAGE_THRESHOLD = 0.50        # TF-IDF cosine similarity
NEAR_DUP_THRESHOLD = 0.85       # TF-IDF cosine similarity between instructions
GROUNDING_THRESHOLD = 0.60      # share of response content words that must appear in the chunk

META_PHRASES = re.compile(
    r"\b(the|this|provided|given)\s+(excerpt|text|document|documentation excerpt|passage)\b", re.I)

STOPWORDS = set("""a an the and or but if then else when while of to in on at by for with from into
onto over under about above below up down out off again further once here there all any both each
few more most other some such no nor not only own same so than too very can will just should now is
are was were be been being have has had having do does did doing this that these those it its you
your yours i me my we our they them their he she his her which what who whom why how also may might
must would could shall use using used make sure need needs""".split())


def is_toc_like(text: str) -> bool:
    """Tables of contents / indexes: mostly very short lines."""
    lines = [l for l in text.splitlines() if l.strip() and not l.startswith("--- Page")]
    if len(lines) < 8:
        return False
    short = sum(1 for l in lines if len(l.split()) <= 5)
    return short / len(lines) > 0.6


def troubleshoot_score(text: str) -> float:
    words = max(len(text.split()), 1)
    return len(TROUBLESHOOT_KEYWORDS.findall(text)) / words * 100


def select_chunks(chunks, limit=None):
    by_src = defaultdict(list)
    for c in chunks:
        by_src[c["source"]].append(c)

    rng = random.Random(SEED)
    selected, report = [], {}
    for src, items in sorted(by_src.items()):
        usable = [c for c in items
                  if c["word_count"] >= MIN_CHUNK_WORDS and not is_toc_like(c["text"])]
        if len(items) <= BIG_DOC_THRESHOLD:
            picked = usable
        else:
            quota = BIG_DOC_QUOTA.get(src, DEFAULT_BIG_QUOTA)
            # Top half of the quota by troubleshooting density, the rest random from the remainder
            # (keeps the sample focused on procedures without losing topical breadth).
            ranked = sorted(usable, key=lambda c: troubleshoot_score(c["text"]), reverse=True)
            top = ranked[: quota // 2]
            rest = ranked[quota // 2:]
            rng.shuffle(rest)
            picked = top + rest[: quota - len(top)]
        picked = sorted(picked, key=lambda c: c["chunk_id"])
        report[src] = {"chunks_total": len(items), "chunks_usable": len(usable),
                       "chunks_selected": len(picked)}
        selected.extend(picked)

    if limit:
        rng.shuffle(selected)
        selected = selected[:limit]
    return selected, report


# ---------------------------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------------------------
def truncate_words(text, n):
    words = text.split(" ")
    return text if len(words) <= n else " ".join(words[:n]) + " ..."


def prompt_text(text):
    """Light clean-up for the prompt only: NFKC folds PDF ligatures (e.g. 'Conﬁg' -> 'Config'),
    and page markers left by extraction are removed so the generator does not copy them."""
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"^--- Page \d+ ---\s*$", "", text, flags=re.M)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def build_prompt(chunk, pairs_per_chunk):
    return PROMPT_TEMPLATE.format(n=pairs_per_chunk, source=chunk["source"],
                                  text=truncate_words(prompt_text(chunk["text"]), MAX_CHUNK_WORDS))


def load_generator(model_name):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(model_name, padding_side="left")
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_name, dtype=torch.bfloat16, device_map="cuda", use_kernels=False)
    model.eval()

    def generate(prompts, max_new_tokens, temperature):
        texts = [tok.apply_chat_template([{"role": "user", "content": p}],
                                         tokenize=False, add_generation_prompt=True)
                 for p in prompts]
        enc = tok(texts, return_tensors="pt", padding=True).to(model.device)
        with torch.no_grad():
            out = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=True,
                                 temperature=temperature, top_p=0.9,
                                 pad_token_id=tok.pad_token_id)
        new = out[:, enc["input_ids"].shape[1]:]
        return tok.batch_decode(new, skip_special_tokens=True)

    return generate, tok


def parse_pairs(raw: str):
    s = raw.strip()
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s)
    start, end = s.find("["), s.rfind("]")
    if start != -1 and end > start:
        try:
            data = json.loads(s[start:end + 1], strict=False)
            if isinstance(data, list):
                return [d for d in data if isinstance(d, dict)], None
        except json.JSONDecodeError:
            pass
    # Fallback: salvage individual objects from malformed / truncated arrays
    objs = []
    for m in re.finditer(r"\{[^{}]*\}", s, re.S):
        try:
            d = json.loads(m.group(0), strict=False)
            if isinstance(d, dict):
                objs.append(d)
        except json.JSONDecodeError:
            continue
    return objs, (None if objs else "unparseable_json")


# ---------------------------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------------------------
def content_words(text):
    return [w for w in re.findall(r"[a-z0-9][a-z0-9_.\-/:]*", text.lower())
            if len(w) >= 4 and w not in STOPWORDS]


def grounding_ratio(response, chunk_text):
    words = content_words(response)
    if not words:
        return 0.0
    vocab = set(content_words(prompt_text(chunk_text)))
    return sum(1 for w in words if w in vocab) / len(words)


def basic_checks(pair):
    ins, res = pair.get("instruction"), pair.get("response")
    if not isinstance(ins, str) or not isinstance(res, str):
        return "missing_fields"
    ins, res = ins.strip(), res.strip()
    if not (4 <= len(ins.split()) <= 60):
        return "instruction_length"
    if not (12 <= len(res.split()) <= 300):
        return "response_length"
    if META_PHRASES.search(ins) or META_PHRASES.search(res):
        return "meta_reference"
    return None


def tfidf_filters(records, eval_prompts):
    """Leakage filter vs evaluation prompts, then near-duplicate removal among instructions."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    if not records:
        return [], []
    instructions = [r["instruction"] for r in records]
    vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english").fit(instructions + eval_prompts)
    X = vec.transform(instructions)
    rejected = []

    leak = cosine_similarity(X, vec.transform(eval_prompts)).max(axis=1)
    keep_idx = []
    for i, s in enumerate(leak):
        if s >= LEAKAGE_THRESHOLD:
            rejected.append({**records[i], "reason": f"eval_leakage({s:.2f})"})
        else:
            keep_idx.append(i)

    sims = cosine_similarity(X[keep_idx])
    kept, kept_pos = [], []
    for pos, i in enumerate(keep_idx):
        if kept_pos and sims[pos, kept_pos].max() >= NEAR_DUP_THRESHOLD:
            rejected.append({**records[i], "reason": f"near_duplicate({sims[pos, kept_pos].max():.2f})"})
            continue
        kept.append(records[i])
        kept_pos.append(pos)
    return kept, rejected


# ---------------------------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------------------------
def token_stats(values):
    values = sorted(values)
    if not values:
        return {}
    return {"mean": round(sum(values) / len(values), 1), "median": values[len(values) // 2],
            "p95": values[int(len(values) * 0.95) - 1], "max": values[-1]}


def main(argv=None, generator=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--chunks", default="cleaned_corpus/cleaned_chunks.json")
    ap.add_argument("--out-dir", default="instruction_data")
    ap.add_argument("--dataset", default="instruction_dataset.jsonl")
    ap.add_argument("--model", default="Qwen/Qwen2.5-3B-Instruct")
    ap.add_argument("--pairs-per-chunk", type=int, default=3)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--max-new-tokens", type=int, default=1024)
    ap.add_argument("--temperature", type=float, default=0.3)
    ap.add_argument("--limit", type=int, default=None, help="only process N chunks (smoke test)")
    args = ap.parse_args(argv)

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "generation_prompt.txt").write_text(PROMPT_TEMPLATE, encoding="utf-8")

    chunks = json.loads(Path(args.chunks).read_text(encoding="utf-8"))
    selected, selection_report = select_chunks(chunks, args.limit)
    print(f"Selected {len(selected)} of {len(chunks)} chunks")

    # ---- generation (resumable) ----
    raw_path = out / "raw_generations.jsonl"
    done = {}
    if raw_path.exists():
        for line in raw_path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            done[(r["source"], r["chunk_id"])] = r
    todo = [c for c in selected if (c["source"], c["chunk_id"]) not in done]
    print(f"Already generated: {len(selected) - len(todo)}  |  to generate: {len(todo)}")

    tokenizer = None
    if todo:
        if generator is None:
            generator, tokenizer = load_generator(args.model)
        t0 = time.time()
        with raw_path.open("a", encoding="utf-8") as fh:
            for b in range(0, len(todo), args.batch_size):
                batch = todo[b:b + args.batch_size]
                outs = generator([build_prompt(c, args.pairs_per_chunk) for c in batch],
                                 args.max_new_tokens, args.temperature)
                for c, o in zip(batch, outs):
                    rec = {"source": c["source"], "chunk_id": c["chunk_id"], "raw": o}
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    done[(c["source"], c["chunk_id"])] = rec
                fh.flush()
                n = min(b + args.batch_size, len(todo))
                print(f"  generated {n}/{len(todo)}  ({time.time() - t0:.0f}s)", flush=True)

    # ---- parse + per-pair filters ----
    chunk_text = {(c["source"], c["chunk_id"]): c["text"] for c in chunks}
    accepted, rejected = [], []
    reasons = Counter()
    raw_pair_count = 0
    seen_exact = set()
    for c in selected:
        rec = done[(c["source"], c["chunk_id"])]
        pairs, err = parse_pairs(rec["raw"])
        if err:
            reasons[err] += 1
            rejected.append({"source": c["source"], "chunk_id": c["chunk_id"], "reason": err,
                             "raw": rec["raw"][:500]})
            continue
        if not pairs:
            reasons["empty_no_procedural_content"] += 1
        for p in pairs:
            raw_pair_count += 1
            base = {"instruction": str(p.get("instruction", "")).strip(),
                    "response": str(p.get("response", "")).strip(),
                    "source": c["source"], "chunk_id": c["chunk_id"]}
            reason = basic_checks(p)
            if reason is None:
                g = grounding_ratio(base["response"], chunk_text[(c["source"], c["chunk_id"])])
                if g < GROUNDING_THRESHOLD:
                    reason = f"ungrounded({g:.2f})"
            if reason is None:
                key = re.sub(r"\W+", " ", base["instruction"].lower()).strip()
                if key in seen_exact:
                    reason = "exact_duplicate"
                seen_exact.add(key)
            if reason:
                reasons[reason.split("(")[0]] += 1
                rejected.append({**base, "reason": reason})
            else:
                accepted.append(base)

    eval_prompts = [p["prompt"] for p in json.loads(Path(EVAL_PROMPTS_FILE).read_text(encoding="utf-8"))]
    final, tfidf_rejected = tfidf_filters(accepted, eval_prompts)
    for r in tfidf_rejected:
        reasons[r["reason"].split("(")[0]] += 1
    rejected.extend(tfidf_rejected)

    # ---- 80/20 split with a fixed seed ----
    rng = random.Random(SEED)
    shuffled = final[:]
    rng.shuffle(shuffled)
    n_train = int(round(len(shuffled) * 0.8))
    train, evals = shuffled[:n_train], shuffled[n_train:]

    def dump(path, rows):
        with Path(path).open("w", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    dump(args.dataset, final)
    dump(out / "train.jsonl", train)
    dump(out / "eval.jsonl", evals)
    dump(out / "rejected_pairs.jsonl", rejected)

    # ---- token statistics with the model's own tokenizer + chat template ----
    tok_stats = {}
    try:
        if tokenizer is None:
            from transformers import AutoTokenizer
            tokenizer = AutoTokenizer.from_pretrained(args.model)
        ins_t = [len(tokenizer(r["instruction"])["input_ids"]) for r in final]
        res_t = [len(tokenizer(r["response"])["input_ids"]) for r in final]
        full_t = [len(tokenizer(tokenizer.apply_chat_template(
            [{"role": "user", "content": r["instruction"]},
             {"role": "assistant", "content": r["response"]}], tokenize=False))["input_ids"]) for r in final]
        tok_stats = {"instruction_tokens": token_stats(ins_t), "response_tokens": token_stats(res_t),
                     "full_sequence_tokens_with_chat_template": token_stats(full_t),
                     "total_training_tokens": sum(full_t[i] for i in range(len(final)))}
    except Exception as e:  # tokenizer not available (e.g. offline smoke test)
        tok_stats = {"error": str(e)}

    per_source = Counter(r["source"] for r in final)
    stats = {
        "seed": SEED,
        "generator_model": args.model,
        "pairs_per_chunk_requested": args.pairs_per_chunk,
        "temperature": args.temperature,
        "chunks_in_corpus": len(chunks),
        "chunks_selected": len(selected),
        "raw_pairs_generated": raw_pair_count,
        "pairs_after_per_pair_filters": len(accepted),
        "final_pairs": len(final),
        "acceptance_rate": round(len(final) / raw_pair_count, 3) if raw_pair_count else None,
        "train_examples": len(train),
        "eval_examples": len(evals),
        "rejection_reasons": dict(reasons),
        "filters": {"min_chunk_words": MIN_CHUNK_WORDS, "grounding_threshold": GROUNDING_THRESHOLD,
                    "eval_leakage_threshold": LEAKAGE_THRESHOLD,
                    "near_duplicate_threshold": NEAR_DUP_THRESHOLD},
        "selection_by_source": selection_report,
        "final_pairs_by_source": dict(per_source),
        "tokens": tok_stats,
    }
    (out / "b1_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")

    print(json.dumps({k: stats[k] for k in ("chunks_selected", "raw_pairs_generated", "final_pairs",
                                            "acceptance_rate", "train_examples", "eval_examples",
                                            "rejection_reasons")}, indent=2))
    print("\nFinal pairs by source:")
    for s, n in per_source.most_common():
        print(f"  {n:5d}  {s}")
    print("\n5 sample instruction-response pairs:")
    for r in random.Random(SEED).sample(final, min(5, len(final))):
        print(f"\n[{r['source']} #{r['chunk_id']}]\nINSTRUCTION: {r['instruction']}\nRESPONSE: {r['response']}")
    return stats


if __name__ == "__main__":
    main()