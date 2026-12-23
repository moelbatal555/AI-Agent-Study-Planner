from functools import lru_cache

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from config import CHROMA_DIR, CHUNK_OVERLAP, CHUNK_SIZE, DATA_DIR, EMBEDDING_MODEL, TOP_K


@lru_cache(maxsize=1)
def store():
    return Chroma(
        collection_name="lectures",
        embedding_function=HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL),
        persist_directory=str(CHROMA_DIR),
    )


def load_documents():
    docs = []
    for path in sorted(DATA_DIR.iterdir()):
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            for number, page in enumerate(PdfReader(path).pages, 1):
                docs.append(Document(page_content=page.extract_text() or "", metadata={"source": path.name, "page": number}))
        elif suffix in {".md", ".txt"}:
            docs.append(Document(page_content=path.read_text(encoding="utf-8", errors="ignore"), metadata={"source": path.name}))
    for doc in docs:
        doc.page_content = "\n".join(" ".join(line.split()) for line in doc.page_content.splitlines()).strip()
    return [d for d in docs if d.page_content]


def build_index():
    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    chunks = splitter.split_documents(load_documents())
    if not chunks:
        raise ValueError("No readable documents in the data folder.")
    counts = {}
    for chunk in chunks:
        source = chunk.metadata["source"]
        counts[source] = counts.get(source, 0) + 1
        chunk.metadata["chunk"] = counts[source]
    store().reset_collection()
    store().add_documents(chunks)
    return len(chunks)


def search(query):
    if not store().get(limit=1)["ids"]:
        build_index()
    names = {m["source"] for m in store().get(include=["metadatas"])["metadatas"]}
    stems = {n: n.rsplit(".", 1)[0].lower() for n in names}
    wanted = next((n for n, s in stems.items() if s in query.lower() and any(c.isdigit() for c in s)), None)
    results = store().similarity_search(query, k=TOP_K, filter={"source": wanted} if wanted else None)
    blocks = []
    for doc in results:
        meta = doc.metadata
        page = f", page {meta['page']}" if "page" in meta else ""
        blocks.append(f"[{meta['source']}{page}, chunk {meta['chunk']}]\n{doc.page_content}")
    return "\n\n".join(blocks) or "No relevant lecture content found."
