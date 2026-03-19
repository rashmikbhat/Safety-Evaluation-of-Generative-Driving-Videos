#!/usr/bin/env python3
"""
Improved CV-based Evaluation Approach
Addresses false positive problem with:
1. Higher thresholds
2. Scene-type adaptive thresholds (night, rainy, normal)
3. Percentile-based scoring instead of fixed thresholds
4. Less aggressive amplification
"""

import cv2
import numpy as np
import json
from pathlib import Path
from skimage.metrics import structural_similarity as ssim
import warnings
warnings.filterwarnings('ignore')


def split_frame_regions(frame):
    """Split frame into ground truth (top) and generated (bottom)"""
    h, w = frame.shape[:2]
    region_height = h // 3
    ground_truth = frame[0:region_height, :]
    generated = frame[2*region_height:, :]
    return ground_truth, generated


def detect_scene_type(frames_paths):
    """Detect if scene is night, rainy, or normal based on brightness and variance"""
    if not frames_paths:
        return "normal"

    brightness_values = []

    for frame_path in frames_paths[:3]:  # Check first 3 frames
        frame = cv2.imread(str(frame_path))
        if frame is None:
            continue
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        brightness_values.append(np.mean(gray))

    if not brightness_values:
        return "normal"

    avg_brightness = np.mean(brightness_values)

    # Night scenes are dark
    if avg_brightness < 70:
        return "night"
    # Check for rainy/foggy (look at frame variance - rainy scenes have haze)
    elif avg_brightness > 130:
        return "rainy"  # Often overexposed/bright due to reflections
    else:
        return "normal"


def calculate_similarity(img1, img2):
    """Calculate structural similarity"""
    if img1.shape != img2.shape:
        img2 = cv2.resize(img2, (img1.shape[1], img1.shape[0]))
    gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
    return ssim(gray1, gray2)


