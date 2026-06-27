"""
storage.py
-----------
Simple in-memory data store for the running Flask process.
No external DB required (keeps the project self-contained, per the
"Technology Flexibility" note in the task — DB choice doesn't affect
evaluation, and an in-memory store is sufficient for a single-session
recruiter dashboard demo).

Swappable later: replace this module's functions with real DB calls
(MongoDB/PostgreSQL/etc.) without touching the API layer, since the
API only calls these functions.
"""

import itertools

_candidates = {}     # id -> parsed_resume dict
_job_descriptions = {}  # id -> parsed_jd dict
_results_cache = {}   # jd_id -> ranked results list

_candidate_id_counter = itertools.count(1)
_jd_id_counter = itertools.count(1)


def add_candidate(parsed_resume: dict) -> int:
    cid = next(_candidate_id_counter)
    parsed_resume["id"] = cid
    _candidates[cid] = parsed_resume
    return cid


def get_candidate(cid: int):
    return _candidates.get(cid)


def list_candidates():
    return list(_candidates.values())


def clear_candidates():
    _candidates.clear()


def add_job_description(parsed_jd: dict) -> int:
    jid = next(_jd_id_counter)
    parsed_jd["id"] = jid
    _job_descriptions[jid] = parsed_jd
    return jid


def get_job_description(jid: int):
    return _job_descriptions.get(jid)


def list_job_descriptions():
    return list(_job_descriptions.values())


def cache_results(jid: int, results: list):
    _results_cache[jid] = results


def get_cached_results(jid: int):
    return _results_cache.get(jid)
