from __future__ import annotations

import importlib
import logging
import os
from typing import Any

from config.settings import settings


logger = logging.getLogger(__name__)


class RAGService:
    """Chroma/FAISS-backed retrieval service.

    Uses local open embeddings and local vector stores only.
    """

    def __init__(self) -> None:
        self._embeddings: Any | None = None
        self._provider = settings.vector_store_provider.strip().lower()
        self._store: Any | None = None
        self._active_provider: str = "memory"
        self._initialized = False
        self._memory_documents: list[Any] = []
        self._embeddings_cls: Any | None = None
        self._chroma_cls: Any | None = None
        self._faiss_cls: Any | None = None
        self._document_cls: Any | None = None

    def _load_optional_backends(self) -> None:
        if self._embeddings_cls and self._faiss_cls:
            return

        try:
            hf_mod = importlib.import_module("langchain_huggingface")
            self._embeddings_cls = getattr(hf_mod, "HuggingFaceEmbeddings")
        except Exception:
            try:
                hf_mod = importlib.import_module("langchain_community.embeddings")
                self._embeddings_cls = getattr(hf_mod, "HuggingFaceEmbeddings")
            except Exception:
                self._embeddings_cls = None

        try:
            chroma_mod = importlib.import_module("langchain_chroma")
            self._chroma_cls = getattr(chroma_mod, "Chroma")
        except Exception:
            try:
                chroma_mod = importlib.import_module("langchain_community.vectorstores")
                self._chroma_cls = getattr(chroma_mod, "Chroma")
            except Exception:
                self._chroma_cls = None

        try:
            faiss_mod = importlib.import_module("langchain_community.vectorstores")
            self._faiss_cls = getattr(faiss_mod, "FAISS")
        except Exception:
            self._faiss_cls = None

        try:
            doc_mod = importlib.import_module("langchain_core.documents")
            self._document_cls = getattr(doc_mod, "Document")
        except Exception:
            self._document_cls = None

    def _ensure_embeddings(self) -> Any | None:
        self._load_optional_backends()
        if self._embeddings_cls is None:
            return None
        if self._embeddings is None:
            self._embeddings = self._embeddings_cls(model_name=settings.embedding_model)
        return self._embeddings

    def initialize(self) -> None:
        if self._initialized:
            return

        self._load_optional_backends()

        if not self._embeddings_cls or not self._faiss_cls:
            logger.warning("Vector backends not installed. Using lexical in-memory fallback.")
            self._active_provider = "memory"
            self._store = None
            self._initialized = True
            return

        provider = self._provider if self._provider in {"chroma", "faiss"} else "faiss"

        if provider == "chroma" and self._chroma_cls is not None:
            try:
                embeddings = self._ensure_embeddings()
                if embeddings is None:
                    raise RuntimeError("Embeddings backend unavailable")

                self._store = self._chroma_cls(
                    collection_name=settings.rag_collection_name,
                    embedding_function=embeddings,
                    persist_directory=settings.chroma_path,
                )
                self._active_provider = "chroma"
                self._initialized = True
                return
            except Exception as ex:
                logger.warning("Chroma initialization failed. Falling back to FAISS. Error: %s", ex)

        try:
            embeddings = self._ensure_embeddings()
            if embeddings is None:
                raise RuntimeError("Embeddings backend unavailable")

            self._store = self._faiss_cls.load_local(
                settings.faiss_path,
                embeddings,
                allow_dangerous_deserialization=True,
            )
            self._active_provider = "faiss"
        except Exception as ex:
            logger.info("FAISS index not found or unreadable. A new index will be created on first ingest. Details: %s", ex)
            try:
                # FAISS will be created lazily on first ingest if embeddings are available.
                embeddings = self._ensure_embeddings()
                if embeddings is None:
                    raise RuntimeError("Embeddings backend unavailable")
                self._active_provider = "faiss"
                self._store = None
            except Exception as embed_ex:
                logger.warning("Embeddings unavailable. Using lexical in-memory fallback. Error: %s", embed_ex)
                self._active_provider = "memory"
                self._store = None

        self._initialized = True

    def _ensure_initialized(self) -> None:
        if not self._initialized:
            self.initialize()

    def _to_documents(self, documents: list[dict[str, Any]]) -> list[Any]:
        normalized: list[Any] = []
        for item in documents:
            content = str(item.get("content") or item.get("text") or "").strip()
            if not content:
                continue

            metadata = {
                "topic": str(item.get("topic", "")).strip(),
                "section": str(item.get("section", "")).strip(),
                "title": str(item.get("title", "")).strip(),
                "url": str(item.get("url", "")).strip(),
                "source": str(item.get("source", "generated")).strip(),
            }

            if self._document_cls is not None:
                normalized.append(self._document_cls(page_content=content, metadata=metadata))
            else:
                normalized.append({"page_content": content, "metadata": metadata})
        return normalized

    @staticmethod
    def _doc_content(doc: Any) -> str:
        if hasattr(doc, "page_content"):
            return str(doc.page_content)
        if isinstance(doc, dict):
            return str(doc.get("page_content", ""))
        return str(doc)

    def _lexical_fallback(self, topic: str, section: str, k: int) -> list[str]:
        query_terms = set(f"{topic} {section}".lower().split())
        scored: list[tuple[int, str]] = []

        for doc in self._memory_documents:
            text = self._doc_content(doc)
            tokens = set(text.lower().split())
            score = len(query_terms.intersection(tokens))
            if score > 0:
                scored.append((score, text))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [text for _, text in scored[:k]]

    async def retrieve_context(self, topic: str, section: str, k: int = 4) -> list[str]:
        self._ensure_initialized()

        query = f"{topic} {section}"
        top_k = max(1, k or settings.rag_top_k)

        if self._active_provider == "memory" or not self._store:
            return self._lexical_fallback(topic=topic, section=section, k=top_k)

        try:
            docs = self._store.similarity_search(query, k=top_k)
            contents = [self._doc_content(doc) for doc in docs if self._doc_content(doc)]
            if contents:
                return contents
        except Exception as ex:
            logger.warning("Vector retrieval failed, using lexical fallback. Error: %s", ex)

        return self._lexical_fallback(topic=topic, section=section, k=top_k)

    async def ingest_documents(self, documents: list[dict[str, Any]]) -> None:
        self._ensure_initialized()
        prepared_docs = self._to_documents(documents)
        if not prepared_docs:
            return

        # Always retain lightweight in-memory fallback context.
        self._memory_documents.extend(prepared_docs)

        if self._active_provider == "memory":
            return

        try:
            if self._active_provider == "faiss":
                if self._store is None:
                    embeddings = self._ensure_embeddings()
                    if embeddings is None or self._faiss_cls is None:
                        self._active_provider = "memory"
                        return
                    self._store = self._faiss_cls.from_documents(prepared_docs, embeddings)
                else:
                    self._store.add_documents(prepared_docs)
                os.makedirs(settings.faiss_path, exist_ok=True)
                self._store.save_local(settings.faiss_path)
                return

            # Chroma persists to disk in the configured persist directory.
            if self._store is None:
                embeddings = self._ensure_embeddings()
                if embeddings is None or self._chroma_cls is None:
                    self._active_provider = "memory"
                    return
                self._store = self._chroma_cls(
                    collection_name=settings.rag_collection_name,
                    embedding_function=embeddings,
                    persist_directory=settings.chroma_path,
                )
            self._store.add_documents(prepared_docs)
        except Exception as ex:
            logger.warning("Vector ingest failed; using lexical fallback only. Error: %s", ex)
            self._active_provider = "memory"
