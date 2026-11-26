from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass
from typing import Any

from .algorithm import calculate
from .contracts import ReleaseCandidate, InvalidRow, parse


@dataclass(frozen=True, slots=True)
class ReleaseCandidateRejection:
    line: int
    field: str
    code: str


def validate(rows: Iterable[Mapping[str, Any]]) -> tuple[list[ReleaseCandidate], list[ReleaseCandidateRejection]]:
    accepted = []
    rejected = []
    for line, raw in enumerate(rows, 1):
        try:
            accepted.append(parse(raw))
        except InvalidRow as issue:
            rejected.append(ReleaseCandidateRejection(line, issue.field, issue.code))
    return accepted, rejected


def evaluate(rows: Iterable[Mapping[str, Any]], **options) -> dict:
    """计算质检处置，逐行隔离字段错误，保留原因码和行号。"""
    context_keys = ('batch_id', 'batch', 'ledger', 'lab_ledger', 'reservation_ledger',
                    'store', 'idempotency_store', 'lab_store', 'repository')
    context = {key: options.pop(key) for key in context_keys if key in options}
    accepted, rejected = validate(rows)
    outcome = calculate(accepted, **options)
    result = {
        'records': outcome,
        'accepted_count': len(accepted),
        'rejected_count': len(rejected),
        'errors': [asdict(error) for error in rejected],
    }
    if context:
        from sheetgrade.press_roll_release.algorithm import allocate_lab_slots
        allocation = allocate_lab_slots(
            outcome,
            batch_id=context.get('batch_id', context.get('batch')),
            ledger=context.get('ledger', context.get('lab_ledger', context.get('reservation_ledger'))),
            store=context.get('store', context.get('idempotency_store',
                                    context.get('lab_store', context.get('repository')))),
            capacity=options.get('capacity', 5),
            per_line=options.get('per_line', 3),
        )
        for record, reservation in zip(
                [row for row in outcome if row.get('review_slot') is not None],
                allocation['reservations']):
            record['idempotency_key'] = reservation['key']
            record['reservation_id'] = reservation['reservation_id']
        result.update({
            'batch_id': allocation['batch_id'],
            'reservations': allocation['reservations'],
            'lab': {key: value for key, value in allocation.items() if key != 'records'},
        })
    return result


from .lab_scenarios import stress_laboratory


def __getattr__(name):
    if name.startswith("__") and name.endswith("__"):
        raise AttributeError(name)
    from sheetgrade.press_roll_release.algorithm import dynamic_attribute
    return dynamic_attribute(name)
