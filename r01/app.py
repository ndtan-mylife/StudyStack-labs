"""Lab R01: real embeddings, real Postgres, Vietnamese questions. Three things here are yours: MODEL, SETUP and search()."""
from functools import cache

from fastembed import TextEmbedding
from fastembed.common.model_description import ModelSource, PoolingType

# Task 1. "multilingual" in a name proves nothing: measure. All three give 384 numbers, so the table fits each of them.
MODELS = {
    "english": "BAAI/bge-small-en-v1.5",  # 70 MB
    "minilm": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",  # 220 MB, many languages
    "e5": "Xenova/multilingual-e5-small",  # 120 MB squeezed to 8 bits, many languages
}
TextEmbedding.add_custom_model(model=MODELS["e5"], pooling=PoolingType.MEAN, normalization=True, sources=ModelSource(hf=MODELS["e5"]), dim=384, model_file="onnx/model_quantized.onnx")
MODEL = MODELS["english"]

# Task 2. SQL the owner of the table runs once, after the documents are in: indexes, and the fence between companies.
SETUP = """
"""


@cache
def _model():
    return TextEmbedding(MODEL)


def embed(texts):
    return [v.tolist() for v in _model().embed(list(texts))]


def search(conn, tenant, question, k=5):
    """The ids of the k best passages for this company, best first.

    conn signs in as r01_app, a role that only reads. A vector goes into SQL as text: str(embed([question])[0]) with ::vector.
    """
    # Task 3: other companies' passages come back too, and codes such as E-204 are often missed
    rows = conn.execute("SELECT id FROM docs ORDER BY v <=> %s::vector LIMIT %s", (str(embed([question])[0]), k)).fetchall()
    return [r[0] for r in rows]
