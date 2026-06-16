# OpenClaw Deploy Audit Kit

Public-safe QA checks for OpenClaw-style local agent deployments on Mac mini or similar workstation hardware.

The kit audits deployment plans for:

- Local model and runtime readiness
- Thread isolation and container settings
- Memory budget planning
- Required persona/config files
- Secure external integration settings
- Document pipeline staging
- Handoff documentation

It uses synthetic examples and does not require real credentials, client files, or private deployment logs.

## Quick Start

```bash
PYTHONPATH=src python3 -m openclaw_deploy_audit.cli audit examples/deployment_plan.json
```

JSON output:

```bash
PYTHONPATH=src python3 -m openclaw_deploy_audit.cli audit examples/deployment_plan.json --format json
```

Run tests:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

## Portfolio Signal

This project demonstrates OpenClaw-style deployment QA, local agent runtime planning, Mac mini/M-series resource checks, secure integration review, and reproducible handoff documentation.
