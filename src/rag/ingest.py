"""Ingestão do manual técnico em PDF para banco vetorial FAISS — Etapa 2.

Passos esperados (Etapa 2):
1. Carregar `data/raw/netgear_r7000_manual.pdf` com PyPDFLoader.
2. Dividir em chunks com RecursiveCharacterTextSplitter (ex.: chunk_size=800, chunk_overlap=150).
3. Gerar embeddings com FastEmbedEmbeddings (`settings.EMBEDDING_MODEL`).
4. Salvar índice FAISS em `settings.vectorstore_path`.
"""


def build_vectorstore() -> int:
    """TODO (Etapa 2): Ler PDF, gerar chunks + embeddings e salvar índice FAISS localmente."""
    raise NotImplementedError("TODO (Etapa 2): Implementar build_vectorstore em src/rag/ingest.py")


def main() -> None:
    build_vectorstore()


if __name__ == "__main__":
    main()
