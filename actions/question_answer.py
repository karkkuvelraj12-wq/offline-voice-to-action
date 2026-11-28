from actions.document_reader import extract_text
from planner.llm import answer_from_context

_cached_document_path = None
_cached_document_text = None
_conversation_history = []


def load_document_context(file_path):

    global _cached_document_path
    global _cached_document_text
    global _conversation_history

    if (
        _cached_document_path == file_path
        and _cached_document_text is not None
    ):
        print("\nUsing cached document context...")
        return _cached_document_text

    print("\nReading document...")

    document_text = extract_text(file_path)

    if not document_text.strip():
        return None

    # New document: reset conversation history
    _cached_document_path = file_path
    _cached_document_text = document_text
    _conversation_history = []

    return document_text


def answer_document_question(file_path, question):

    global _conversation_history

    document_text = load_document_context(file_path)

    if not document_text:

        return {
            "success": False,
            "answer": "I couldn't extract text from this document."
        }

    print("\nSending document context to local LLM...")

    result = answer_from_context(
        question=question,
        screen_text=document_text,
        conversation_history=_conversation_history
    )

    if not result.get("success"):

        return {
            "success": False,
            "answer": result.get(
                "error",
                "LLM answering failed."
            )
        }

    answer = result.get("answer", "")
    basis = result.get("basis", "unknown")

    # Store the conversation turn
    _conversation_history.append({
        "question": question,
        "answer": answer,
        "basis": basis
    })

    # Keep recent history bounded
    _conversation_history = _conversation_history[-6:]

    return {
        "success": True,
        "answer": answer,
        "basis": basis
    }