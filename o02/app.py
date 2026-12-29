"""An assistant that answers four questions. Run: python o02/app.py   Traces: http://127.0.0.1:56686"""
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from steps import ASKS, generate, rerank, search

SERVICE = "lab-o02"
tracer = trace.get_tracer("assistant")


def answer(qid):
    question, email = ASKS[qid]
    # TODO task 1: one trace per question. A parent span named "answer", and inside it "search", "rerank" and "generate"
    # TODO task 2: write what each step gave back: `docs` on search and rerank, gen_ai.usage.input_tokens and gen_ai.usage.output_tokens on generate
    # TODO task 3: mark the span as failed when the model fails, and keep the e-mail address out of the trace
    with tracer.start_as_current_span("answer") as span:
        span.set_attribute("question.id", qid)
        span.set_attribute("user", email)
        found = search(qid)
        best = rerank(qid, found)
        try:
            text, used = generate(qid, best)
        except TimeoutError:
            text = "Sorry, please try again."
        return text


def main(service=SERVICE):
    provider = TracerProvider(resource=Resource.create({"service.name": service}))
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint="http://127.0.0.1:54318/v1/traces")))
    trace.set_tracer_provider(provider)
    for qid, (question, _) in ASKS.items():
        print(f"{qid} {question} → {answer(qid)}")
    provider.shutdown()  # send what is still waiting


if __name__ == "__main__":
    main()
