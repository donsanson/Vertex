from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


class FilingIndexer:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},
        )
        self.vector_store = None
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=100
        )

    def index(self, texts: list[dict]):
        """Index a list of {content, ticker, source} dicts into FAISS."""
        docs = []
        for item in texts:
            chunks = self.splitter.split_text(item["content"])
            for chunk in chunks:
                docs.append(
                    Document(
                        page_content=chunk,
                        metadata={"ticker": item["ticker"], "source": item["source"]},
                    )
                )

        if docs:
            self.vector_store = FAISS.from_documents(docs, self.embeddings)

    def retrieve(self, query: str, k: int = 4) -> str:
        """Retrieve top-k relevant chunks for a query."""
        if not self.vector_store:
            return "No documents indexed yet."
        results = self.vector_store.similarity_search(query, k=k)
        return "\n\n".join(
            [f"[{r.metadata.get('source', 'doc')}]: {r.page_content}" for r in results]
        )
