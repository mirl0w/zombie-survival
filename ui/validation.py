"""Input validation (owner: Member 3). Pure functions -> easy to unit test.
Return (ok, error_message). Never raise on bad user input.
"""
from typing import List, Optional, Tuple
from data_contract import Survivor


def validate_row(pid: str, at: str, bt: str, priority: str,
                 existing_pids: List[str], editing_pid: Optional[str] = None
                 ) -> Tuple[Optional[Survivor], Optional[str]]:
    """
    Returns (Survivor, None) if valid else (None, "clear error message").
    Reject:
      - empty / whitespace-only ID, duplicate ID (unless editing that same row)
      - non-numeric or float text ("abc", "1.5", "", "--3")
      - AT < 0
      - BT <= 0
      - priority non-integer (decide: allow negatives? document it)
      - absurdly large values (set a cap, e.g. 9999) so UI doesn't break
    """
    # TODO
    raise NotImplementedError


def validate_dataset(survivors: List[Survivor]) -> Optional[str]:
    """Whole-list check before simulating: not empty, unique ids, max N rows."""
    # TODO
    raise NotImplementedError
