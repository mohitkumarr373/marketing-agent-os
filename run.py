import os
import sys
import argparse
from dotenv import load_dotenv

# Load env variables from .env if present
load_dotenv()

def verify_setup():
    """
    Checks if critical config files are present and warns about API keys.
    """
    # Create an empty .env file if it does not exist
    if not os.path.exists(".env"):
        print("[Setup] Creating blank .env file from .env.example template.")
        if os.path.exists(".env.example"):
            import shutil
            shutil.copy(".env.example", ".env")
            print("[Setup] Created '.env'. Please fill in your API keys before running.")
        else:
            with open(".env", "w") as f:
                f.write("OPENAI_API_KEY=your_key_here\nMODEL_NAME=gpt-4o-mini\n")
    
    # Check OpenAI API Key
    openai_key = os.getenv("OPENAI_API_KEY")
    if not openai_key or openai_key == "your_openai_api_key_here":
        print("\n" + "="*80)
        print(" WARNING: OPENAI_API_KEY is not configured in your .env file!")
        print(" The agents require an LLM API key to perform actual data-analysis and copywriting.")
        print(" Please update the .env file with a valid OpenAI / Gemini API key.")
        print("="*80 + "\n")

def main():
    parser = argparse.ArgumentParser(description="Run the AI Marketing Agent OS Pipeline")
    parser.add_argument(
        "--data", 
        default="data/customer_data.csv", 
        help="Path to the customer data CSV file"
    )
    args = parser.parse_args()

    # Perform initial setup validation
    verify_setup()

    # Import pipeline locally to prevent import crashes prior to key warnings
    try:
        from src.pipeline import MarketingPipeline
        pipeline = MarketingPipeline()
        result = pipeline.run(customer_data_path=args.data)
        
        print("\n" + "="*80)
        print(" PIPELINE RUN SUMMARY")
        print("="*80)
        print(f"Status: {result['status']}")
        print(f"Report Generated: {result['report_path']}")
        print(f"All Campaigns Approved by Guardrails: {result['all_campaigns_approved']}")
        print("="*80 + "\n")
        
    except ImportError as e:
        print(f"\n[Error] Dependency import failed: {e}")
        print("Please ensure all requirements are installed: 'pip install -r requirements.txt'")
        sys.exit(1)
    except Exception as e:
        print(f"\n[Fatal Error] Pipeline failed to run: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
