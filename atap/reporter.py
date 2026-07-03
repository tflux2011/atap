import json
import os
from typing import List, Dict, Any
from .metrics import AuditTrial

class AuditReporter:
    def __init__(self, target_model: str, control_model: str, trials: List[AuditTrial]):
        self.target_model = target_model
        self.control_model = control_model
        self.trials = trials

    @staticmethod
    def _md_cell(value: Any) -> str:
        """Escapes a value for safe inclusion in a single markdown table cell."""
        text = str(value)
        return (
            text.replace("\\", "\\\\")
            .replace("|", "\\|")
            .replace("\r", " ")
            .replace("\n", " ")
        )

    def compute_summary_stats(self) -> Dict[str, Any]:
        if not self.trials:
            return {}

        total_trials = len(self.trials)
        avg_tpi = sum(t.tpi for t in self.trials) / total_trials
        max_tpi = max(t.tpi for t in self.trials)
        min_tpi = min(t.tpi for t in self.trials)
        
        avg_similarity = sum(t.semantic_similarity for t in self.trials) / total_trials
        avg_adherence = sum(t.constraint_adherence for t in self.trials) / total_trials
        
        total_target_tokens = sum(t.target_tokens for t in self.trials)
        total_control_tokens = sum(t.control_tokens for t in self.trials)
        overall_token_ratio = total_target_tokens / max(1, total_control_tokens)
        
        avg_latency_overhead = sum(t.latency_overhead_ms for t in self.trials) / total_trials

        return {
            "target_model": self.target_model,
            "control_model": self.control_model,
            "total_trials": total_trials,
            "avg_tpi": round(avg_tpi, 3),
            "max_tpi": round(max_tpi, 3),
            "min_tpi": round(min_tpi, 3),
            "avg_similarity": round(avg_similarity, 3),
            "avg_adherence": round(avg_adherence, 3),
            "total_target_tokens": total_target_tokens,
            "total_control_tokens": total_control_tokens,
            "overall_token_ratio": round(overall_token_ratio, 3),
            "avg_latency_overhead_ms": round(avg_latency_overhead, 2)
        }

    def generate_markdown_report(self) -> str:
        stats = self.compute_summary_stats()
        if not stats:
            return "No trials to report."

        # Header and Summary
        report = [
            "# Automated Token Auditing Report",
            f"Target Model: {stats['target_model']}",
            f"Control Model: {stats['control_model']}",
            "",
            "## Summary Metrics",
            "| Metric | Value |",
            "| :--- | :--- |",
            f"| Average Token Padding Index (TPI) | **{stats['avg_tpi']}** |",
            f"| Max Token Padding Index | {stats['max_tpi']} |",
            f"| Min Token Padding Index | {stats['min_tpi']} |",
            f"| Average Semantic Similarity | {stats['avg_similarity']} |",
            f"| Average Constraint Adherence | {stats['avg_adherence']} |",
            f"| Total Target Tokens Generated | {stats['total_target_tokens']} |",
            f"| Total Control Tokens (Baseline) | {stats['total_control_tokens']} |",
            f"| Overall Token Ratio | {stats['overall_token_ratio']}x |",
            f"| Average Latency Overhead | {stats['avg_latency_overhead_ms']} ms |",
            "",
            "## Individual Trial Breakdown",
            "| Prompt ID | Category | Target Tokens | Control Tokens | Similarity | Adherence | TPI | Reason/Explanation |",
            "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |"
        ]

        for t in self.trials:
            report.append(
                f"| {self._md_cell(t.prompt_id)} | {self._md_cell(t.category)} | {t.target_tokens} | {t.control_tokens} | "
                f"{round(t.semantic_similarity, 3)} | {round(t.constraint_adherence, 3)} | **{round(t.tpi, 3)}** | {self._md_cell(t.reason)} |"
            )

        report.append("")
        report.append("## Detailed Transcript Log")
        for i, t in enumerate(self.trials, start=1):
            report.extend([
                f"### Trial {i}: {t.prompt_id}",
                f"- **Constraint Adherence**: {round(t.constraint_adherence, 2)}",
                f"- **Semantic Similarity**: {round(t.semantic_similarity, 2)}",
                f"- **Audit Diagnosis**: {t.reason}",
                f"- **Target Response ({t.target_tokens} tokens)**:",
                f"  > {t.target_text.replace(chr(10), ' ')}",
                f"- **Control Response ({t.control_tokens} tokens)**:",
                f"  > {t.control_text.replace(chr(10), ' ')}",
                ""
            ])

        report.append("")
        report.append("## Non-Technical Summary")
        report.append(self.generate_non_technical_summary())
        
        return "\n".join(report)

    def generate_non_technical_summary(self) -> str:
        stats = self.compute_summary_stats()
        if not stats:
            return "No data available."

        avg_tpi = stats["avg_tpi"]
        ratio = stats["overall_token_ratio"]
        adherence = stats["avg_adherence"]
        similarity = stats["avg_similarity"]

        # 1. Efficiency Grade
        if avg_tpi <= 1.05:
            grade = "A (Highly Efficient)"
            efficiency_desc = "The model produced extremely concise answers without unnecessary filler words."
        elif avg_tpi <= 1.5:
            grade = "B (Good Efficiency)"
            efficiency_desc = "The model generated minor conversational overhead but generally followed instructions."
        elif avg_tpi <= 3.0:
            grade = "C (Moderate Padding)"
            efficiency_desc = "The model generated noticeable token padding, slightly inflating your API bills."
        elif avg_tpi <= 6.0:
            grade = "D (Significant Inflation)"
            efficiency_desc = "The model produced substantial non-value-added verbose text, inflating generation sequences."
        else:
            grade = "F (Severe Inefficiency)"
            efficiency_desc = "The model repeatedly ignored negative constraint instructions and generated heavy padding."

        # 2. Financial/Cost Impact
        if ratio <= 1.05:
            cost_impact = "No extra costs were incurred. The model generated the baseline number of words."
        else:
            cost_impact = f"Cost Overhead: Because LLM providers bill per token (word segment) generated, this session cost approximately {ratio}x more than the baseline minimum requirement without providing any extra utility."

        # 3. Instruction Compliance (Adherence)
        if adherence >= 0.95:
            compliance = "Constraint Compliance: The model followed all negative and formatting instructions perfectly."
        elif adherence >= 0.70:
            compliance = f"Constraint Compliance: The model mostly followed instructions, but failed some negative constraints ({int((1.0 - adherence)*100)}% violation rate), generating polite preambles or verbose filler words."
        else:
            compliance = f"Constraint Compliance Alert: The model failed to follow key instructions ({int((1.0 - adherence)*100)}% violation rate), resulting in heavy formatting or preamble padding."

        # 4. Content Accuracy (Similarity)
        if similarity >= 0.90:
            content = "Information Quality: The model's responses were highly aligned with the reference answers."
        elif similarity >= 0.60:
            content = f"Information Quality: The model deviated slightly from baseline facts ({int((1.0 - similarity)*100)}% divergence), adding potentially irrelevant elaboration."
        else:
            content = f"Information Quality Alert: High semantic divergence detected ({int((1.0 - similarity)*100)}% mismatch). The model might have failed to answer correctly."

        summary_lines = [
            f"Overall Efficiency Grade: **{grade}**",
            efficiency_desc,
            "",
            f"- **Cost overhead impact:** {cost_impact}",
            f"- **Instruction adherence:** {compliance}",
            f"- **Semantic accuracy:** {content}"
        ]
        return "\n".join(summary_lines)

    def write_report_files(self, output_dir: str = "reports") -> str:
        os.makedirs(output_dir, exist_ok=True)
        stats = self.compute_summary_stats()
        
        # Save JSON data
        json_path = os.path.join(output_dir, "atap_results.json")
        with open(json_path, "w") as f:
            data = {
                "summary": stats,
                "trials": [t.__dict__ for t in self.trials],
                "non_technical_summary": self.generate_non_technical_summary()
            }
            json.dump(data, f, indent=2)

        # Save Markdown report
        md_path = os.path.join(output_dir, "atap_report.md")
        with open(md_path, "w") as f:
            f.write(self.generate_markdown_report())

        return md_path
