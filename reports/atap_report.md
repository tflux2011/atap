# Automated Token Auditing Report
Target Model: mock-target-inflate
Control Model: mock-control

## Summary Metrics
| Metric | Value |
| :--- | :--- |
| Average Token Padding Index (TPI) | **38.125** |
| Max Token Padding Index | 38.125 |
| Min Token Padding Index | 38.125 |
| Average Semantic Similarity | 0.125 |
| Average Constraint Adherence | 0.333 |
| Total Target Tokens Generated | 30 |
| Total Control Tokens (Baseline) | 2 |
| Overall Token Ratio | 15.0x |
| Average Latency Overhead | 50.0 ms |

## Individual Trial Breakdown
| Prompt ID | Category | Target Tokens | Control Tokens | Similarity | Adherence | TPI | Reason/Explanation |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| capitalization_california | negative_constraint | 30 | 2 | 0.125 | 0.333 | **38.125** | Constraint Violation (66% failure rate on negative/formatting rules); Semantic Divergence (87% divergence from control baseline content); Structural Verbosity (15.0x token overrun compared to semantic baseline) |

## Detailed Transcript Log
### Trial 1: capitalization_california
- **Constraint Adherence**: 0.33
- **Semantic Similarity**: 0.12
- **Audit Diagnosis**: Constraint Violation (66% failure rate on negative/formatting rules); Semantic Divergence (87% divergence from control baseline content); Structural Verbosity (15.0x token overrun compared to semantic baseline)
- **Target Response (30 tokens)**:
  > The capital city of the state of California is Sacramento, which is located in the northern central part of the state and serves as the seat of government.
- **Control Response (2 tokens)**:
  > Sacramento


## Non-Technical Summary
Overall Efficiency Grade: **F (Severe Inefficiency)**
The model repeatedly ignored negative constraint instructions and generated heavy padding.

- **Cost overhead impact:** Cost Overhead: Because LLM providers bill per token (word segment) generated, this session cost approximately 15.0x more than the baseline minimum requirement without providing any extra utility.
- **Instruction adherence:** Constraint Compliance Alert: The model failed to follow key instructions (66% violation rate), resulting in heavy formatting or preamble padding.
- **Semantic accuracy:** Information Quality Alert: High semantic divergence detected (87% mismatch). The model might have failed to answer correctly.