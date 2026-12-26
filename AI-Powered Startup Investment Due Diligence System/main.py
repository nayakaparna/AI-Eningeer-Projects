
import os
from pathlib import Path
from dotenv import load_dotenv

from crewai import Agent, Task, Crew, Process
from crewai_tools import TavilySearchTool

from config import llm


# =====================================================
# STEP 1: LOAD ENVIRONMENT
# =====================================================

load_dotenv()

if not os.getenv("TAVILY_API_KEY"):
    raise ValueError(
        "TAVILY_API_KEY missing. Please configure your .env file."
    )

BASE_DIR = Path(__file__).resolve().parent

PITCH_FILE = BASE_DIR / "Data" / "Pitch Deck.txt"

REPORT_DIR = BASE_DIR / "reports"

print("BASE_DIR",BASE_DIR)

print("PITCH_FILE",PITCH_FILE)

print("REPORT_DIR",REPORT_DIR)
REPORT_DIR.mkdir(exist_ok=True)


# =====================================================
# STEP 2: LOAD STARTUP PITCH
# =====================================================

with open(PITCH_FILE, "r", encoding="utf-8") as file:
    sample_pitch = file.read()

print("\nStartup Pitch Loaded")
print("Characters:", len(sample_pitch))


# =====================================================
# STEP 3: INITIALIZE TAVILY SEARCH
# =====================================================

search_tool = TavilySearchTool()

print("\nTavily Search Tool Initialized")


# =====================================================
# STEP 4: AGENT 1 - CLAIMS ANALYST
# =====================================================

claims_analyst = Agent(

    role="Claims Analyst",

    goal=(
        "Extract all factual claims from the startup pitch. "
        "Identify revenue, pricing, customers, growth rates, "
        "market size, team experience, traction, projections "
        "and partnerships. Record the pitch section for each claim."
    ),

    backstory=(
        "You are a meticulous startup investment analyst. "
        "You carefully read startup pitch decks and extract "
        "factual claims without inventing information."
    ),

    verbose=True,

    allow_delegation=False,

    llm=llm
)


# =====================================================
# STEP 5: AGENT 2 - RESEARCH AGENT
# =====================================================

research_agent = Agent(

    role="Startup Research Analyst",

    goal=(
        "Research the startup using web search. "
        "Find public information about company background, "
        "founders, funding, competitors, customers and market size. "
        "Provide the full source URLs for all findings."
    ),

    backstory=(
        "You are an experienced market research analyst. "
        "You use reliable public sources and never invent facts. "
        "If information cannot be found, clearly say no data found."
    ),

    tools=[search_tool],

    max_iter=4,

    verbose=True,

    allow_delegation=False,

    llm=llm
)


# =====================================================
# STEP 6: AGENT 3 - VERIFICATION AGENT
# =====================================================

verifier = Agent(

    role="Investment Verification Analyst",

    goal=(
        "Verify startup claims by comparing the pitch "
        "with research findings. Identify inconsistencies "
        "in financial calculations and business claims. "
        "Classify claims as VERIFIED, CONTRADICTED or UNVERIFIED. "
        "Assign High, Medium or Low confidence to red flags."
    ),

    backstory=(
        "You are a forensic investment analyst. "
        "You carefully verify financial numbers and startup claims. "
        "You distinguish between confirmed evidence, contradictions "
        "and information that cannot be verified."
    ),

    verbose=True,

    allow_delegation=False,

    llm=llm
)


# =====================================================
# STEP 7: AGENT 4 - INVESTMENT MEMO WRITER
# =====================================================

memo_writer = Agent(

    role="Investment Memo Writer",

    goal=(
        "Prepare a professional investment due diligence memo. "
        "Summarize the startup, investment opportunity, strengths, "
        "risks, contradictions and unverified claims. "
        "Provide a final recommendation: INVEST, PASS or INVESTIGATE. "
        "Include source URLs for external research."
    ),

    backstory=(
        "You are a professional investment analyst who prepares "
        "investment committee reports. You write clear, structured "
        "and evidence-based investment recommendations."
    ),

    verbose=True,

    allow_delegation=False,

    llm=llm
)


# =====================================================
# STEP 8: TASK 1 - EXTRACT CLAIMS
# =====================================================

task1 = Task(

    description=(
        "Read the following startup pitch deck.\n\n"

        "Extract the company name and all factual claims.\n"

        "Identify:\n"
        "1. Revenue and ARR\n"
        "2. Customer numbers\n"
        "3. Pricing\n"
        "4. Growth percentages\n"
        "5. Market size\n"
        "6. Founders and team experience\n"
        "7. Funding requirements\n"
        "8. Partnerships\n"
        "9. Product claims\n\n"

        "Quote the relevant pitch section for each claim.\n\n"

        "PITCH DECK:\n"
        "{pitch_deck_text}"
    ),

    expected_output=(
        "Company name followed by a numbered list of "
        "all factual claims and their pitch sections."
    ),

    agent=claims_analyst
)


# =====================================================
# STEP 9: TASK 2 - WEB RESEARCH
# =====================================================

