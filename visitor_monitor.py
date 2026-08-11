"""Visitor messages and optional ROS publishing for stranger detection."""

from face_recognition import KNOWN, STRANGER, UNAVAILABLE, check_visitor


def _safe_display_name(result):
    raw_name = result.get("user_info") or result.get("user_id")
    if not raw_name:
        return None
    return " ".join(str(raw_name).split())[:50]


def format_visitor_message(result):
    """Create an elderly-friendly Chinese message from a visitor result."""
    status = result.get("status")
    if status == KNOWN:
        display_name = _safe_display_name(result)
        if display_name:
            return f"识别到已知访客：{display_name}。"
        return "识别到已知访客。"
    if status == STRANGER:
        return "检测到陌生人，请谨慎开门。"
    if status == UNAVAILABLE:
        return "识别服务暂不可用，请谨慎开门。"
    return "访客识别结果无效，请谨慎开门。"


def detect_and_announce(image_path, publisher=None, client=None):
    """Classify a visitor, optionally publish to ROS, and return the result."""
    result = check_visitor(image_path, client=client)
    output = dict(result)
    output["message"] = format_visitor_message(result)
    output["notification"] = "not_requested"

    if publisher is not None:
        try:
            publisher.publish(output["message"])
        except Exception:
            output["notification"] = "failed"
        else:
            output["notification"] = "sent"

    return output
