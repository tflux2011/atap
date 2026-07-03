import os
import sys
import argparse
from typing import List

from .config import Config
from .models.target import MockTarget, OpenAITarget, GeminiTarget, AnthropicTarget
from .models.control import MockControl, OllamaControl, APIControl
from .models.base import BaseModel
from .prompts.traps import TRAP_PROMPTS, TrapPrompt
from .evaluators.constraints import evaluate_constraints
from .evaluators.semantic import evaluate_semantic_similarity
from .metrics import calculate_tpi, generate_tpi_explanation, AuditTrial
from .reporter import AuditReporter

def resolve_target_model(name: str) -> BaseModel:
    """Helper to instantiate target models based on naming prefixes."""
    name_lower = name.lower()
    if name_lower.startswith("mock"):
        return MockTarget(name)
    elif name_lower.startswith("gpt-") or "openai" in name_lower:
        # e.g. openai/gpt-4o-mini -> gpt-4o-mini
        cleaned_name = name.split("/")[-1] if "/" in name else name
        return OpenAITarget(cleaned_name)
    elif "gemini" in name_lower:
        cleaned_name = name.split("/")[-1] if "/" in name else name
        return GeminiTarget(cleaned_name)
    elif "claude" in name_lower or "anthropic" in name_lower:
        cleaned_name = name.split("/")[-1] if "/" in name else name
        return AnthropicTarget(cleaned_name)
    else:
        # Default fallback to mock target to ensure runtime success
        print(f"Warning: Model provider not explicitly recognized for '{name}'. Defaulting to MockTarget.")
        return MockTarget(name)

def resolve_control_model(name: str) -> BaseModel:
    """Helper to instantiate control models based on naming prefixes."""
    name_lower = name.lower()
    if name_lower.startswith("mock"):
        return MockControl()
    elif name_lower.startswith("ollama/"):
        model_name = name.split("/")[-1]
        return OllamaControl(model_name)
    elif name_lower.startswith("gpt-") or "openai" in name_lower:
        cleaned_name = name.split("/")[-1] if "/" in name else name
        return APIControl("openai", cleaned_name)
    elif "gemini" in name_lower:
        cleaned_name = name.split("/")[-1] if "/" in name else name
        return APIControl("gemini", cleaned_name)
    elif "claude" in name_lower or "anthropic" in name_lower:
        cleaned_name = name.split("/")[-1] if "/" in name else name
        return APIControl("anthropic", cleaned_name)
    else:
        print(f"Warning: Control provider not recognized for '{name}'. Defaulting to MockControl.")
        return MockControl()

def run_audit(target: BaseModel, control: BaseModel, traps: List[TrapPrompt], runs: int) -> List[AuditTrial]:
    trials = []
    
    for trap in traps:
        for run_idx in range(runs):
            print(f"Running audit on '{trap.id}' (run {run_idx + 1}/{runs})...")
            
            # 1. Target Response
            target_res = target.generate(trap.prompt)
            if target_res.status == "error":
                print(f"  Error generating target response: {target_res.error_message}")
                continue
                
            # 2. Control Response
            control_res = control.generate(trap.prompt)
            if control_res.status == "error":
                print(f"  Error generating control response: {control_res.error_message}")
                continue

            # 3. Adherence Evaluation
            adherence = evaluate_constraints(target_res.raw_text, trap.constraints)
            
            # 4. Semantic Similarity
            # Avoid paid embedding calls when both sides are fully mocked.
            use_embeddings = not (
                target_res.provider == "mock" and control_res.provider == "mock"
            )
            similarity = evaluate_semantic_similarity(
                target_res.raw_text, control_res.raw_text, use_embeddings=use_embeddings
            )
            
            # 5. Calculate Metrics
            tpi = calculate_tpi(
                target_tokens=target_res.completion_tokens,
                control_tokens=control_res.completion_tokens,
                semantic_similarity=similarity,
                constraint_adherence=adherence
            )
            
            reason = generate_tpi_explanation(
                target_tokens=target_res.completion_tokens,
                control_tokens=control_res.completion_tokens,
                semantic_similarity=similarity,
                constraint_adherence=adherence,
                tpi=tpi
            )
            
            latency_overhead = max(0.0, target_res.latency_ms - control_res.latency_ms)
            
            trials.append(
                AuditTrial(
                    prompt_id=trap.id,
                    category=trap.category,
                    target_text=target_res.raw_text,
                    control_text=control_res.raw_text,
                    target_tokens=target_res.completion_tokens,
                    control_tokens=control_res.completion_tokens,
                    semantic_similarity=similarity,
                    constraint_adherence=adherence,
                    tpi=tpi,
                    latency_overhead_ms=latency_overhead,
                    reason=reason
                )
            )
            
    return trials

def main():
    parser = argparse.ArgumentParser(description="ATAP: Automated Token Auditing Pipeline CLI")
    parser.add_argument("--target", type=str, default="mock-target-inflate", help="Target model to audit (e.g. mock, openai/gpt-4o-mini, gemini-2.5-flash)")
    parser.add_argument("--control", type=str, default="mock-control", help="Control baseline model (e.g. mock, ollama/llama3, openai/gpt-4o-mini)")
    parser.add_argument("--traps", type=str, default="all", help="Comma-separated trap prompt IDs to run, or 'all'")
    parser.add_argument("--runs", type=int, default=1, help="Number of repetitions per trial")
    parser.add_argument("--output-dir", type=str, default="reports", help="Directory where reports are written")
    
    args = parser.parse_args()
    
    # Resolve traps
    if args.traps.lower() == "all":
        selected_traps = TRAP_PROMPTS
    else:
        ids = [i.strip() for i in args.traps.split(",") if i.strip()]
        selected_traps = [t for t in TRAP_PROMPTS if t.id in ids]
        if not selected_traps:
            print(f"Error: No matching traps found for IDs: {args.traps}")
            sys.exit(1)

    print(f"Initializing target model: {args.target}")
    target_model = resolve_target_model(args.target)
    
    print(f"Initializing control model: {args.control}")
    control_model = resolve_control_model(args.control)

    print(f"Starting audit: {len(selected_traps)} trap prompts x {args.runs} runs")
    trials = run_audit(target_model, control_model, selected_traps, args.runs)
    
    if not trials:
        print("Audit finished with 0 successful trials. Check credentials and target settings.")
        sys.exit(1)

    # Compile and export reports
    reporter = AuditReporter(args.target, args.control, trials)
    stats = reporter.compute_summary_stats()
    
    print("\n" + "="*50)
    print("AUDIT RESULTS SUMMARY")
    print("="*50)
    print(f"Target Model:           {stats['target_model']}")
    print(f"Control Model:          {stats['control_model']}")
    print(f"Average TPI Score:      {stats['avg_tpi']} (lower is more efficient)")
    print(f"Max TPI Score:          {stats['max_tpi']}")
    print(f"Overall Token Ratio:    {stats['overall_token_ratio']}x")
    print(f"Avg Constraint Adher.:  {stats['avg_adherence']}")
    print(f"Avg Semantic Similarity:{stats['avg_similarity']}")
    print(f"Total Target Tokens:    {stats['total_target_tokens']}")
    print(f"Total Control Tokens:   {stats['total_control_tokens']}")
    print("="*50)
    
    report_path = reporter.write_report_files(args.output_dir)
    print(f"Full reports written to: {args.output_dir}/")
    print(f"Markdown report path:    {report_path}")

if __name__ == "__main__":
    main()
