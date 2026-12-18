
from langgraph.graph import StateGraph, START, END

from agent.state import LaptopSetupState
from agent.nodes import (
    system_info_node,
    system_validation_node,
    software_detection_node,
    installation_planning_node,
    installation_approval_node,
    software_installation_node,
    installation_verification_node,
    real_final_report_node,
)


def route_after_system_validation(state: LaptopSetupState) -> str:
    if state.get("workflow_status") == "system_ready":
        return "ready"
    return "not_ready"


def route_after_detection(state: LaptopSetupState) -> str:
    if state.get("workflow_status") == "failed":
        return "error"
    return "success"


def route_after_planning(state: LaptopSetupState) -> str:
    if state.get("workflow_status") == "failed":
        return "error"
    return "success"


def route_after_approval(state: LaptopSetupState) -> str:
    approval_status = state.get("approval_status")

    if approval_status == "approved":
        return "approved"
    if approval_status == "not_required":
        return "not_required"
    if approval_status == "rejected":
        return "rejected"
    return "error"


workflow = StateGraph(LaptopSetupState)

workflow.add_node("system_info", system_info_node)
workflow.add_node("system_validation", system_validation_node)
workflow.add_node("software_detection", software_detection_node)
workflow.add_node("installation_planning", installation_planning_node)
workflow.add_node("approval", installation_approval_node)
workflow.add_node("installation", software_installation_node)
workflow.add_node("verification", installation_verification_node)
workflow.add_node("final_report", real_final_report_node)

workflow.add_edge(START, "system_info")
workflow.add_edge("system_info", "system_validation")

workflow.add_conditional_edges(
    "system_validation",
    route_after_system_validation,
    {
        "ready": "software_detection",
        "not_ready": "final_report",
    },
)

workflow.add_conditional_edges(
    "software_detection",
    route_after_detection,
    {
        "success": "installation_planning",
        "error": "final_report",
    },
)

workflow.add_conditional_edges(
    "installation_planning",
    route_after_planning,
    {
        "success": "approval",
        "error": "final_report",
    },
)

workflow.add_conditional_edges(
    "approval",
    route_after_approval,
    {
        "approved": "installation",
        "rejected": "final_report",
        "not_required": "final_report",
        "error": "final_report",
    },
)

workflow.add_edge("installation", "verification")
workflow.add_edge("verification", "final_report")
workflow.add_edge("final_report", END)

graph = workflow.compile()


if __name__ == "__main__":
    print("Smart Laptop Setup Agent graph compiled successfully.")
    print("\nRegistered workflow nodes:")

    for node_name in workflow.nodes:
        print(f"- {node_name}")
