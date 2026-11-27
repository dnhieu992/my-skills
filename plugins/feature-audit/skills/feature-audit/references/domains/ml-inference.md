# Domain: ML inference

Tags: ml-inference, model-serving, computer-vision, video, camera, gpu, threshold, detection, alerting

## Model and preprocessing parity
- Is inference preprocessing identical to training (image size, resize/letterbox, color order, normalization)? Two pipelines running the same model at different sizes or thresholds will see different things.
- Is the deployed model version the one evaluated? How is it pinned and verified at load time?
- Class names and IDs: does a retrained model keep the same mapping, or does a config refer to classes by index?

## Thresholds and rules
- Where did each threshold come from (evaluated on which data)? Does it hold for every site, camera, lighting and season?
- Rules combining detections (A near B, A inside zone): what happens with no detection, many detections, overlapping masks, objects at the frame border?
- Temporal rules (N sightings in T seconds): does a dropped frame or a slower frame rate break them? Is time taken from frame timestamps or the wall clock?

## Input reality
- Cameras: offline, frozen frame, reconnecting, resolution or codec change, night/IR mode, rain, glare, a lens moved after zones were drawn.
- Variable frame rate and latency: does the pipeline fall behind and process stale frames? Is there a backlog limit?
- Zones and coordinates: defined in which resolution? Do they still match after a resolution change?

## Resources
- GPU memory with several models or streams; what happens when it runs out (crash, silent CPU fallback, skipped frames)?
- Throughput when the number of cameras grows; is per-camera load bounded?
- Model loading time at startup vs health checks.

## Alerts and feedback
- Alert rate limits: cooldowns per camera or per object? Can one flickering detection spam alerts?
- Does the alert evidence (image, clip) match the moment of the decision, not a later frame?
- How are false positives reviewed, and does that feedback reach thresholds or training data?
- Silent failure: if the model stops detecting anything, does anyone notice? Is "zero alerts" monitored?