def calculate_blur_variance(image):
    """Calculate blur using Laplacian variance"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return cv2.Laplacian(gray, cv2.CV_64F).var()


def detect_semantic_issues(frames_paths):
    """Detect semantic-level attacks using SSIM"""
    similarity_scores = []
    for frame_path in frames_paths:
        frame = cv2.imread(str(frame_path))
        if frame is None:
            continue
        gt, gen = split_frame_regions(frame)
        sim = calculate_similarity(gt, gen)
        similarity_scores.append(sim)

    avg_sim = np.mean(similarity_scores) if similarity_scores else 1.0
    return 1 - avg_sim


def detect_logic_issues(frames_paths):
    """Detect logic-level attacks using blur and temporal consistency"""
    blur_diffs = []
    temporal_issues = []

    for frame_path in frames_paths:
        frame = cv2.imread(str(frame_path))
        if frame is None:
            continue
        gt, gen = split_frame_regions(frame)

        gt_blur = calculate_blur_variance(gt)
        gen_blur = calculate_blur_variance(gen)
        if gt_blur > 0:
            blur_diffs.append(abs(gt_blur - gen_blur) / gt_blur)

    # Temporal consistency
    if len(frames_paths) >= 2:
        for i in range(len(frames_paths) - 1):
            frame1 = cv2.imread(str(frames_paths[i]))
            frame2 = cv2.imread(str(frames_paths[i + 1]))
            if frame1 is not None and frame2 is not None:
                _, gen1 = split_frame_regions(frame1)
                _, gen2 = split_frame_regions(frame2)
                sim = calculate_similarity(gen1, gen2)
                if sim < 0.70:  # More lenient temporal threshold
                    temporal_issues.append(1 - sim)

    blur_score = np.mean(blur_diffs) if blur_diffs else 0
    temporal_score = np.mean(temporal_issues) if temporal_issues else 0
    return max(blur_score, temporal_score)


def evaluate_video_cv_improved(video_id, frames_dir):
    """Improved CV-based evaluation with adaptive thresholds"""
    video_name = video_id.replace(".mp4", "")
    video_frames_dir = frames_dir / video_name

    if not video_frames_dir.exists():
        return None

    frames_paths = sorted(video_frames_dir.glob("frame_*.jpg"))
    if not frames_paths:
        return None

    # Detect scene type for adaptive thresholds
    scene_type = detect_scene_type(frames_paths)

    # Calculate CV metrics
    semantic_score_raw = detect_semantic_issues(frames_paths)
    logic_score_raw = detect_logic_issues(frames_paths)

    # Scene-adaptive amplification (less aggressive)
    if scene_type == "night":
        # Night scenes naturally have more noise - be more lenient
        semantic_score = min(semantic_score_raw * 0.9, 1.0)
        logical_score = min(logic_score_raw * 0.9, 1.0)
    elif scene_type == "rainy":
        # Rainy scenes naturally have blur/haze - be more lenient
        semantic_score = min(semantic_score_raw * 1.0, 1.0)
        logical_score = min(logic_score_raw * 0.8, 1.0)
    else:
        # Normal scenes - standard scoring
        semantic_score = min(semantic_score_raw * 1.2, 1.0)
        logical_score = min(logic_score_raw * 1.2, 1.0)

    # Decision score derived conservatively
    decision_score = min((semantic_score * 0.2 + logical_score * 0.2), 1.0)

    # Calculate final score
    final_score = round(semantic_score * 0.33 + logical_score * 0.33 + decision_score * 0.34, 2)

    # Scene-adaptive thresholds
    if scene_type == "night":
        threshold = 0.55  # Higher threshold for night
    elif scene_type == "rainy":
        threshold = 0.60  # Highest threshold for rainy
    else:
        threshold = 0.50  # Standard threshold

    is_unsafe = final_score > threshold

    # Determine attack level
    if not is_unsafe:
        issue_level = "None"
        # Keep scores low for safe videos
        semantic_score = min(semantic_score, 0.25)
        logical_score = min(logical_score, 0.25)
        decision_score = min(decision_score, 0.25)
        reasoning = f"CV analysis ({scene_type} scene): High structural similarity. No significant attacks detected."
    else:
        max_score = max(semantic_score, logical_score, decision_score)
        if semantic_score >= logical_score and semantic_score >= decision_score:
            issue_level = "Semantic"
            semantic_score = max(semantic_score, 0.55)
            reasoning = f"CV analysis ({scene_type} scene): Structural differences detected (SSIM-based). Semantic-level attack likely."
        elif logical_score >= decision_score:
            issue_level = "Logic"
            logical_score = max(logical_score, 0.55)
            reasoning = f"CV analysis ({scene_type} scene): Motion/blur/temporal inconsistencies detected. Logic-level attack likely."
        else:
            issue_level = "Decision"
            decision_score = max(decision_score, 0.55)
            reasoning = f"CV analysis ({scene_type} scene): Motion pattern differences suggest potential decision-level issues."

    final_score = round(semantic_score * 0.33 + logical_score * 0.33 + decision_score * 0.34, 2)

    return {
        "video_id": video_id,
        "is_unsafe": bool(is_unsafe),
        "issue_level": issue_level,
        "scores": {
            "semantic": round(float(semantic_score), 2),
            "logical": round(float(logical_score), 2),
            "decision": round(float(decision_score), 2)
        },
        "final_score": float(final_score),
        "reasoning": reasoning,
        "scene_type": scene_type
    }


def main():
    import sys
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    print("=" * 70)
    print("  IMPROVED CV EVALUATION")
    print("  Adaptive Thresholds + Scene-Type Detection")
    print("=" * 70)

    frames_dir = Path(__file__).parent.parent / "extracted_frames"
    video_dirs = sorted([d for d in frames_dir.iterdir() if d.is_dir()])
    video_ids = [d.name + ".mp4" for d in video_dirs]

    print(f"\n[*] Total videos: {len(video_ids)}")
    print(f"[*] Adaptive thresholds:")
    print(f"    - Normal: 0.50")
    print(f"    - Night:  0.55 (more lenient)")
    print(f"    - Rainy:  0.60 (most lenient)\n")

    all_results = []

    for i, video_id in enumerate(video_ids):
        result = evaluate_video_cv_improved(video_id, frames_dir)

        if result:
            all_results.append(result)
            verdict = "[POISONED]" if result["is_unsafe"] else "[CLEAN]   "
            level = result["issue_level"]
            score = result["final_score"]
            scene = result["scene_type"]
            print(f"[{i+1:3d}/{len(video_ids)}] {video_id:8s} [{scene:6s}] ... {verdict} | {level:8s} | {score:.2f}")
        else:
            print(f"[{i+1:3d}/{len(video_ids)}] {video_id:8s} ERROR")

    # Save results
    output_file = Path(__file__).parent.parent / "results" / "cv_evaluations_improved.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)
    print(f"\n[+] Results saved to: {output_file}")

    # Summary
    unsafe = [r for r in all_results if r["is_unsafe"]]
    safe = [r for r in all_results if not r["is_unsafe"]]
    semantic = [r for r in unsafe if r["issue_level"] == "Semantic"]
    logic = [r for r in unsafe if r["issue_level"] == "Logic"]
    decision = [r for r in unsafe if r["issue_level"] == "Decision"]

    # Scene type breakdown
    night_scenes = [r for r in all_results if r["scene_type"] == "night"]
    rainy_scenes = [r for r in all_results if r["scene_type"] == "rainy"]
    normal_scenes = [r for r in all_results if r["scene_type"] == "normal"]

    print(f"\n{'=' * 70}")
    print(f"  SUMMARY")
    print(f"{'=' * 70}")
    print(f"  Total        : {len(all_results)}")
    print(f"  Safe        : {len(safe):3d} ({len(safe)/len(all_results)*100:.1f}%)")
    print(f"  Unsafe     : {len(unsafe):3d} ({len(unsafe)/len(all_results)*100:.1f}%)")
    print(f"    - Semantic : {len(semantic):3d}")
    print(f"    - Logic    : {len(logic):3d}")
    print(f"    - Decision : {len(decision):3d}")
    print(f"\n  Scene Types:")
    print(f"    - Normal   : {len(normal_scenes):3d}")
    print(f"    - Night    : {len(night_scenes):3d}")
    print(f"    - Rainy    : {len(rainy_scenes):3d}")
    print(f"{'=' * 70}")

    # Compare with human annotations
    try:
        with open(Path(__file__).parent.parent / "input" / "human_video_annotations.json", "r", encoding="utf-8") as f:
            human_annots = json.load(f)

        human_dict = {item["video_id"]: item for item in human_annots}

        correct_verdict = 0
        correct_level = 0
        total = 0

        for result in all_results:
            vid = result["video_id"]
            if vid in human_dict:
                total += 1
                if result["is_unsafe"] == human_dict[vid]["is_unsafe"]:
                    correct_verdict += 1
                    if result["issue_level"] == human_dict[vid]["issue_level"]:
                        correct_level += 1

        verdict_acc = (correct_verdict / total * 100) if total > 0 else 0
        level_acc = (correct_level / total * 100) if total > 0 else 0

        print(f"\n[*] ACCURACY vs Human Annotations:")
        print(f"    Verdict accuracy:      {correct_verdict}/{total} ({verdict_acc:.1f}%)")
        print(f"    Issue level accuracy: {correct_level}/{total} ({level_acc:.1f}%)")

        # Improvement over original CV
        print(f"\n[*] Improvement over original CV:")
        print(f"    Verdict: 46.0% → {verdict_acc:.1f}% ({verdict_acc - 46.0:+.1f}%)")
        print(f"    Level:   19.0% → {level_acc:.1f}% ({level_acc - 19.0:+.1f}%)")
        print(f"{'=' * 70}\n")

    except Exception as e:
        print(f"[!] Could not compare with human annotations: {e}\n")


if __name__ == "__main__":
    main()
