"""Offline-testable safeguards for a document assistant and simulated sales workflow."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from threading import RLock
import re
from typing import Optional

CATEGORIES = frozenset({"gpu", "cpu", "server"})
DOCUMENT_TYPES = frozenset({"contrato", "listado_productos", "detalle_producto", "stock"})

@dataclass(frozen=True)
class Product:
    id: str
    name: str
    category: str
    price: Decimal
    description: str
    stock: int

@dataclass(frozen=True)
class ProductFilter:
    category: Optional[str] = None
    price_max: Optional[Decimal] = None

    @classmethod
    def from_model(cls, raw):
        if not isinstance(raw, dict) or set(raw) - {"category", "price_max"}:
            raise ValueError("Unexpected filter fields")
        category = raw.get("category")
        if category is not None and (not isinstance(category,str) or category not in CATEGORIES):
            raise ValueError("Unknown category")
        price = raw.get("price_max")
        if price is not None:
            if isinstance(price, bool) or not isinstance(price, (int,float,str,Decimal)):
                raise ValueError("Invalid price")
            try:
                price = Decimal(str(price))
            except InvalidOperation as exc:
                raise ValueError("Invalid price") from exc
            if not price.is_finite() or price < 0:
                raise ValueError("Price must be finite and nonnegative")
        return cls(category, price)

def validated_route(raw):
    if not isinstance(raw,str) or raw not in DOCUMENT_TYPES:
        raise ValueError("Unknown document type")
    return raw

def filter_products(products, filters):
    return [p for p in products if
            (filters.category is None or p.category == filters.category) and
            (filters.price_max is None or p.price <= filters.price_max)]

def select_in_stock(products, category):
    if category not in CATEGORIES:
        raise ValueError("Unknown category")
    eligible = [p for p in products if p.category == category and p.stock > 0]
    return min(eligible, key=lambda p: (-p.stock,p.id)) if eligible else None

class SessionMemory:
    """Process-local isolation for synthetic sessions; not authentication or persistence."""
    def __init__(self,max_messages=12):
        if max_messages < 1:
            raise ValueError("max_messages must be positive")
        self._data = {}
        self._max = max_messages

    def append(self,session,role,text):
        if not isinstance(session,str) or not session or role not in {"user","assistant"}:
            raise ValueError("Invalid session or role")
        entries = self._data.setdefault(session,[])
        entries.append((role,str(text)))
        del entries[:-self._max]

    def history(self,session):
        return tuple(self._data.get(session,()))

    def clear(self,session):
        self._data.pop(session,None)

class SimulatedInventory:
    """In-memory inventory; idempotent per order ID, no real payments or emails."""
    def __init__(self,products):
        self._products = {p.id:p for p in products}
        self._stock = {p.id:p.stock for p in products}
        self._orders = {}
        self._lock = RLock()

    def stock(self,product_id):
        return self._stock[product_id]

    def confirm(self,order_id,product_id,explicit_confirmation):
        if explicit_confirmation is not True:
            raise ValueError("Explicit confirmation required")
        if not order_id:
            raise ValueError("Order ID required")
        with self._lock:
            if order_id in self._orders:
                row = self._orders[order_id]
                if row["product_id"] != product_id:
                    raise ValueError("Order ID already used for a different product")
                return dict(row)
            if self._stock.get(product_id,0) <= 0:
                raise ValueError("Product unavailable")
            self._stock[product_id] -= 1
            row = {"order_id":order_id,"product_id":product_id,"status":"simulated",
                   "remaining_stock":self._stock[product_id]}
            self._orders[order_id] = row
            return dict(row)

def split_markdown_table(text):
    """One row per document; preserve empty cells. Simple unescaped-pipe tables only."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) < 3:
        return []
    def cells(line):
        if line.startswith("|"): line = line[1:]
        if line.endswith("|"): line = line[:-1]
        return [v.strip() for v in line.split("|")]
    headers = cells(lines[0])
    if len(set(headers)) != len(headers) or not all(headers):
        raise ValueError("Invalid headers")
    sep = cells(lines[1])
    if len(sep) != len(headers) or any(not re.fullmatch(r":?-{3,}:?",v) for v in sep):
        raise ValueError("Invalid Markdown separator")
    result=[]
    for line in lines[2:]:
        values=cells(line)
        if len(values) != len(headers):
            raise ValueError("Malformed table row")
        result.append(dict(zip(headers,values)))
    return result
