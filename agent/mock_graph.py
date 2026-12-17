
from langgraph.graph import StateGraph, START, END

from agent.state import LaptopSetupState
from agent.mock_nodes import (
    mock_detection_node,
    mock_planning_node,
    mock_approval_node,
    mock_installation_node,
    mock_verification_node,
    mock_final_report_node,
)


def route_after_mock_detection(state: LaptopSetupState) -> str:
    if state.get("detection_status") == "detection_completed":
        return "ready"

    return "blocked"


def route_after_mock_planning(state: LaptopSetupState) -> str:
    if state.get("workflow_status") == "planning_completed":
        return "ready"

    return "blocked"


def route_after_mock_approval(state: LaptopSetupState) -> str:
    if state.get("approval_status") == "approved":
        return "approved"

    return "blocked"


workflow = StateGraph(LaptopSetupState)

workflow.add_node("mock_detection", mock_detection_node)
workflow.add_node("mock_planning", mock_planning_node)
workflow.add_node("mock_approval", mock_approval_node)
workflow.add_node("mock_installation", mock_installation_node)
workflow.add_node("mock_verification", mock_verification_node)
workflow.add_node("mock_final_report", mock_final_report_node)

workflow.add_edge(START, "mock_detection")

workflow.add_conditional_edges(
    "mock_detection",
    route_after_mock_detection,
    {
        "ready": "mock_planning",
        "blocked": "mock_final_report",
    },
)

workflow.add_conditional_edges(
    "mock_planning",
    route_after_mock_planning,
    {
        "ready": "mock_approval",
        "blocked": "mock_final_report",
    },
)

workflow.add_conditional_edges(
    "mock_approval",
    route_after_mock_approval,
    {
        "approved": "mock_installation",
        "blocked": "mock_final_report",
    },
)

workflow.add_edge("mock_installation", "mock_verification")
workflow.add_edge("mock_verification", "mock_final_report")
workflow.add_edge("mock_final_report", END)

mock_graph = workflow.compile()


if __name__ == "__main__":
    print("Mock Smart Laptop Setup Agent compiled successfully.")

    print("\nRegistered mock workflow nodes:")
    for node_name in workflow.nodes:
        print(f"- {node_name}")