task2 = Task(

    description=(
        "Research the startup identified in the previous task.\n\n"

        "Find public information about:\n"
        "1. Company background\n"
        "2. Founder backgrounds\n"
        "3. Funding history\n"
        "4. Competitors\n"
        "5. Market size\n"
        "6. Public customer references\n\n"

        "Use no more than 5 focused searches.\n"

        "For each finding, provide the source URL.\n"

        "Do not invent information. "
        "If information is unavailable, state NO DATA FOUND."
    ),

    expected_output=(
        "Startup research report containing findings, "
        "evidence and full source URLs."
    ),

    agent=research_agent,

    context=[task1]
)


# =====================================================
# STEP 10: TASK 3 - VERIFY CLAIMS
# =====================================================

task3 = Task(

    description=(
        "Verify the startup pitch using the extracted claims "
        "and web research.\n\n"

        "STEP 1: INTERNAL FINANCIAL CHECKS\n"

        "Check whether pricing multiplied by customer numbers "
        "agrees with the reported revenue.\n"

        "Check ARR, monthly revenue and growth projections.\n"

        "Show all calculations.\n\n"

        "STEP 2: EXTERNAL VERIFICATION\n"

        "Compare each pitch claim against available web evidence.\n\n"

        "Classify each claim as:\n"
        "VERIFIED\n"
        "CONTRADICTED\n"
        "UNVERIFIED\n\n"

        "Assign confidence levels:\n"
        "HIGH\n"
        "MEDIUM\n"
        "LOW\n\n"

        "Explain the evidence for each decision. "
        "Do not treat missing public information as proof "
        "that a claim is false."
    ),

    expected_output=(
        "Verification report with claim, verdict, confidence, "
        "supporting evidence and financial calculations."
    ),

    agent=verifier,

    context=[task1, task2]
)


# =====================================================
# STEP 11: TASK 4 - WRITE INVESTMENT MEMO
# =====================================================

task4 = Task(

    description=(
        "Prepare a professional investment due diligence memo.\n\n"

        "Include these sections:\n\n"

        "1. Executive Summary\n"
        "2. Company Overview\n"
        "3. Product and Business Model\n"
        "4. Market Opportunity\n"
        "5. Investment Thesis\n"
        "6. Verified Strengths\n"
        "7. Contradicted Claims\n"
        "8. Unverified Claims\n"
        "9. Financial Analysis\n"
        "10. Risk Assessment\n"
        "11. Investment Recommendation\n"
        "12. Next Due Diligence Steps\n"
        "13. Sources and URLs\n\n"

        "Recommendation must be one of:\n"
        "INVEST / PASS / INVESTIGATE\n\n"

        "Cite pitch claims using their pitch sections.\n"
        "Cite web research using full URLs.\n"
        "Include arithmetic for financial contradictions.\n"
        "Do not invent facts or sources."
    ),

    expected_output=(
        "Professional investment due diligence memo "
        "in Markdown format with source URLs."
    ),

    agent=memo_writer,

    context=[task1, task2, task3],

    output_file=str(REPORT_DIR / "investment_memo.md")
)


# =====================================================
# STEP 12: ASSEMBLE CREW
# =====================================================

crew = Crew(

    agents=[
        claims_analyst,
        research_agent,
        verifier,
        memo_writer
    ],

    tasks=[
        task1,
        task2,
        task3,
        task4
    ],

    process=Process.sequential,

    verbose=True
)


# =====================================================
# STEP 13: EXECUTE PIPELINE
# =====================================================

# if __name__ == "__main__":

#     print("\n" + "=" * 60)
#     print("STARTING INVESTMENT DUE DILIGENCE")
#     print("=" * 60)

#     result = crew.kickoff(
#         inputs={
#             "pitch_deck_text": sample_pitch
#         }
#     )

#     print("\n" + "=" * 60)
#     print("INVESTMENT ANALYSIS COMPLETED")
#     print("=" * 60)

#     print("\nFINAL INVESTMENT MEMO:\n")

#     print(result.raw)

#     print("\nReport saved at:")

#     print(REPORT_DIR / "investment_memo.md")

#     if result.token_usage:
#         print("\nToken Usage:")
#         print(result.token_usage)

if __name__ == "__main__":

    print("\nSTARTING INVESTMENT DUE DILIGENCE")

    try:
        result = crew.kickoff(
            inputs={
                "pitch_deck_text": sample_pitch
            }
        )

        print("\nINVESTMENT ANALYSIS COMPLETED")

        # Explicitly save final report
        report_path = REPORT_DIR / "investment_memo.md"

        report_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        report_path.write_text(
            result.raw,
            encoding="utf-8"
        )

        print("\nFINAL INVESTMENT MEMO:")
        print(result.raw)

        print("\nReport successfully saved at:")
        print(report_path.resolve())

        print("\nFile exists:", report_path.exists())

        if result.token_usage:
            print("\nToken Usage:")
            print(result.token_usage)

    except Exception as e:
        print("\nERROR DURING EXECUTION:")
        print(str(e))
        raise
