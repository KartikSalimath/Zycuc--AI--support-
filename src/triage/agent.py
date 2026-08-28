"""
Task 1: Intelligent Ticket Triage Agent Implementation.
Orchestrates preprocessing, KB retrieval, prompt compilation,
LLM structured output generation, and response validation.
"""
from typing import Optional, Dict, Any, List
from src.retrieval import get_retriever, KBRetriever
from src.llm import get_llm_client, LLMClient
from src.triage.schemas import TriageInput, TriageOutput
from src.triage.prompts import (
    TRIAGE_SYSTEM_PROMPT_V1,
    TRIAGE_PROMPT_VERSION,
    format_triage_user_prompt
)
from src.utils.helpers import sanitize_text


class TriageAgent:
    """
    Intelligent Ticket Triage Agent for Zycus Product Support.
    """

    def __init__(
        self,
        retriever: Optional[KBRetriever] = None,
        llm_client: Optional[LLMClient] = None
    ):
        self.retriever = retriever or get_retriever()
        self.llm = llm_client or get_llm_client()
        self.prompt_version = TRIAGE_PROMPT_VERSION

    def triage(
        self,
        input_data: Optional[Any] = None,
        body: Optional[str] = None,
        subject: Optional[str] = None
    ) -> TriageOutput:
        """
        Triage an incoming support ticket. Accepts:
          - TriageInput object
          - Dict with 'subject' and 'body'
          - Plain string arguments (subject="...", body="...")
        """
        # Parse inputs
        if isinstance(input_data, TriageInput):
            subj_val = input_data.subject
            body_val = input_data.body
        elif isinstance(input_data, dict):
            subj_val = input_data.get("subject", "")
            body_val = input_data.get("body", "")
        elif subject is not None and (body is not None or input_data is not None):
            subj_val = subject
            body_val = body if body is not None else str(input_data)
        elif isinstance(input_data, str) and body is not None:
            subj_val = input_data
            body_val = body
        elif isinstance(input_data, str):
            # Single plain text ticket
            lines = input_data.strip().splitlines()
            subj_val = lines[0] if lines else "Support Request"
            body_val = "\n".join(lines[1:]) if len(lines) > 1 else lines[0]
        else:
            raise ValueError("Invalid ticket input format.")

        clean_subj = sanitize_text(subj_val)
        clean_body = sanitize_text(body_val)

        # Combined query for KB retrieval
        query = f"{clean_subj} {clean_body}"
        retrieved_docs = self.retriever.search(query, top_k=3)

        # Format retrieved KB snippets
        kb_snippets_list: List[str] = []
        for idx, doc in enumerate(retrieved_docs, 1):
            snippet_str = (
                f"[Doc {idx}] Path: {doc['doc_path']} | Title: {doc['title']}\n"
                f"Content / Snippet:\n{doc['snippet']}\n"
            )
            kb_snippets_list.append(snippet_str)

        kb_context_str = "\n".join(kb_snippets_list)

        # Prepare prompts
        user_prompt = format_triage_user_prompt(
            subject=clean_subj,
            body=clean_body,
            kb_context_snippets=kb_context_str
        )

        # Generate structured output via LLM
        triage_result: TriageOutput = self.llm.generate_structured(
            prompt=user_prompt,
            response_schema=TriageOutput,
            system_prompt=TRIAGE_SYSTEM_PROMPT_V1,
            temperature=0.0
        )

        # Post-validation fallback: ensure valid KB document reference exists or preserve N/A
        valid_paths = [d.doc_path for d in self.retriever.docs]
        if triage_result.knowledge_base_document not in valid_paths:
            if triage_result.knowledge_base_document in ["N/A", "None", "", "N/A (No matching KB document found)"]:
                triage_result.knowledge_base_document = "N/A"
            elif triage_result.known_issue and retrieved_docs:
                triage_result.knowledge_base_document = retrieved_docs[0]["doc_path"]
            elif not triage_result.known_issue:
                triage_result.knowledge_base_document = "N/A"
            elif retrieved_docs:
                triage_result.knowledge_base_document = retrieved_docs[0]["doc_path"]

        return triage_result


# Convenience functional interface
_global_triage_agent: Optional[TriageAgent] = None


def triage_ticket(subject: str, body: str) -> TriageOutput:
    """Run triage on a support ticket."""
    global _global_triage_agent
    if _global_triage_agent is None:
        _global_triage_agent = TriageAgent()
    return _global_triage_agent.triage({"subject": subject, "body": body})
