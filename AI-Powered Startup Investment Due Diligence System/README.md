# AI-Powered Startup Investment Due Diligence System

An AI-powered startup investment due diligence system built with **CrewAI**. The application analyzes a startup pitch, researches publicly available information, verifies business and financial claims, and generates a structured investment due diligence memo.

The workflow uses four specialized AI agents and runs their tasks sequentially.

## Key Features

- **Pitch claim extraction:** Identifies factual claims in a startup pitch, including revenue, ARR, pricing, customer numbers, growth rates, market size, team experience, funding requirements, partnerships, and product claims.
- **Web-based startup research:** Uses Tavily Search to investigate company background, founders, funding history, competitors, market size, and public customer references.
- **Claim verification:** Compares pitch claims with research findings and classifies them as `VERIFIED`, `CONTRADICTED`, or `UNVERIFIED`.
- **Financial consistency checks:** Checks relationships between pricing, customer numbers, revenue, ARR, monthly revenue, and growth projections. The verification task is instructed to show its calculations.
- **Investment memo generation:** Produces a Markdown report with strengths, risks, evidence, financial analysis, and a final recommendation.

## AI Agent Workflow

The CrewAI workflow contains four agents:

| Agent | Responsibility |
|---|---|
| Claims Analyst | Extracts factual claims from the startup pitch and records the relevant pitch sections. |
| Startup Research Analyst | Researches the startup using Tavily Search and provides source URLs. |
| Investment Verification Analyst | Checks financial calculations and compares pitch claims with external evidence. |
| Investment Memo Writer | Produces the final investment due diligence memo. |

### Workflow

1. Load environment variables and validate the Tavily API key.
2. Read the startup pitch from data/Pitch Deck.txt`.
3. Initialize the Tavily search tool.
4. Extract claims from the pitch deck.
5. Research the startup using public web sources.
6. Verify claims and perform financial consistency checks.
7. Generate the final investment memo.
8. Save the report to `reports/investment_memo.md`.

The tasks execute using CrewAI's sequential process.

## Investment Verification

Each startup claim is assigned one of the following verdicts:

- **VERIFIED** – Available evidence supports the claim.
- **CONTRADICTED** – Available evidence conflicts with the claim.
- **UNVERIFIED** – There is insufficient public evidence to confirm or contradict the claim.

The verification agent also assigns a confidence level:

- High
- Medium
- Low

A lack of publicly available information should not automatically be treated as evidence that a claim is false.

## Investment Recommendation

The final memo provides one of three recommendations:

- `INVEST`
- `PASS`
- `INVESTIGATE`

The recommendation is generated from the extracted claims, research findings, verification results, financial analysis, and identified risks.

## Project Structure

The following structure reflects the paths and modules referenced in the application code. Add any other project files as needed.

```text
startup-investment-due-diligence/
│
├── main.py                         # Main CrewAI workflow
├── config.py                       # LLM configuration
├── .env                            # API keys and environment variables
├── .env.example                    # Example environment configuration
├── requirements.txt                # Python dependencies
│
├── sample_data/
│   └── sample_pitch_deck.txt       # Startup pitch input
│
└── reports/
    └── investment_memo.md          # Generated investment memo
```

> `main.py` is used here as the suggested name for the Python file containing the supplied workflow. Adjust it if your actual filename is different.

## Prerequisites

- Python 3.10 or a compatible Python version supported by your installed CrewAI release.
- A Tavily API key.
- An LLM provider and credentials configured through `config.py`.
- Internet connectivity for web research and access to the configured LLM.

## Installation

### 1. Clone or download the project

```bash
git clone <your-repository-url>
cd startup-investment-due-diligence
```

If you already have the project locally, open its root directory in your terminal or VS Code.

### 2. Create a virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

Install the packages used directly by the supplied workflow:

```bash
pip install crewai crewai-tools python-dotenv
```

Install any additional LLM provider package required by your `config.py`.

If a `requirements.txt` file is available, you can install the project's pinned dependencies with:

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root directory.

Add your Tavily API key:

```env
TAVILY_API_KEY=your_tavily_api_key
```

The application explicitly checks for `TAVILY_API_KEY` and stops with an error if it is missing.

Configure your LLM provider credentials according to the LLM implementation in `config.py`. The exact environment variable names depend on that configuration.

You can obtain a Tavily API key from:

https://tavily.com/

**Important:** Never commit your `.env` file or expose API keys in source control.

## Input: Startup Pitch Deck

Place the startup pitch text in:

```text
sample_data/sample_pitch_deck.txt
```

The application reads this file when it starts.

The pitch should contain as much relevant information as possible, such as:

- Company name and background
- Product and business model
- Revenue and ARR
- Customer numbers
- Pricing
- Growth rates
- Market size
- Founders and team experience
- Funding requirements
- Partnerships
- Financial projections

The claims analyst extracts the available factual claims and identifies their corresponding pitch sections.

## Running the Application

From the project root, activate your virtual environment and run the Python file containing the workflow.

For example, if the file is named `main.py`:

```bash
python main.py
```

The application will:

1. Load the pitch deck.
2. Start the CrewAI agents.
3. Execute the four tasks sequentially.
4. Display execution logs and the final memo.
5. Save the final Markdown report.

## Output

The generated report is saved at:

```text
reports/investment_memo.md
```

The investment memo contains the following sections:

1. Executive Summary
2. Company Overview
3. Product and Business Model
4. Market Opportunity
5. Investment Thesis
6. Verified Strengths
7. Contradicted Claims
8. Unverified Claims
9. Financial Analysis
10. Risk Assessment
11. Investment Recommendation
12. Next Due Diligence Steps
13. Sources and URLs

The report includes pitch section references, external source URLs, and arithmetic for identified financial contradictions.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main application language |
| CrewAI | Multi-agent orchestration |
| CrewAI Tools | Integration with external tools |
| Tavily Search | Web research |
| LLM | Reasoning, analysis, verification, and report writing |
| python-dotenv | Loading environment variables |
| Markdown | Investment memo output format |

## Error Handling and Troubleshooting

### Missing Tavily API key

Error:

```text
TAVILY_API_KEY missing. Please configure your .env file.
```

Solution:
- Ensure `.env` is in the project root.
- Confirm that `TAVILY_API_KEY` is present.
- Check that the key is valid.

### Pitch deck file not found

Ensure the input file exists at:

```text
sample_data/sample_pitch_deck.txt
```

### LLM configuration errors

Check:
- Your `config.py` imports and initializes the LLM correctly.
- Required provider credentials are configured in `.env`.
- The selected model is accessible.
- Required provider packages are installed.

### Web research errors

Check your Tavily API key and internet connection.

## Important Notes

- The quality of the analysis depends on the completeness of the startup pitch, available public evidence, and the configured LLM.
- Public web information may be incomplete or outdated.
- An `UNVERIFIED` claim is not necessarily false.
- The generated `INVEST`, `PASS`, or `INVESTIGATE` recommendation is an AI-generated analytical output, not a substitute for independent investment, legal, or financial due diligence.
- Review the cited sources and calculations before making an investment decision.

## Future Enhancements

Potential improvements include:

- Support for PDF and PowerPoint pitch decks.
- Structured JSON output for extracted claims.
- More detailed financial validation and scenario analysis.
- Additional research sources and source-quality scoring.
- A web interface for uploading pitch decks and viewing reports.
- Exporting investment memos to PDF or DOCX.
- Human review and approval before final recommendations.

---

**Project:** AI-Powered Startup Investment Due Diligence System  
**Framework:** CrewAI  
**Output:** `reports/investment_memo.md`
