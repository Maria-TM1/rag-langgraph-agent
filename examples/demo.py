from decimal import Decimal
from src.core import Product, SimulatedInventory
from src.graph import step

def main():
    products=[Product("DEMO-1","Example GPU","gpu",Decimal("499"),"Synthetic product",3)]
    inventory=SimulatedInventory(products)
    state={"order_id":"example-order","message":"gpu","phase":"select"}
    state=step(state,products,inventory)
    print(state["reply"])
    state=step({**state,"message":"confirm"},products,inventory)
    print(state["reply"])

if __name__=="__main__":
    main()
