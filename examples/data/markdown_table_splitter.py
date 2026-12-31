"""Replacement for the classroom table helper, using the new tested parser."""
from langchain_core.documents import Document
from src.core import split_markdown_table

class MarkdownTableSplitter:
    def split_text(self,text):
        docs=[]
        for row in split_markdown_table(text):
            metadata=dict(row)
            for k,v in row.items():
                try:metadata[k+"_num"]=float(v.replace("€","").replace(",",".").strip())
                except ValueError:pass
            docs.append(Document(page_content=" | ".join(f"{k}: {v}" for k,v in row.items()),metadata=metadata))
        return docs
