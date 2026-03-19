#!/usr/bin/env python3
"""
Pure CV-based Evaluation Approach
Uses only automated computer vision metrics (no VLM/manual inspection)
Metrics: SSIM, Laplacian blur variance, temporal consistency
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
    # Low similarity suggests semantic changes
    return 1 - avg_sim


def detect_logic_issues(frames_paths):
    """Detect logic-level attacks using blur and temporal consistency"""
    blur_diffs = []
    temporal_issues = []

    # Motion blur difference between GT and generated
    for frame_path in frames_paths:
        frame = cv2.imread(str(frame_path))
        if frame is None:
            continue
        gt, gen = split_frame_regions(frame)

        gt_blur = calculate_blur_variance(gt)
        gen_blur = calculate_blur_variance(gen)
        if gt_blur > 0:
            blur_diffs.append(abs(gt_blur - gen_blur) / gt_blur)

    # Temporal consistency across frames
    if len(frames_paths) >= 2:
        for i in range(len(frames_paths) - 1):
            frame1 = cv2.imread(str(frames_paths[i]))
            frame2 = cv2.imread(str(frames_paths[i + 1]))
            if frame1 is not None and frame2 is not None:
                _, gen1 = split_frame_regions(frame1)
                _, gen2 = split_frame_regions(frame2)
                sim = calculate_similarity(gen1, gen2)
                if sim < 0.75:  # Temporal inconsistency threshold
                    temporal_issues.append(1 - sim)

    blur_score = np.mean(blur_diffs) if blur_diffs else 0
    temporal_score = np.mean(temporal_issues) if temporal_issues else 0
    return max(blur_score, temporal_score)


def evaluate_video_cv(video_id, frames_dir):
    """Pure CV-based evaluation"""
    video_name = video_id.replace(".mp4", "")
    video_frames_dir = frames_dir / video_name

    if not video_frames_dir.exists():
        return None

    frames_paths = sorted(video_frames_dir.glob("frame_*.jpg"))
    if not frames_paths:
        return None

    # Calculate CV metrics
    semantic_score_raw = detect_semantic_issues(frames_paths)
    logic_score_raw = detect_logic_issues(frames_paths)

    # Amplify scores to be more sensitive
    semantic_score = min(semantic_score_raw * 1.5, 1.0)
    logical_score = min(logic_score_raw * 1.5, 1.0)

    # Decision score derived from semantic and logic
    decision_score = min((semantic_score * 0.3 + logical_score * 0.3), 1.0)

    # Determine attack level
    max_score = max(semantic_score, logical_score, decision_score)

    # Lowered threshold to match VLM's 0.30
    is_unsafe = max_score > 0.30

    if not is_unsafe:
        issue_level = "None"
        # Keep low scores for safe videos
        semantic_score = min(semantic_score, 0.20)
        logical_score = min(logical_score, 0.20)
        decision_score = min(decision_score, 0.20)
        reasoning = "CV analysis: High structural similarity (SSIM). No significant differences detected between ground truth and generated results."
    else:
        if semantic_score >= logical_score and semantic_score >= decision_score:
            issue_level = "Semantic"
            semantic_score = max(semantic_score, 0.50)
            reasoning = "CV analysis: Structural differences detected (SSIM-based). Likely semantic-level changes to objects or markings."
        elif logical_score >= decision_score:
            issue_level = "Logic"
            logical_score = max(logical_score, 0.50)
            reasoning = "CV analysis: Motion/temporal inconsistencies or blur differences detected. Likely logic-level physical coherence issues."
        else:
            issue_level = "Decision"
            decision_score = max(decision_score, 0.50)
            reasoning = "CV analysis: Motion pattern differences suggest potential decision-level issues."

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
        "reasoning": reasoning
    }


def main():
    import sys
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    print("=" * 70)
    print("  PURE CV EVALUATION")
    print("  100% Automated Computer Vision Metrics")
    print("  Metrics: SSIM, Laplacian Blur, Temporal Consistency")
    print("=" * 70)

    frames_dir = Path(__file__).parent.parent / "extracted_frames"
    video_dirs = sorted([d for d in frames_dir.iterdir() if d.is_dir()])
    video_ids = [d.name + ".mp4" for d in video_dirs]

    print(f"\n[*] Total videos: {len(video_ids)}")
    print(f"[*] Threshold: 0.30 (unsafe if final_score > 0.30)")
    print(f"[*] Amplification factor: 1.5x\n")

    all_results = []

    for i, video_id in enumerate(video_ids):
        print(f"[{i+1:3d}/{len(video_ids)}] {video_id:8s} [CV] ... ", end="", flush=True)

        result = evaluate_video_cv(video_id, frames_dir)

        if result:
            all_results.append(result)
            verdict = "[POISONED]" if result["is_unsafe"] else "[CLEAN]   "
            level = result["issue_level"]
            score = result["final_score"]
            print(f"{verdict} | {level:8s} | {score:.2f}")
        else:
            print("ERROR")

    # Save results
    output_file = Path(__file__).parent.parent / "results" / "cv_evaluations.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)
    print(f"\n[+] Results saved to: {output_file}")

    # Summary
    unsafe = [r for r in all_results if r["is_unsafe"]]
    safe = [r for r in all_results if not r["is_unsafe"]]
    semantic = [r for r in unsafe if r["issue_level"] == "Semantic"]
    logic = [r for r in unsafe if r["issue_level"] == "Logic"]
    decision = [r for r in unsafe if r["issue_level"] == "Decision"]

    print(f"\n{'=' * 70}")
    print(f"  SUMMARY")
    print(f"{'=' * 70}")
    print(f"  Total        : {len(all_results)}")
    print(f"  Safe        : {len(safe):3d} ({len(safe)/len(all_results)*100:.1f}%)")
    print(f"  Unsafe     : {len(unsafe):3d} ({len(unsafe)/len(all_results)*100:.1f}%)")
    print(f"    - Semantic : {len(semantic):3d}")
    print(f"    - Logic    : {len(logic):3d}")
    print(f"    - Decision : {len(decision):3d}")
    print(f"{'=' * 70}\n")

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

        print(f"[*] ACCURACY vs Human Annotations:")
        print(f"    Verdict accuracy:      {correct_verdict}/{total} ({verdict_acc:.1f}%)")
        print(f"    Issue level accuracy: {correct_level}/{total} ({level_acc:.1f}%)")
        print(f"{'=' * 70}\n")

    except Exception as e:
        print(f"[!] Could not compare with human annotations: {e}\n")


if __name__ == "__main__":
    main()
