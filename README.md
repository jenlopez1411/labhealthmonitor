# Lab Health Monitor

A Linux-based monitoring tool that checks the health of lab machines (reachability, disk, CPU/memory, services, license server ports), stores results, and sends alerts when something fails.

> Built as a personal project. Uses simulated hosts and data only.

## Features (planned)

- [ ] Health checks: ping, disk space, CPU/memory, service status, TCP port (e.g. license server)
- [ ] YAML config for hosts and thresholds
- [ ] SQLite history of check results
- [ ] Alerting via email / Teams webhook with cooldown
- [ ] CLI summary report and small web dashboard
- [ ] Unit tests (pytest)
- [ ] Docker + GitHub Actions CI

## Architecture

```
config.yaml --> checks --> SQLite DB --> alerts (email/Teams)
                              |
                              +--> CLI report / web dashboard
```

## Project layout

```
lab-health-monitor/
├── src/labmon/      # application code
├── tests/           # pytest tests
├── config/          # example config
├── docs/            # diagrams, screenshots
├── requirements.txt
└── README.md
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp config/config.example.yaml config/config.yaml
```

## Run tests

```bash
pytest
```

## What I learned

_(Fill this in as you build: challenges, design decisions, what you'd improve.)_

## Roadmap

See the feature checklist above. Next step: implement the health checks in `src/labmon/checks.py`.
