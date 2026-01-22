"""
Langbase Client Configuration
Singleton instance for Langbase Python SDK
"""

import os
from dotenv import load_dotenv
from langbase import Langbase

# Load environment variables
load_dotenv()

# Configuration constants
CONFIG = {
    # Memory (RAG) configuration
    "memory": {
        "name": "nova-corrente-knowledge",
        "description": "Hybrid RAG Knowledge Base for Nova Corrente ML Intelligence - Telecom O&M",
    },
    # Pipe (Agent) configuration
    "pipe": {
        "name": "master-intelligence-advisor",
        # Using OpenAI GPT-4o-mini (user has OpenAI key)
        "model": "openai:gpt-4o-mini",
        # Alternative: "google:gemini-2.5-flash" for Google API
    },
    # Knowledge files to upload (from MASTER_KNOWLEDGE_INDEX.md)
    "knowledge_files": {
        # TIER 1 - Local Client (Highest Priority - Nova Corrente Specific)
        "tier1": [
            "data/outputs/nova_corrente/processing_summary.json",
            "data/outputs/nova_corrente/enrichment_summary.json",
            "docs/mathematics/NOVA_CORRENTE_ML_TECHNICAL_NOTE.md",
            "docs/AGENT_PROMPT_CONTEXT.md",
            "docs/MASTER_KNOWLEDGE_INDEX.md",
        ],
        # TIER 2 - Industry Intelligence (Market Data & Stories)
        "tier2": [
            "data/ml_market_intelligence/data_storytelling/telecom_data_story_20251125.md",
            "data/ml_market_intelligence/data_storytelling/supply_chain_data_story_20251125.md",
            "data/ml_market_intelligence/alerts/alerts_report_20251125_101552.md",
            "data/ml_market_intelligence/custom_reports/comprehensive_manual_reports/executive_summary_report.md",
            "data/ml_market_intelligence/custom_reports/comprehensive_manual_reports/business_impact_report.md",
        ],
        # TIER 3 - Prescriptive & Performance Analytics
        "tier3": [
            "data/outputs/nova_corrente/comprehensive_prescriptive_20251111_135842.json",
            "data/ml_market_intelligence/custom_reports/LEAD_TIME_SLA_ML_METRICS_MASTER_SUMMARY.md",
        ],
        # TIER 4 - Advanced Analysis & Benchmarks (for deeper C-level insights)
        "tier4": [
            "data/ml_market_intelligence/benchmarking/model_benchmarking_report_20251125.md",
            "data/ml_market_intelligence/business_metrics/business_metrics_report_20251125.md",
            "data/ml_market_intelligence/custom_reports/advanced_analysis/advanced_market_intelligence_insights_20251125.md",
            "data/ml_market_intelligence/custom_reports/comprehensive_manual_reports/technical_performance_report.md",
            "data/ml_market_intelligence/custom_reports/deep_analysis/cross-phase_comprehensive_analysis_20251125.md",
        ],
        # TIER 5 - Strategic JSON Data (Real-time intelligence feeds)
        "tier5": [
            "data/ml_market_intelligence/strategic_recommendations/strategic_recommendations_20251125.json",
            "data/ml_market_intelligence/phase_4_reports/market_intelligence/market_intelligence_analysis.json",
            "data/ml_market_intelligence/phase_4_reports/dashboards/dashboard_data.json",
            "data/ml_market_intelligence/business_metrics/business_metrics_20251125.json",
            "data/outputs/nova_corrente/forecasts/metrics_summary.json",
            "data/outputs/nova_corrente/optimized/final_performance_report.json",
        ],
    },
}


def validate_env() -> None:
    """Validate required environment variables."""
    if not os.getenv("LANGBASE_API_KEY"):
        raise ValueError(
            "❌ LANGBASE_API_KEY is required. Get it from https://langbase.com/dashboard"
        )


def get_langbase_client() -> Langbase:
    """Get singleton Langbase client."""
    validate_env()
    return Langbase(api_key=os.getenv("LANGBASE_API_KEY"))


def get_llm_api_key() -> str:
    """Get LLM API key (OpenAI or Google)."""
    key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        raise ValueError(
            "❌ LLM_API_KEY (or OPENAI_API_KEY/GOOGLE_API_KEY) is required."
        )
    return key
