import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from nltk.tokenize import sent_tokenize
from nltk import download

download('punkt_tab')
model = SentenceTransformer('all-MiniLM-L6-v2')

def sentence_chunk_text(text, max_sentences=5):
    """
    Splits text into chunks based on sentence boundaries.
    Each chunk contains up to max_sentences sentences.
    
    :param text: The input text to split.
    :param max_sentences: Maximum number of sentences per chunk.
    :return: List of text chunks.
    """
    # Use nltk to split text into sentences
    sentences = sent_tokenize(text)

    print("split into sentences" + str(sentences))
    
    chunks = []
    current_chunk = []
    for sentence in sentences:
        current_chunk.append(sentence)
        # If we've reached the maximum number of sentences, finalize this chunk.
        if len(current_chunk) >= max_sentences:
            chunks.append(" ".join(current_chunk))
            current_chunk = []
    # Add any remaining sentences as a final chunk.
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    return chunks

def build_faiss_index(chunks):
    """
    Build a FAISS index from the provided text chunks.\n
    :param chunks: List of text chunks.\n
    :return: FAISS index and the list of chunks.
    """
    embeddings = model.encode(chunks, convert_to_numpy=True)
    
    faiss.normalize_L2(embeddings)
    
    dim = embeddings.shape[1]
    
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)
    return index, chunks

def search_index(query, index, chunks, top_k=5):
    """
    Search the FAISS index with a query and return the top k matching chunks.\n
    :param query: Query text.\n
    :param index: FAISS index.\n
    :param chunks: List of chunks corresponding to the index.\n
    :param top_k: Number of top results to return.\n
    :return: List of (score, chunk) tuples.
    """
    query_embedding = model.encode([query], convert_to_numpy=True)
    faiss.normalize_L2(query_embedding)
    scores, indices = index.search(query_embedding, top_k)
    results = [(scores[0][i], chunks[indices[0][i]]) for i in range(top_k)]
    return results

def extract_relevant_quotes(document_text, prompt : str):    
    chunks = sentence_chunk_text(document_text, max_sentences=2)

    index, chunks = build_faiss_index(chunks)

    #prompt to grab the quotes 
    relevant_quotes = search_index(prompt, index, chunks, top_k=5)

    result = []

    for score, chunk in relevant_quotes:
        result.append(chunk)

    return result
