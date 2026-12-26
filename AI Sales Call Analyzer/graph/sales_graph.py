from langgraph.graph import StateGraph, START, END
from graph.state import SalesCallState
from agents.student_agent import run_student_agent
from agents.caller_agent import run_caller_agent
from agents.objection_agent import run_objection_agent
from agents.conversion_agent import run_conversion_agent
from agents.report_agent import run_report_agent

def build_sales_graph():
    workflow = StateGraph(SalesCallState)

    workflow.add_node("student_analysis", run_student_agent)
    workflow.add_node("caller_analysis", run_caller_agent)
    workflow.add_node("objection_analysis", run_objection_agent)
    workflow.add_node("conversion_strategy", run_conversion_agent)
    workflow.add_node("final_report", run_report_agent)

    workflow.add_edge(START, "student_analysis")
    workflow.add_edge("student_analysis", "caller_analysis")
    workflow.add_edge("caller_analysis", "objection_analysis")
    workflow.add_edge("objection_analysis", "conversion_strategy")
    workflow.add_edge("conversion_strategy", "final_report")
    workflow.add_edge("final_report", END)

    return workflow.compile()
