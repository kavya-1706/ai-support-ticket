import json
from pathlib import Path
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import ChatOllama
import os

PROJECT_DIR = Path(__file__).resolve().parent
FAQ_PATH = PROJECT_DIR / "scraped_faqs.json"

# load faqs.json file
# create the vector store 
# LangChain setup
def build_rag():

    # load faqs.json file
    with open(FAQ_PATH, "r", encoding="utf-8") as file:
        faqs = json.load(file)
    if not faqs:
        raise ValueError("faqs.json is empty. Add at least one FAQ.")

    # embeddings
    # vector store
    documents =[]
    for faq in faqs:
        documents.append(
            Document(
                page_content=(f"Question: {faq['question']}\n"
                    f"Answer: {faq['answer']}"),
                metadata={"id": faq["id"],"source": faq["source"],},
            )
        )

    embedding_model =HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    vector_store=InMemoryVectorStore.from_documents(documents=documents,embedding=embedding_model,)

    # prompt
    prompt=ChatPromptTemplate.from_template(
        """
You are a banking support assistant.

Answer the user's question using only the FAQ below.
If the FAQ does not contain enough information to answer the question,
say: "I don't know based on the available FAQ."

Do not add information that is not in the FAQ.

FAQ:
{context}

User's question:
{question}
"""
    )

    # local LLM- Ollama
    llm=ChatOllama(model="gemma3:1b",temperature=0,base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"))
    chain=prompt | llm | StrOutputParser()

    return vector_store,chain

# retrieving closest FAQ
# generating response from Ollama
def answer_question(question, vector_store, chain):

    # similarity score between prompt and documents
    results=vector_store.similarity_search_with_score(question, k=1)
    document, score=results[0]

    answer=chain.invoke({"context": document.page_content, "question": question,})

    # return response, retrieved closest faq and source, and similarity score
    return {
        "suggested_answer": answer,
        "retrieved_faq": document.page_content,
        "source": document.metadata["source"],
        "similarity_score": round(float(score), 3),
    }