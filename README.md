# Systematic Alpha Research Lab

A production-grade systematic quantitative research lab evaluating 5 alpha trading signals across a 15-ETF multi-asset universe over 20+ years of adjusted Yahoo Finance market data (2006–2026).

---

## Architecture & Structure

```
project1/
├── requirements.txt                 # Core Python dependencies
├── venv/                            # Virtual environment
├── README.md                        # Project & deployment guide
├── docs/                            # Research & protocol documentation
│   ├── 00-project-spec.md
│   ├── 01-signal-hypotheses.md
│   ├── 02-data-provenance.md
│   ├── 04-validation-protocol.md
│   └── 05-verdict-criteria.md
├── research/
│   ├── config/                      # YAML configs (universe, data, signals, backtest, validation)
│   ├── data/                        # Data fetcher & SHA256 provenance logger
│   └── src/systematic_alpha_lab/
│       ├── signals/                 # 5 Quantitative alpha signal strategies
│       ├── portfolio/               # Weighting schemes & monthly rebalancing
│       ├── backtest/                # Engine, cost model, benchmarks, & runner
│       ├── validation/              # Train/test, walk-forward, regimes, crisis, verdicts
│       ├── outputs/                 # Website JSON & Markdown report generator
│       └── pipeline.py              # Master end-to-end pipeline orchestrator
└── web/                             # Next.js 16 + TypeScript + Tailwind Web Application
    ├── public/research-data/        # JSON datasets synced from pipeline
    ├── src/app/                     # Next.js App Router (Homepage, Deep-dives, Methodology)
    ├── netlify.toml                 # Netlify deployment configuration
    └── next.config.ts               # Static export configuration (output: 'export')
```

---

## Getting Started

### 1. Environment Setup
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python requirements
pip install -r requirements.txt
```

### 2. Run the Full End-to-End Pipeline
```bash
# Executes Data Fetch -> Provenance -> Backtests -> Validation -> Website JSON -> Markdown Report
PYTHONPATH=research/src python3 -m systematic_alpha_lab.pipeline
```

### 3. Run Pytest Suite (37 Passing Tests)
```bash
PYTHONPATH=research/src python3 -m pytest research/tests research/src/systematic_alpha_lab/tests -v
```

---

## Web Application & Netlify Deployment

### Local Web Development
```bash
cd web
npm install
npm run dev
```
Open `http://localhost:3000` in your browser.

### Build Static Export Bundle
```bash
cd web
npm run build
```
This generates the standalone static production build in `web/out/`.

### Deployment to Netlify

The web app is pre-configured for seamless Netlify static site deployment via [web/netlify.toml](file:///Users/sakshamgarg/Desktop/quant/project1/web/netlify.toml):
```toml
[build]
  command = "npm run build"
  publish = "out"

[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200
```

#### Deployment Steps:
1. Connect your repository to Netlify.
2. Set **Base Directory** to `web`.
3. Build command will automatically run `npm run build` and publish the `out/` directory.
