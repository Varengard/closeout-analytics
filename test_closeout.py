import unittest
from closeout import *
class Test(unittest.TestCase):
    def setUp(self):
        self.x=np.zeros((3,4,4))
        self.x[:,:,2]=np.array([1,2,3])[:,None]
    def test_order(self):
        np.testing.assert_allclose(pressure(self.x,self.x[1:2]),[100,50,0])
    def test_translation(self):
        np.testing.assert_allclose(pressure(self.x+10,self.x),pressure(self.x,self.x))
    def test_onset(self):
        self.x[0,:,2]=[1,3,2,1]
        self.assertEqual(onset(self.x)[0],80)
    def test_missing(self):
        with self.assertRaises(ValueError):pressure(self.x,self.x[:0])
    def test_match(self):
        self.assertEqual(nearest([[2,1,1],[3,1,1],[2,2,2]],0),2)
        self.assertIsNone(nearest([[2,1,1]],0))
