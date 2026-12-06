"""Small tests that prove the answer checker works.  Run:  python test_scorer.py"""

from scorer import is_correct

data = {"Apple": 40, "Mango": 75, "Kiwi": 12}
label_task = {"answer": "Mango", "answer_kind": "label", "data": data}
number_task = {"answer": 40, "answer_kind": "number", "tolerance": 5, "data": data}
exact_task = {"answer": 40, "answer_kind": "number", "tolerance": 0, "data": data}

cases = [
    (label_task, "Mango", True),
    (label_task, "mango.", True),
    (label_task, "The largest is Mango", True),
    (label_task, "Apple", False),
    (label_task, "Mango or Apple", False),   # naming two answers is not allowed
    (number_task, "43", True),               # within +/-5
    (number_task, "about 46", False),        # outside +/-5
    (exact_task, "40", True),
    (exact_task, "41", False),
    (exact_task, "I cannot tell", False),
]

passed = 0
for task, reply, expected in cases:
    ok = is_correct(task, reply) == expected
    passed += ok
    print(("PASS" if ok else "FAIL"), repr(reply), "->", expected)
print(f"\n{passed}/{len(cases)} tests passed")
assert passed == len(cases)
