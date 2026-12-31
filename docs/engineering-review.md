# Engineering review

| Coursework observation | Follow-up change | Verification |
|---|---|---|
| Different chunkers for contract, stock, plain text and catalogue. | Retain source IDs and document type; reject malformed table rows. | Offline tests on synthetic rows and section data. |
| Semantic retrieval filtered by document type; not lexical/semantic score fusion. | Validate allowed document types and numeric filters before executing them. | Offline validation tests; Qdrant integration not run. |
| STM is keyed by session ID; LTM is a shared Qdrant collection in RAM. | Demonstrate bounded, session-scoped memory; do not claim durable memory or tenant authentication. | Isolation and reset tests; persistence not implemented. |
| Original LangGraph is compiled, but the chat loop calls nodes manually. | Optional LangGraph wrapper runs a deterministic state transition for each submitted turn. | State transitions tested offline; LangGraph library not installed here. |
| Historical recommendation may select a zero-stock product, and invoice simulation may announce success without decrementing stock. | Check available quantity at confirmation, require explicit confirmation, idempotency key and report simulation only. | Offline tests including out-of-stock, ambiguous confirmation and repeated order. |
| Original development container disabled notebook token and password and exposed port. | Do not distribute that Docker configuration. Launch Jupyter with its default authentication. | Historical files omitted. |

The follow-up is a demo, not a commerce application, security boundary, persistent database or production RAG service. Do not enter real names, addresses, client data or payment information. Model outputs are not guaranteed factual; source metadata is retained for inspection.
