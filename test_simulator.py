import unittest
from simulator import Book,Probe,SIZE
class ReplayTests(unittest.TestCase):
    def test_replace(self):
        b=Book()
        b.update('bid',10,30);b.update('bid',10,2);b.update('ask',11,3)
        self.assertEqual(b.top(),(10,11))
        self.assertEqual(b.levels['bid'][10],2)
        b.update('bid',10,0)
        self.assertIsNone(b.top())
    def test_partial(self):
        p=Probe('bid',10,SIZE,0)
        p.trade(10,SIZE+50,100)
        self.assertEqual(p.states['back_first',100][1],50)
        p.trade(10,SIZE-50,200)
        self.assertEqual(p.states['back_first',100][2],.0002)
    def test_cancellation(self):
        p=Probe('ask',11,100,0)
        p.resize(60)
        self.assertEqual([s[0] for (r,q),s in p.states.items() if q==50],[50,30,10])
        p.resize(0)
        self.assertTrue(all(s[1]==0 for s in p.states.values()))
    def test_trade_through(self):
        p=Probe('ask',11,100,0)
        p.trade(10,10,100)
        self.assertTrue(all(s[1]==0 for s in p.states.values()))
        p.trade(12,10,200)
        self.assertTrue(all(s[1]==SIZE for s in p.states.values()))

