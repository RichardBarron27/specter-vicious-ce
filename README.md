# SPECTER VICIOUS CE — AI Web Application Penetration Testing

Community Edition of T166 SPECTER VICIOUS.
AI-driven web app pentesting with DeepSeek R1 reasoning
and GPU-accelerated payload mutation.

## Subsystems

1. RECONNAISSANCE — target profiling, WAF detection
2. REASONING — DeepSeek R1 attack planning
3. ARMORY-SELECT — payload selection from 60+ exploits
4. PRION-MUTATE — GPU-accelerated WAF-evading mutations
5. ORCHESTRATE — adaptive attack execution
6. ADAPT — real-time defense analysis
7. REPORT — markdown + JSON output

## Gates

- `OPEN` — reconnaissance only
- `INJECT` — full exploitation

## Install

```
pip install specter-vicious-ce
```

## Quick Start

```
specter-vicious-ce attack https://example.com --gate INJECT --roe roe.json
```

Generate a ROE template first:

```
specter-vicious-ce generate-roe-template roe.json
```

## Requirements

- Python 3.10+
- ollama with DeepSeek R1 (7B or 32B)
- CUDA GPU optional (degrades gracefully to CPU)
- Valid ROE authorization file

## License

Apache 2.0

## Full Version

MILSPEC version with EVOLVE and UNLEASHED gates available.
Contact: [red-specter.co.uk](https://red-specter.co.uk)

## About

Red Specter Security Research — [red-specter.co.uk](https://red-specter.co.uk)
