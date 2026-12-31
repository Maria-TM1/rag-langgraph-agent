"""Inspectable one-turn LangGraph wrapper over a simulated shop state machine."""
from typing import TypedDict
from dataclasses import replace
from .core import CATEGORIES, select_in_stock

class ShopState(TypedDict,total=False):
    phase: str
    category: str
    product_id: str
    order_id: str
    message: str
    reply: str

def step(state,products,inventory):
    state=dict(state)
    phase=state.get("phase","select")
    text=state.get("message","").strip().lower()
    if phase=="done":
        return {**state,"reply":"Order already simulated."}
    if phase=="select":
        if text not in CATEGORIES:
            return {**state,"reply":"Choose gpu, cpu or server."}
        product=select_in_stock((replace(p,stock=inventory.stock(p.id)) for p in products),text)
        if product is None:
            return {**state,"reply":"No available product in this category."}
        return {**state,"phase":"confirm","category":text,"product_id":product.id,
                "reply":f"{product.name} — {product.price} EUR. Type CONFIRM to simulate an order, or CANCEL."}
    if phase=="confirm":
        if text=="cancel":
            return {**state,"phase":"select","product_id":"","reply":"Cancelled. Choose another category."}
        if text!="confirm":
            return {**state,"reply":"Please type CONFIRM or CANCEL."}
        try:
            inventory.confirm(state.get("order_id"),state.get("product_id"),True)
        except ValueError:
            return {**state,"phase":"select","product_id":"","reply":"Order not simulated: product unavailable or invalid order."}
        return {**state,"phase":"done","reply":"Simulated order recorded. No payment or email sent."}
    raise ValueError("Unknown state")

def build_graph(products,inventory):
    from langgraph.graph import StateGraph, START, END
    graph=StateGraph(ShopState)
    graph.add_node("process_turn",lambda state:step(state,products,inventory))
    graph.add_edge(START,"process_turn")
    graph.add_edge("process_turn",END)
    return graph.compile()
