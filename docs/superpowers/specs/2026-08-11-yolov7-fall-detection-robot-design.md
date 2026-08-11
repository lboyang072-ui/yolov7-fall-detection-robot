# YOLOv7 Fall Detection Robot — Publication Design

## Goal

Publish the first archive as a clear public portfolio repository while preserving the useful fall-detection and robot-control source code.

## Scope

- Keep the YOLOv7 model code, training/evaluation helpers, fall/not-fallen class configuration, ROS control entry point, and GPL-3.0 license.
- Present the project as `yolov7-fall-detection-robot`.
- Add a concise Chinese README with architecture, setup, model placement, usage, attribution, and validation notes.
- Use a Mermaid architecture diagram instead of publishing personal or uncertain-license images.

## Sanitization

- Replace embedded Baidu Face API credentials with environment-variable configuration.
- Exclude the local virtual environment, IDE metadata, bytecode, runtime captures, datasets, logs, and evaluation outputs.
- Exclude the approximately 149 MB model weight because it exceeds GitHub's regular 100 MB file limit; document its required path.
- Exclude bundled fonts and stock/demo images whose redistribution terms are unclear.

## Validation

- Verify no credential-shaped values or personal absolute paths remain.
- Verify no tracked file is larger than GitHub's regular file limit.
- Perform static text, secret, path, size, and repository-integrity checks only; do not execute or compile the project.
- Confirm README links and required repository files are present.

## Attribution

Preserve GPL-3.0 and explicitly credit `bubbliiiing/yolov7-pytorch` and `WongKinYiu/yolov7` as upstream sources.
