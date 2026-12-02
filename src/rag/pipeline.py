
from .analyzer import analyze_ticket
from .retriever import retrieve_documents, build_context
from .generator import generate_resolution


# COMPLETE RAG PIPELINE
def run_rag_pipeline(ticket, severity):

    # STEP 1: Ticket Analysis
    analysis = analyze_ticket(ticket, severity)

    analyzed_ticket = analysis["query"]

    # STEP 2: Knowledge Base Retrieval
    retrieved_docs = retrieve_documents(
        analyzed_ticket,
        top_k=3
    )

    # STEP 3: Context Augmentation
    context = build_context(retrieved_docs)

    # STEP 4: Resolution Generation
    result = generate_resolution(
        ticket,
        retrieved_docs
    )

    # Workflow execution status
    workflow_status = [
        {
            "name": "Ticket Analysis",
            "status": "Completed",
            "detail": (
                f"Ticket analyzed. Extracted keywords: "
                f"{', '.join(analysis['keywords'])}"
                if analysis["keywords"]
                else "Ticket analyzed. No predefined keywords identified."
            )
        },
        {
            "name": "Knowledge Retrieval",
            "status": "Completed" if retrieved_docs else "No Match",
            "detail": (
                f"{len(retrieved_docs)} relevant document(s) retrieved."
                if retrieved_docs
                else "No relevant knowledge-base documents found."
            )
        },
        {
            "name": "Context Augmentation",
            "status": "Completed" if context else "Skipped",
            "detail": (
                "Retrieved knowledge combined into context."
                if context
                else "Context could not be built because no documents matched."
            )
        },
        {
            "name": "Resolution Generation",
            "status": "Completed",
            "detail": (
                "Knowledge-based troubleshooting response generated."
                if retrieved_docs
                else "Human-support fallback response generated."
            )
        }
    ]

    return {
        "response": result["response"],
        "steps": result["steps"],
        "sources": result["sources"],
        "retrieved_docs": retrieved_docs,
        "context": context,
        "workflow_status": workflow_status,
        "analysis": analysis
    }
