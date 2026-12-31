# Document RAG & conversational agents · LangChain / LangGraph

A portfolio project derived from four submitted Master's AI exercises (UDIT, 2026): source-aware document retrieval, intent routing and structured filters, conversation memory, and a simulated shop agent.

**Original coursework authors:** María Tocado Murillo and María Fernanda Martínez García.

## Portfolio structure

- `notebooks/`: historical submitted solutions, code cells only, without outputs or original course data; adapted for synthetic fixtures.
- `src/documents.py`: dependency-free document ingestion with source metadata.
- `src/core.py`: strict structured filter validation, session-scoped memory and simulated inventory.
- `src/integration.py`: optional LangChain/Qdrant retrieval and grounded answer generation.
- `src/graph.py`: deterministic simulated conversation state machine and optional LangGraph adapter.
- `examples/data/`: entirely fictional replacement data; the old filenames are retained solely for notebook compatibility.
- `tests/`: 13 offline tests.
- [Engineering review](docs/engineering-review.md): limitations and changes compared with the historical implementation.

## Offline demonstration

From the repository root, with Python 3.11+:

```bash
python -m unittest discover -s tests -v
python -m examples.demo
```

This demo neither accesses the internet nor charges a payment. It simulates an order and does not send an email.

## Optional integrations

Use an isolated Python environment. The requirements files reflect historical integration versions, not a verified lockfile. Full dependency resolution has not been tested.

```bash
python -m pip install -r requirements-historical.txt
python -m jupyterlab
```

Set `GROQ_API_KEY` through your environment, without committing it; set `DATA_DIR` to the absolute path of `examples/data` if working outside the root. The historical notebooks use Groq and HuggingFace model downloads; these are optional, external calls can incur costs and should only be used with synthetic or authorized data. Their original example queries may not match the fictional replacement data.

## Validation scope

All 13 offline tests passed on synthetic inputs. All recovered notebook code cells were checked for Python syntax. Groq, LangChain, Qdrant and LangGraph were **not** executed in the preparation environment; no accuracy or latency benchmark is claimed. The graph adapter is not equivalent to a deployed service. Memory and stock are process-local. Original data, credentials, outputs and assignment text are not distributed.

Prepared from the supplied academic submissions and supplemented with a clearly separated engineering follow-up. Original coursework attribution confirmed by María Tocado Murillo. The engineering follow-up is clearly distinguished from the original group submissions. Public portfolio availability does not imply an open-source licence.
