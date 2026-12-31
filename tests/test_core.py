import unittest
from decimal import Decimal
from src.core import *
from src.documents import *
from src.graph import step

class Tests(unittest.TestCase):
    def setUp(self):
        self.products=[Product("A","Demo A","gpu",Decimal("100"),"test",1),
                       Product("B","Demo B","gpu",Decimal("200"),"test",0)]
    def test_strict_filter(self):
        self.assertEqual(filter_products(self.products,ProductFilter.from_model({"category":"gpu","price_max":100})),self.products[:1])
    def test_invalid_filters(self):
        for x in [{"other":"x"},{"category":"unknown"},{"price_max":"NaN"},{"price_max":-1},{"price_max":True}]:
            with self.subTest(x=x),self.assertRaises(ValueError):ProductFilter.from_model(x)
    def test_strict_route(self):
        with self.assertRaises(ValueError):validated_route("all")
    def test_stock_selection(self):
        self.assertEqual(select_in_stock(self.products,"gpu").id,"A")
        self.assertIsNone(select_in_stock(self.products,"cpu"))
    def test_isolation(self):
        m=SessionMemory(2);m.append("a","user","first");m.append("b","user","second")
        self.assertEqual(m.history("a"),(("user","first"),))
        m.append("a","assistant","new");m.append("a","user","last")
        self.assertEqual(len(m.history("a")),2);m.clear("a")
        self.assertEqual(m.history("b"),(("user","second"),))
    def test_simulation_idempotence(self):
        i=SimulatedInventory(self.products)
        r=i.confirm("order","A",True)
        self.assertEqual(r,i.confirm("order","A",True))
        self.assertEqual(i.stock("A"),0)
        with self.assertRaises(ValueError):i.confirm("other","A",True)
    def test_confirmation(self):
        i=SimulatedInventory(self.products)
        with self.assertRaises(ValueError):i.confirm("order","A",False)
        self.assertEqual(i.stock("A"),1)
    def test_empty_table_cells(self):
        self.assertEqual(split_markdown_table("|Name|Description|\n|---|---|\n|A||"),[{"Name":"A","Description":""}])
    def test_malformed_table(self):
        with self.assertRaises(ValueError):split_markdown_table("|A|B|\n|---|---|\n|one|")
    def test_source_metadata(self):
        chunks=ingest_contract("#Policy\ntext\n## Delivery\nThree days","doc")
        self.assertEqual(chunks[-1].metadata["section"],"Delivery")
        self.assertEqual(chunks[-1].metadata["source"],"doc")
    def test_chunk_overlap(self):
        self.assertEqual([x.text for x in ingest_description("abcdefgh","test",4,1)],["abcd","defg","gh"])
    def test_ambiguous_never_confirms(self):
        i=SimulatedInventory(self.products)
        s=step({"phase":"select","message":"gpu","order_id":"one"},self.products,i)
        s=step({**s,"message":"maybe"},self.products,i)
        self.assertEqual(s["phase"],"confirm");self.assertEqual(i.stock("A"),1)
        s=step({**s,"message":"confirm"},self.products,i)
        self.assertEqual(s["phase"],"done");self.assertEqual(i.stock("A"),0)
    def test_no_stock_no_sale(self):
        i=SimulatedInventory(self.products)
        s=step({"phase":"select","message":"gpu","order_id":"one"},self.products,i)
        i.confirm("other","A",True)
        s=step({**s,"message":"confirm"},self.products,i)
        self.assertEqual(s["phase"],"select");self.assertIn("not simulated",s["reply"])

if __name__=="__main__":unittest.main()
