"""Source-aware ingestion for demo documents. Original exercise strategy, new code."""
from dataclasses import dataclass
import json
from .core import split_markdown_table

@dataclass(frozen=True)
class Chunk:
    text: str
    metadata: dict

def ingest_contract(text, source):
    chunks=[]
    section="preamble"
    body=[]
    def flush():
        if body:
            chunks.append(Chunk("\n".join(body),{"type":"contrato","section":section,"source":source}))
    for line in text.splitlines():
        if line.startswith(("# ","## ")):
            flush();body=[];section=line.lstrip("# ").strip()
        elif line.strip():
            body.append(line)
    flush()
    return chunks

def ingest_catalog(text,source):
    return [Chunk(" | ".join(f"{k}: {v}" for k,v in row.items()),
                  {**row,"source":source,"type":"listado_productos"})
            for row in split_markdown_table(text)]

def ingest_stock(text,source):
    data=json.loads(text)
    return [Chunk(f'{p["nombre"]}: {p["stock"]} units',
                  {"id":p["id"],"stock":p["stock"],"category":data["categoria"],
                   "source":source,"type":"stock"}) for p in data["productos"]]

def ingest_description(text,source,chunk_size=500,overlap=100):
    if chunk_size<=0 or not 0<=overlap<chunk_size:
        raise ValueError("Invalid chunk parameters")
    result=[]
    for start in range(0,len(text),chunk_size-overlap):
        end=min(start+chunk_size,len(text))
        result.append(Chunk(text[start:end],{"type":"detalle_producto","source":source,"offset":start}))
        if end==len(text):break
    return result
