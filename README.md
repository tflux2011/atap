# Automated Token Auditing Pipeline (ATAP)

ATAP is a programmatic auditing framework designed to detect, isolate, and quantify artificial token padding and negative constraint violations in commercial Large Language Models (LLMs).

## Installation

Install dependencies:
```bash
pip install -e .
```

## Running Audits

Create a `.env` file with your API keys:
```env
GEMINI_API_KEY=your-gemini-key
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key
```

Run a single target model audit via the CLI:
```bash
python -m atap.cli --target openai/gpt-4o-mini --control mock-control --traps capitalization_california
```

To run the complete multi-model empirical study reported in the paper:
```bash
python -m experiments.run_experiment
```

You can also run it in preflight mode to check target model availability:
```bash
python -m experiments.run_experiment --preflight
```

