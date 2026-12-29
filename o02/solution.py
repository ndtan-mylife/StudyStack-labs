"""An assistant that answers four questions. Run: python o02/solution.py   Traces: http://127.0.0.1:56686"""
import hashlib
import os

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from steps import ASKS, generate, rerank, search

SERVICE = "lab-o02"
tracer = trace.get_tracer("assistant")
SALT = os.environ.get("USER_SALT", "only-for-this-lab").encode()  # without a secret, anyone can hash a list of addresses and compare


def answer(qid):
    question, email = ASKS[qid]
    with tracer.start_as_current_span("answer") as span:
        span.set_attribute("question.id", qid)
        span.set_attribute("user.hash", hashlib.sha256(SALT + email.encode()).hexdigest()[:12])  # the same person, without saying who
        with tracer.start_as_current_span("search") as s:
            found = search(qid)
            s.set_attribute("docs", found)
        with tracer.start_as_current_span("rerank") as s:
            best = rerank(qid, found)
            s.set_attribute("docs", best)
        try:
            with tracer.start_as_current_span("generate") as s:  # an exception that leaves this block marks the span as failed
                text, used = generate(qid, best)
                s.set_attribute("gen_ai.usage.input_tokens", used["input"])
                s.set_attribute("gen_ai.usage.output_tokens", used["output"])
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
