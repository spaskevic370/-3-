"""ЛР №3, вариант 46: учебная модель светофора с кнопкой."""
from argparse import ArgumentParser
from itertools import product
from random import Random
from statistics import median
from time import perf_counter

# T — таймер, B — кнопка. R, Y, G, F — сигналы.
MOORE = {
    'R': {'T': 'Y', 'B': 'F'},
    'Y': {'T': 'G', 'B': 'F'},
    'G': {'T': 'R', 'B': 'F'},
    'F': {'T': 'G', 'B': 'F'},
}


class MooreMachine:
    def __init__(self):
        self.state = 'R'

    def process(self, event):
        self.state = MOORE[self.state][event]

    def get_output(self):
        return self.state


# A — ожидание зелёного: объединяет состояния Y и F.
# Значение: (новое состояние, выход).
MEALY = {
    ('R', 'T'): ('A', 'Y'), ('R', 'B'): ('A', 'F'),
    ('A', 'T'): ('G', 'G'), ('A', 'B'): ('A', 'F'),
    ('G', 'T'): ('R', 'R'), ('G', 'B'): ('A', 'F'),
}


class MealyMachine:
    def __init__(self):
        self.state = 'R'

    def process(self, event):
        self.state, output = MEALY[self.state, event]
        return output


# (состояние, чтение): (новое состояние, запись, сдвиг).
# 1 — вправо, 0 — без перемещения; _ — пустая ячейка.
RULES = {
    ('R', 'T'): ('Y', 'Y', 1), ('R', 'B'): ('F', 'F', 1),
    ('Y', 'T'): ('G', 'G', 1), ('Y', 'B'): ('F', 'F', 1),
    ('G', 'T'): ('R', 'R', 1), ('G', 'B'): ('F', 'F', 1),
    ('F', 'T'): ('G', 'G', 1), ('F', 'B'): ('F', 'F', 1),
    ('R', '_'): ('H', '_', 0), ('Y', '_'): ('H', '_', 0),
    ('G', '_'): ('H', '_', 0), ('F', '_'): ('H', '_', 0),
}


class TuringMachine:
    def __init__(self, events):
        if any(event not in 'TB' for event in events):
            raise ValueError('Допустимые события: T, B')
        self.size = len(events)
        self.tape = dict(enumerate(events))
        self.head = 0
        self.state = 'R'

    def step(self):
        symbol = self.tape.get(self.head, '_')
        new_state, written, move = RULES[self.state, symbol]
        self.tape[self.head] = written
        self.head += move
        self.state = new_state

    def snapshot(self):
        cells = [self.tape.get(i, '_')
                 for i in range(self.size + 1)]
        cells[self.head] = '[' + cells[self.head] + ']'
        return ' '.join(cells)

    def run(self, trace=False):
        if trace:
            print(f'{self.state}: {self.snapshot()}')
        while self.state != 'H':
            self.step()
            if trace:
                print(f'{self.state}: {self.snapshot()}')
        return ''.join(self.tape[i] for i in range(self.size))


def run_moore(events):
    machine = MooreMachine()
    result = []
    for event in events:
        machine.process(event)
        result.append(machine.get_output())
    return ''.join(result)


def run_mealy(events):
    machine = MealyMachine()
    result = []
    for event in events:
        result.append(machine.process(event))
    return ''.join(result)


def test():
    examples = {'': '', 'TTT': 'YGR', 'BT': 'FG',
                'TBT': 'YFG', 'BBTT': 'FFGR',
                'TTBT': 'YGFG', 'TTTBTT': 'YGRFGR'}
    for events, expected in examples.items():
        assert run_moore(events) == expected
        assert run_mealy(events) == expected
        assert TuringMachine(events).run() == expected
    for length in range(9):
        for sequence in product('TB', repeat=length):
            events = ''.join(sequence)
            expected = run_moore(events)
            assert run_mealy(events) == expected
            assert TuringMachine(events).run() == expected


def benchmark():
    events = ''.join(Random(46).choices('TB',
                     weights=[4, 1], k=10000))
    expected = run_moore(events)
    assert run_mealy(events) == expected
    assert TuringMachine(events).run() == expected
    samples = [[], []]
    funcs = [run_moore, run_mealy]
    for i in range(11):
        for j in ([0, 1] if i % 2 == 0 else [1, 0]):
            start = perf_counter()
            funcs[j](events)
            samples[j].append((perf_counter() - start) * 1000)
    for name, times in zip(['Moore', 'Mealy'], samples):
        print(f'{name}: {median(times):.3f} ms')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--events', default='TTTBTT')
    args = parser.parse_args()
    events = args.events.upper()
    if any(event not in 'TB' for event in events):
        parser.error('Допустимые события: T, B')

    print('События:', events)
    print('Мур:    ', run_moore(events))
    print('Мили:   ', run_mealy(events))
    print('Лента машины Тьюринга ([ ] — каретка):')
    print('Итог:', TuringMachine(events).run(trace=True))
    test()
    print('Тесты: 7 примеров + 511 последовательностей пройдены.')
    print('Замер 10 000 событий, медиана 11 запусков:')
    benchmark()
    print('На 10 000 событий выходы всех трёх моделей совпали.')


if __name__ == '__main__':
    main()
