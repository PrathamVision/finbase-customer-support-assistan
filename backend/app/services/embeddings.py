from functools import lru_cache
from fastembed import TextEmbedding
from .. import config

@lru_cache(maxsize=1)
def _model():
    return TextEmbedding(config.EMBED_MODEL, cache_dir=str(config.BASE / ".model_cache"))

def embed(texts: list[str]) -> list[list[float]]:
    return [v.tolist() for v in _model().embed(texts)]
