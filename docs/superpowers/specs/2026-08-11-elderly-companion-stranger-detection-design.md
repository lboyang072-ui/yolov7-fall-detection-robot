# Elderly Companion Robot — Stranger Detection Design

## Goal

Reframe the repository as the vision-safety subsystem of “智能伙伴——老年人智能陪伴机器人” and turn the existing Baidu Face Search example into a safe stranger-detection component.

The public project description will cover three functions only:

1. Intelligent conversation for elderly companionship.
2. YOLOv7-based fall detection and ROS alerts.
3. Door-side visitor recognition and stranger warnings.

## Recommended Architecture

Separate face API access from ROS notification logic:

- `face_recognition.py` owns credential loading, image encoding, Baidu Face Search calls, response parsing, and visitor classification.
- `visitor_monitor.py` turns the classification result into elderly-friendly Chinese messages and can publish them through ROS `speak`.
- The fall-detection entry point remains independent so API failures cannot interrupt fall monitoring.

## Known-Person Database

The Baidu face group identified by `BAIDU_FACE_GROUP_ID` contains only people authorized by the elderly user or family, such as relatives, friends, and caregivers. Face images and biometric templates are managed in the external face database and are never committed to GitHub.

## Classification Contract

`check_visitor(image_path)` returns a dictionary with one of three explicit states:

- `known`: the highest-scoring match meets or exceeds the configured threshold. The result may include `user_id`, `user_info`, and `score`.
- `stranger`: the API call succeeds but no valid match reaches the threshold.
- `unavailable`: credentials are missing, the image cannot be read, the API reports an error, or its response is malformed.

The default threshold is `90` and can be overridden with `BAIDU_FACE_SCORE_THRESHOLD`. A service failure must never be reported as a confirmed known visitor.

## ROS Messages

The visitor adapter produces these messages:

- `known`: “识别到已知访客。” If a safe display name is available, append it.
- `stranger`: “检测到陌生人，请谨慎开门。”
- `unavailable`: “识别服务暂不可用，请谨慎开门。”

The adapter publishes to the existing ROS `speak` topic only when ROS publishing is supplied by the caller. Its core message formatting remains usable without ROS.

## Configuration

The existing environment-only credential policy remains. `.env.example` will include:

- `BAIDU_FACE_APP_ID`
- `BAIDU_FACE_API_KEY`
- `BAIDU_FACE_SECRET_KEY`
- `BAIDU_FACE_GROUP_ID`
- `BAIDU_FACE_SCORE_THRESHOLD=90`

No credential or face image will be added to the repository.

## README Changes

- Change the displayed title to “智能伙伴——老年人智能陪伴机器人”.
- Describe the repository as a computer-vision and safety subsystem rather than a standalone fall detector.
- Cover intelligent conversation only as part of the overall product background; this repository does not implement the dialogue model.
- Update the Mermaid diagram to show two independent safety flows: fall detection and door-side visitor recognition.
- Document family/friend enrollment, environment variables, classification states, ROS warning messages, privacy boundaries, and API-failure behavior.
- Keep the existing repository URL and GPL/upstream attribution.

## Privacy and Safety

- Obtain consent before enrolling a person in the face database.
- Keep biometric templates and original visitor images outside GitHub.
- Avoid exposing API responses, credentials, or sensitive identity data in logs.
- Treat an API outage as an unavailable safety signal, not as proof that a visitor is known or unknown.
- Present this as an assistive warning feature, not as the sole basis for deciding whether to open the door.

## Validation

Follow the user’s static-check-only constraint:

- Inspect changed files and repository diffs.
- Search for embedded credentials, personal paths, and face images.
- Check configuration names, status values, README links, and Git integrity.
- Do not call Baidu APIs, access cameras, start ROS, compile, train, or run the project.
