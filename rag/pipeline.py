from rag.retrieval import search_similar_chunks
from rag.generation import generate_answer
from rag.query_rewriting import rewrite_question
from rag.metadata_classifier import classify_query

def run_rag_pipeline(question: str,history: list = None): 

    # Rewriting the question using conversation history
    rewritten_question=rewrite_question(question,history)

    # Identify category and subcategory
    metadata=classify_query(rewritten_question)

    # Retrieve chunks using metadata filters
    retrieved_chunks=search_similar_chunks(
        rewritten_question,
        top_k=3,
        category=metadata["category"],
        subcategory=metadata["subcategory"]
    )

    #apply similarity  threshold
    relevant_chunks=[
        chunk for chunk in retrieved_chunks
        if chunk.distance<=0.60
    ]

    if not relevant_chunks:
        return "I don't have enough information to answer this question."

    answer=generate_answer(
        question,relevant_chunks,history
    )


    

    return answer

if __name__ == "__main__":

    questions = [
        "Why is DNS resolution failing?"
    ]

    for question in questions:
        print("\nQuestion:", question)

        answer = run_rag_pipeline(question)

        print("\nAnswer:", answer)
        print("=" * 70)