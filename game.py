from dataclasses import dataclass

HANDS = ('グー', 'チョキ', 'パー')
ZONES = ('草原', '森林', '雲海', '夕焼け', '星空', '宇宙', '銀河')


@dataclass
class Tower:
    floor: int = 1
    streak: int = 0
    best: int = 1

    @property
    def zone(self):
        return min(6, self.floor // 5)

    def play(self, hand, cpu):
        result = (cpu - hand) % 3
        if result == 1:
            self.streak += 1
            self.floor += self.streak
            self.best = max(self.best, self.floor)
        elif result == 2:
            self.streak = 0
            self.floor = max(1, self.floor - 1)
        return ('draw', 'win', 'lose')[result]


class Hold:
    def __init__(self):
        self.hand = self.last = None
        self.start = 0

    def update(self, hand, now):
        if hand is None or hand != self.hand or now - self.last > .35:
            self.start = now
        self.hand, self.last = hand, now
        return min(1., (now - self.start) / .5) if hand is not None else 0.
