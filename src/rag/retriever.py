
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class KnowledgeRetriever:

    def __init__(self, documents):

        self.documents = documents

        self.texts = [
            doc["title"] + " " + doc["content"]
            for doc in documents
        ]

        self.vectorizer = TfidfVectorizer(
            stop_words="english"
        )

        self.document_vectors = self.vectorizer.fit_transform(
            self.texts
        )

    
    def search(self, query, top_k=3):

        MIN_RELEVANCE = 0.30

        query_vector = self.vectorizer.transform([query])

        scores = cosine_similarity(
            query_vector,
            self.document_vectors
        )[0]

        ranked_indices = scores.argsort()[::-1]

    # Keep only documents meeting the minimum relevance threshold
        relevant_indices = [
            index for index in ranked_indices
            if scores[index] >= MIN_RELEVANCE
        ][:top_k]

        results = []

        for index in relevant_indices:

            results.append({
                "id": self.documents[index]["id"],
                "title": self.documents[index]["title"],
                "category": self.documents[index]["category"],
                "content": self.documents[index]["content"],
                "score": float(scores[index])
            })

        return results



# Load enterprise knowledge base
df = pd.read_csv("data/processed/knowledge_base.csv")

knowledge_base = df.to_dict(orient="records")

# Initialize retriever
retriever = KnowledgeRetriever(knowledge_base)


def retrieve_documents(ticket, top_k=3):

    return retriever.search(ticket, top_k)


def build_context(results):

    context = ""

    for result in results:

        context += f"""
Knowledge Base Article:
ID: {result['id']}
Title: {result['title']}
Category: {result['category']}
Relevance: {result['score']:.2f}

{result['content']}

------------------------------
"""

    return context


def retrieve_solution(ticket):

    results = retrieve_documents(ticket)

    if not results:
        return "No matching solution found. Escalate to human support."

    return ";".join(
        doc["content"] for doc in results
    )
