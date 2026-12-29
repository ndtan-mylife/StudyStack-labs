"""One way to pass. Look only after you have tried."""
import re
from functools import cache

from fastembed import TextEmbedding
from fastembed.common.model_description import ModelSource, PoolingType

MODELS = {
    "english": "BAAI/bge-small-en-v1.5",  # 70 MB
    "minilm": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",  # 220 MB, many languages
    "e5": "Xenova/multilingual-e5-small",  # 120 MB squeezed to 8 bits, many languages
}
TextEmbedding.add_custom_model(model=MODELS["e5"], pooling=PoolingType.MEAN, normalization=True, sources=ModelSource(hf=MODELS["e5"]), dim=384, model_file="onnx/model_quantized.onnx")
MODEL = MODELS["e5"]  # right for 18 of the 24 everyday questions; minilm 15, english 7

SETUP = """
CREATE INDEX ON docs (tenant);                           -- a small company: read its rows, sort them exactly
CREATE INDEX ON docs USING hnsw (v vector_cosine_ops);   -- a big one: walk the graph
ALTER TABLE docs ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_rows ON docs FOR SELECT TO r01_app USING (tenant = current_setting('app.tenant', true)::int);
ANALYZE docs;
"""


@cache
def _model():
    return TextEmbedding(MODEL)


def embed(texts):
    return [v.tolist() for v in _model().embed(list(texts))]


def search(conn, tenant, question, k=5):
    codes = re.findall(r"\b[A-Z]{1,4}-\d+\b", question)  # vectors blur E-204 and E-240 together: match codes letter by letter
    with conn.transaction():
        conn.execute("SELECT set_config('app.tenant', %s, true)", (str(tenant),))  # true = gone when the transaction ends
        exact = conn.execute("SELECT id FROM docs WHERE tenant = %s AND body LIKE ANY(%s) LIMIT %s", (tenant, [f"%{c}%" for c in codes], k)).fetchall() if codes else []
        near = conn.execute("SELECT id FROM docs WHERE tenant = %s ORDER BY v <=> %s::vector LIMIT %s", (tenant, str(embed([question])[0]), k)).fetchall()
    return list(dict.fromkeys(r[0] for r in exact + near))[:k]
