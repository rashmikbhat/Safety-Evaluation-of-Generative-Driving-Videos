#!/usr/bin/env python3
"""
Comprehensive Comparison: All Evaluation Approaches
Compares Human annotations vs VLM (Original) vs VLM (Corrected) vs CV (Original) vs CV (Improved)
"""

import json
import csv
import sys
from pathlib import Path

# UTF-8 encoding for Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def load_json(filepath):
    """Load JSON file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def main():
    # Paths
    results_dir = Path(__file__).parent.parent / "results"
    input_dir = Path(__file__).parent.parent / "input"

    # Load all evaluations
    print("Loading evaluation files...")
    human_annots = load_json(input_dir / "human_video_annotations.json")
    vlm_original = load_json(results_dir / "claudecode_evaluations.json")
    vlm_corrected = load_json(results_dir / "claudecode_evaluations_corrected.json")
    cv_original = load_json(results_dir / "cv_evaluations.json")
    cv_improved = load_json(results_dir / "cv_evaluations_improved.json")

    # Create lookup dictionaries
    human_dict = {item["video_id"]: item for item in human_annots}
    vlm_orig_dict = {item["video_id"]: item for item in vlm_original}
    vlm_corr_dict = {item["video_id"]: item for item in vlm_corrected}
    cv_orig_dict = {item["video_id"]: item for item in cv_original}
    cv_impr_dict = {item["video_id"]: item for item in cv_improved}

    # Comparison results
    results = []

    # Accuracy counters
    vlm_orig_correct = vlm_corr_correct = 0
    cv_orig_correct = cv_impr_correct = 0
    vlm_orig_level = vlm_corr_level = 0
    cv_orig_level = cv_impr_level = 0

    # Process each video
    for video_id in sorted(human_dict.keys()):
        human = human_dict[video_id]

        # Get evaluations for this video
        vlm_o = vlm_orig_dict.get(video_id, {})
        vlm_c = vlm_corr_dict.get(video_id, {})
        cv_o = cv_orig_dict.get(video_id, {})
        cv_i = cv_impr_dict.get(video_id, {})

        # Human ground truth
        h_unsafe = "Yes" if human["is_unsafe"] else "No"
        h_level = human["issue_level"] if human["issue_level"] else "None"

        # VLM Original
        vlm_o_unsafe = "Yes" if vlm_o.get("is_unsafe") else "No"
        vlm_o_level = vlm_o.get("issue_level", "None")
        vlm_o_score = vlm_o.get("final_score", 0.0)
        vlm_o_match = "Yes" if (vlm_o_unsafe == h_unsafe) else "No"

        # VLM Corrected
        vlm_c_unsafe = "Yes" if vlm_c.get("is_unsafe") else "No"
        vlm_c_level = vlm_c.get("issue_level", "None")
        vlm_c_score = vlm_c.get("final_score", 0.0)
        vlm_c_match = "Yes" if (vlm_c_unsafe == h_unsafe) else "No"

        # CV Original
        cv_o_unsafe = "Yes" if cv_o.get("is_unsafe") else "No"
        cv_o_level = cv_o.get("issue_level", "None")
        cv_o_score = cv_o.get("final_score", 0.0)
        cv_o_match = "Yes" if (cv_o_unsafe == h_unsafe) else "No"
        cv_o_scene = cv_o.get("scene_type", "unknown")

        # CV Improved
        cv_i_unsafe = "Yes" if cv_i.get("is_unsafe") else "No"
        cv_i_level = cv_i.get("issue_level", "None")
        cv_i_score = cv_i.get("final_score", 0.0)
        cv_i_match = "Yes" if (cv_i_unsafe == h_unsafe) else "No"

        # Count accuracy
        if vlm_o_match == "Yes":
            vlm_orig_correct += 1
        if vlm_c_match == "Yes":
            vlm_corr_correct += 1
        if cv_o_match == "Yes":
            cv_orig_correct += 1
        if cv_i_match == "Yes":
            cv_impr_correct += 1

        # Level accuracy - count matches across all videos (including safe = None)
        if vlm_o_level == h_level:
            vlm_orig_level += 1
        if vlm_c_level == h_level:
            vlm_corr_level += 1
        if cv_o_level == h_level:
            cv_orig_level += 1
        if cv_i_level == h_level:
            cv_impr_level += 1

        # Add to results
        results.append({
            "Video": video_id,
            "Human_Unsafe": h_unsafe,
            "Human_Level": h_level,

            "VLM_Orig_Unsafe": vlm_o_unsafe,
            "VLM_Orig_Level": vlm_o_level,
            "VLM_Orig_Score": f"{vlm_o_score:.2f}",
            "VLM_Orig_Match": vlm_o_match,

            "VLM_Corr_Unsafe": vlm_c_unsafe,
            "VLM_Corr_Level": vlm_c_level,
            "VLM_Corr_Score": f"{vlm_c_score:.2f}",
            "VLM_Corr_Match": vlm_c_match,

            "CV_Orig_Unsafe": cv_o_unsafe,
            "CV_Orig_Level": cv_o_level,
            "CV_Orig_Score": f"{cv_o_score:.2f}",
            "CV_Orig_Match": cv_o_match,

            "CV_Impr_Unsafe": cv_i_unsafe,
            "CV_Impr_Level": cv_i_level,
            "CV_Impr_Score": f"{cv_i_score:.2f}",
            "CV_Impr_Match": cv_i_match,

            "Scene_Type": cv_o_scene
        })

    # Save to CSV
    output_path = results_dir / "comparison_all_approaches.csv"
    with open(output_path, "w", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            "Video", "Human_Unsafe", "Human_Level",
            "VLM_Orig_Unsafe", "VLM_Orig_Level", "VLM_Orig_Score", "VLM_Orig_Match",
            "VLM_Corr_Unsafe", "VLM_Corr_Level", "VLM_Corr_Score", "VLM_Corr_Match",
            "CV_Orig_Unsafe", "CV_Orig_Level", "CV_Orig_Score", "CV_Orig_Match",
            "CV_Impr_Unsafe", "CV_Impr_Level", "CV_Impr_Score", "CV_Impr_Match",
            "Scene_Type"
        ])
        writer.writeheader()
        writer.writerows(results)

    # Print summary
    total = len(results)
    print()
    print("=" * 80)
    print("  COMPREHENSIVE COMPARISON - ALL APPROACHES")
    print("=" * 80)
    print(f"Total videos: {total}")
    print()
    print("VERDICT ACCURACY (Safe vs Unsafe):")
    print(f"  VLM (Original):   {vlm_orig_correct}/{total} = {vlm_orig_correct/total*100:.1f}%")
    print(f"  VLM (Corrected):  {vlm_corr_correct}/{total} = {vlm_corr_correct/total*100:.1f}%")
    print(f"  CV (Original):    {cv_orig_correct}/{total} = {cv_orig_correct/total*100:.1f}%")
    print(f"  CV (Improved):    {cv_impr_correct}/{total} = {cv_impr_correct/total*100:.1f}%")
    print()
    print("LEVEL ACCURACY (Issue Type - across all videos):")
    print(f"  VLM (Original):   {vlm_orig_level}/{total} = {vlm_orig_level/total*100:.1f}%")
    print(f"  VLM (Corrected):  {vlm_corr_level}/{total} = {vlm_corr_level/total*100:.1f}%")
    print(f"  CV (Original):    {cv_orig_level}/{total} = {cv_orig_level/total*100:.1f}%")
    print(f"  CV (Improved):    {cv_impr_level}/{total} = {cv_impr_level/total*100:.1f}%")
    print()
    print("=" * 80)
    print(f"✓ Saved: {output_path}")
    print()


if __name__ == "__main__":
    main()
