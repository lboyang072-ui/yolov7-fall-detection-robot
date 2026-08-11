"""Baidu Face Search integration for known-visitor classification.

Credentials are loaded only from environment variables. Face images and face
database contents must remain outside source control.
"""

import base64
import os
from pathlib import Path

KNOWN = "known"
STRANGER = "stranger"
UNAVAILABLE = "unavailable"


def _required_env(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def _unavailable(reason, **details):
    result = {"status": UNAVAILABLE, "reason": reason}
    result.update(details)
    return result


def _score_threshold():
    threshold = float(os.getenv("BAIDU_FACE_SCORE_THRESHOLD", "90"))
    if not 0 <= threshold <= 100:
        raise ValueError("BAIDU_FACE_SCORE_THRESHOLD must be between 0 and 100")
    return threshold


def _new_client():
    from aip import AipFace

    return AipFace(
        _required_env("BAIDU_FACE_APP_ID"),
        _required_env("BAIDU_FACE_API_KEY"),
        _required_env("BAIDU_FACE_SECRET_KEY"),
    )


def _best_candidate(user_list):
    candidates = []
    for candidate in user_list:
        if not isinstance(candidate, dict):
            continue
        try:
            score = float(candidate.get("score"))
        except (TypeError, ValueError):
            continue
        candidates.append((score, candidate))
    return max(candidates, default=(None, None), key=lambda item: item[0])


def check_visitor(image_path, client=None):
    """Classify one visitor image as known, stranger, or unavailable.

    The configured face group should contain only consented family members,
    friends, and caregivers. ``client`` may be supplied by an integration test
    or caller; otherwise the Baidu SDK client is created from environment
    variables.
    """
    try:
        threshold = _score_threshold()
    except (TypeError, ValueError):
        return _unavailable("invalid_threshold")

    try:
        image = base64.b64encode(Path(image_path).read_bytes()).decode("utf-8")
    except (OSError, TypeError, ValueError):
        return _unavailable("image_unavailable")

    try:
        face_client = client or _new_client()
        response = face_client.search(
            image,
            "BASE64",
            os.getenv("BAIDU_FACE_GROUP_ID", "test"),
        )
    except (ImportError, RuntimeError):
        return _unavailable("configuration_unavailable")
    except Exception:
        return _unavailable("api_request_failed")

    if not isinstance(response, dict):
        return _unavailable("malformed_response")

    error_code = response.get("error_code")
    legacy_success = error_code is None and response.get("error_msg") == "SUCCESS"
    if error_code != 0 and not legacy_success:
        return _unavailable("api_error", api_error_code=error_code)

    api_result = response.get("result")
    if api_result is None:
        return {"status": STRANGER, "score": None, "threshold": threshold}
    if not isinstance(api_result, dict):
        return _unavailable("malformed_response")

    user_list = api_result.get("user_list", [])
    if not isinstance(user_list, list):
        return _unavailable("malformed_response")

    score, candidate = _best_candidate(user_list)
    if candidate is None or score < threshold:
        return {"status": STRANGER, "score": score, "threshold": threshold}

    return {
        "status": KNOWN,
        "user_id": candidate.get("user_id"),
        "user_info": candidate.get("user_info"),
        "score": score,
        "threshold": threshold,
    }


def recognize(image_path, client=None):
    """Backward-compatible alias for :func:`check_visitor`."""
    return check_visitor(image_path, client=client)
