import unittest
from game import Tower, Hold
from view import draw


class Tests(unittest.TestCase):
    def test_all_hands(self):
        for player,row in enumerate([('draw','win','lose'),('lose','draw','win'),('win','lose','draw')]):
            for cpu,result in enumerate(row):
                self.assertEqual(Tower().play(player,cpu),result)

    def test_streak(self):
        tower=Tower()
        for cpu,floor in zip([2,1,1,0,1,2,1],[1,2,4,4,7,6,7]):
            tower.play(0,cpu)
            self.assertEqual(tower.floor,floor)
        self.assertEqual(tower.best,7)

    def test_hold(self):
        h=Hold()
        for hand,time in [(1,0),(1,.25),(0,.4),(None,.5),(0,.6),(0,1.1)]:
            self.assertLess(h.update(hand,time),1)
        h.update(0,1.35)
        self.assertEqual(h.update(0,1.61),1)

    def test_render(self):
        for floor in [1,5,10,15,20,25,30,90]:
            for phase in ('ready','start','choose','win','draw','lose'):
                img=draw(Tower(floor),phase,None,0,1,.7,.3,1,True)
                self.assertEqual(img.shape,(630,1008,3))
