from rag.indexer import FilingIndexer

_indexer = FilingIndexer()


def get_indexer() -> FilingIndexer:
    return _indexer
