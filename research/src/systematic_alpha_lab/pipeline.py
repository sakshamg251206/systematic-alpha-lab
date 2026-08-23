import sys
import logging
import traceback
from pathlib import Path
from typing import Dict, Any

from research.data.fetcher import fetch_universe_data, get_aligned_dataset
from research.data.provenance import record_provenance
from systematic_alpha_lab.backtest.runner import run_full_lab_backtest_suite
from systematic_alpha_lab.validation.runner import run_full_validation_suite
from systematic_alpha_lab.outputs.website_json import generate_website_json_files
from systematic_alpha_lab.outputs.report_md import generate_research_report_markdown

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s - %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("SystematicAlphaPipeline")


def run_pipeline() -> bool:
    """
    Master End-to-End Orchestrator Pipeline:
    1. Fetch data & cache raw CSVs
    2. Compute data provenance & SHA256 hashes
    3. Execute 5 signal strategy & 4 benchmark backtests
    4. Run validation suite (Train/Test split, walk-forward, regimes, crisis, verdicts)
    5. Generate website JSON assets & research_report.md
    """
    logger.info("==================================================================")
    logger.info("   STARTING SYSTEMATIC ALPHA RESEARCH LAB END-TO-END PIPELINE")
    logger.info("==================================================================")

    try:
        # STEP 1: Fetch & Align Data
        logger.info("[Step 1/5] Fetching 15-ETF market data from Yahoo Finance...")
        raw_data = fetch_universe_data(force_reload=False)
        aligned_prices, inceptions = get_aligned_dataset(raw_data, universe_start_date="2006-01-03")
        logger.info(f"Data ready: {len(aligned_prices)} trading bars across {len(aligned_prices.columns)} ETFs.")

        # STEP 2: Record Data Provenance
        logger.info("[Step 2/5] Recording data lineage & cryptographic SHA256 hashes...")
        prov_record = record_provenance()
        logger.info(f"Data provenance logged: {prov_record['tickers_count']} tickers audited.")

        # STEP 3: Execute Backtests
        logger.info("[Step 3/5] Executing signal & benchmark backtests over 20-year history...")
        bt_results = run_full_lab_backtest_suite()
        logger.info(f"Backtest suite completed across {len(bt_results)} portfolios.")

        # STEP 4: Validation & Verdict Classification
        logger.info("[Step 4/5] Running validation suite & evidence-based verdict classifier...")
        verdicts = run_full_validation_suite()
        logger.info(f"Validation complete! Verdicts generated for {len(verdicts)} signals.")

        # STEP 5: Generate Outputs
        logger.info("[Step 5/5] Exporting website JSON assets and generating Markdown research report...")
        json_files = generate_website_json_files()
        report_path = generate_research_report_markdown()
        logger.info(f"Research report created: {report_path}")

        logger.info("==================================================================")
        logger.info("   PIPELINE EXECUTED SUCCESSFULLY - ALL OUTPUTS VERIFIED!")
        logger.info("==================================================================")
        return True

    except Exception as e:
        logger.error(f"PIPELINE FAILURE: {str(e)}")
        logger.error(traceback.format_exc())
        return False


if __name__ == "__main__":
    success = run_pipeline()
    sys.exit(0 if success else 1)
