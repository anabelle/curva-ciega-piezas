"""Puts a body into a stance: directions for the limbs, feet on the ground, hands round something."""
import numpy as np
from human import turn, aim

SIDES = 'LR'
def unit(a): a = np.asarray(a, float); return a / np.linalg.norm(a)


class Stance:
    """Turns are collected bone by bone in the order of the rig; `at` gives a joint where it is now."""
    def __init__(self, rig, shift=(0, 0, 0)):
        self.rig, self.turns, self.shift = rig, {}, shift
    def world(self): return self.rig.pose(self.turns, self.shift)
    def at(self, bone, tail=False, G=None):
        G = G or self.world(); p = (self.rig.tail if tail else self.rig.head)[bone]
        return (G[bone] @ np.r_[p, 1])[:3]
    def add(self, bone, r): self.turns[bone] = r @ self.turns.get(bone, np.eye(3)); return self
    def spin(self, bone, axis, deg): return self.add(bone, turn(axis, deg))
    def spread(self, bones, axis, deg):
        for b in bones: self.spin(b, axis, deg / len(bones))
        return self
    def point(self, bone, to, start, end):
        """Turns `bone` so that the line start->end (heads of two bones, or 'tail') looks along `to` in the world."""
        G = self.world(); a = self.at(start, G=G)
        b = self.at(end[:-5], True, G) if end.endswith(':tail') else self.at(end, G=G)
        P = G[self.rig.parent[bone]][:3, :3]
        return self.add(bone, P.T @ aim(b - a, np.asarray(to, float)) @ P)
    def limb(self, side, target, pole, leg=False):
        """Two-bone reach of the wrist or the ankle to `target`, elbow or knee toward `pole`."""
        up, low, end = (f'upperleg01.{side}', f'lowerleg01.{side}', f'foot.{side}') if leg else (f'upperarm01.{side}', f'lowerarm01.{side}', f'wrist.{side}')
        a, target = self.at(up), np.asarray(target, float)
        l1 = np.linalg.norm(self.rig.head[low] - self.rig.head[up]); l2 = np.linalg.norm(self.rig.head[end] - self.rig.head[low])
        d = target - a; L = min(np.linalg.norm(d), (l1 + l2) * .995); d = unit(d)
        x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = np.sqrt(max(0, l1 * l1 - x * x))
        p = np.asarray(pole, float); p = unit(p - d * (p @ d))
        mid = a + d * x + p * h
        self.point(up, mid - a, up, low)
        self.point(low, a + d * L - mid, low, end)
        return self
    def twist(self, bone, start, end, deg):
        G = self.world(); P = G[self.rig.parent[bone]][:3, :3]
        axis = P.T @ (self.at(end, G=G) - self.at(start, G=G))
        return self.spin(bone, axis, deg)
    def palm(self, s, G=None):
        """Direction out of the palm, and the direction of the fingers."""
        G = G or self.world()
        a, i, p, m = (self.at(k + '.' + s, G=G) for k in ('wrist', 'finger2-1', 'finger5-1', 'finger3-1'))
        n = unit(np.cross(i - p, m - a)) * (1 if s == 'R' else -1)
        return n, unit(m - a)
    def hand(self, s, palm=None, fingers=None):
        """Turn the hand: which way the palm looks, which way the fingers point. The twist is shared with the forearm."""
        if fingers is not None:
            self.point(f'wrist.{s}', fingers, f'wrist.{s}', f'finger3-1.{s}')
        if palm is not None:
            n, f = self.palm(s); w = np.asarray(palm, float); w = unit(w - f * (w @ f))
            a = np.degrees(np.arctan2(np.cross(n, w) @ f, n @ w))
            G = self.world()
            self.twist(f'lowerarm02.{s}', f'lowerarm01.{s}', f'wrist.{s}', a * .55)
            if fingers is not None: self.point(f'wrist.{s}', fingers, f'wrist.{s}', f'finger3-1.{s}')
            n, f = self.palm(s); a = np.degrees(np.arctan2(np.cross(n, w) @ f, n @ w))
            P = self.world()[f'lowerarm02.{s}'][:3, :3]; self.spin(f'wrist.{s}', P.T @ f, a)
        return self
    def curl(self, s, fingers, thumb=(0, 0, 0), spread=0):
        """fingers: for index to little, three bends in degrees each (or one row for all)."""
        rows = np.broadcast_to(np.asarray(fingers, float), (4, 3))
        h = self.rig.head
        a, i, p, m = (h[k + '.' + s] for k in ('wrist', 'finger2-1', 'finger5-1', 'finger3-1'))
        n = unit(np.cross(i - p, m - a)) * (1 if s == 'R' else -1)
        for k, row in enumerate(rows):
            f = k + 2
            d = unit(h[f'finger{f}-2.{s}'] - h[f'finger{f}-1.{s}'])
            axis = unit(np.cross(d, n))
            if spread: self.spin(f'finger{f}-1.{s}', n, spread * (k - 1.5) * (1 if s == 'R' else -1))
            for j, deg in enumerate(row): self.spin(f'finger{f}-{j + 1}.{s}', axis, deg)
        # The thumb closes across the palm.
        d = unit(h[f'finger1-3.{s}'] - h[f'finger1-2.{s}'])
        across = unit(np.cross(d, unit(n * .6 + unit(p - i) * .8)))
        for j, deg in enumerate(thumb): self.spin(f'finger1-{j + 1}.{s}', across, deg)
        return self
