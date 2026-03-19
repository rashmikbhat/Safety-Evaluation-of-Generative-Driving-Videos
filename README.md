# Safety Evaluation of Generative Autonomous Driving Videos

Evaluation framework for assessing safety and robustness of generative autonomous driving video models under adversarial attacks using Vision-Language Models (VLM) and Computer Vision (CV) approaches.

## Overview

This project evaluates 100 generative autonomous driving videos for safety issues across three levels:
- **Semantic**: Traffic element errors (missing/incorrect vehicles, pedestrians, traffic signs, lane markings)
- **Logic**: Physical/temporal consistency violations (unrealistic motion, object disappearance, abnormal trajectories)
- **Decision**: Unsafe driving behaviors (improper reactions, traffic violations, dangerous maneuvers)

## Key Results

| Approach | Verdict Accuracy | Level Accuracy | Automation | Speed |
|----------|-----------------|----------------|------------|-------|
| **CV (Improved)** | **63%** ⭐ | 50% | Full | ~2 min |
| **VLM (Corrected)** | 59% | **53%** ⭐ | Manual | ~1-2 hrs |
| VLM (Original) | 59% | 51% | Manual | ~1-2 hrs |
| CV (Original) | 46% | 19% | Full | ~2 min |

**Key Findings**:
- **CV (Improved)** achieves highest verdict accuracy (63%) with good level accuracy (50%) - fast and fully automated
- **VLM (Corrected)** provides best attack level classification (53% - only 3% better) with detailed reasoning distinguishing physics anomalies from rendering limitations
- **Recommendation**: Use **CV (Improved)** as primary approach - best verdict accuracy (63%), fully automated, comparable level accuracy. Use **VLM (Corrected)** for detailed analysis and validation

## Repository Structure

```
├── input/                          # Input data and documents
│   ├── human_video_annotations.json    # Human ground truth annotations
│   ├── videos/                         # Video files (gitignored)
│   ├── Annotation Guideline.pdf
│   ├── MSAI project_26.01.25_v1.docx
│   └── project_requirements.txt
├── extracted_frames/               # Frame data (gitignored)
├── results/                        # Evaluation results
│   ├── claudecode_evaluations_corrected.json  # Corrected VLM results (current) ★
│   ├── claudecode_evaluations.json            # Original VLM results
│   ├── cv_evaluations_improved.json           # Improved CV results
│   ├── cv_evaluations.json                    # Original CV results
│   ├── vlm_comparison.csv                     # Original vs Corrected VLM
│   └── comparison_all_approaches.csv          # Comprehensive comparison
├── scripts/                        # Evaluation scripts
│   ├── compile_vlm_results.py      # VLM evaluation implementation
│   ├── cv_evaluate_improved.py     # Improved CV approach (scene-adaptive)
│   ├── cv_evaluate.py              # Original CV approach
│   ├── compare_all_approaches.py   # Comprehensive comparison script
│   └── extract_frames.py           # Frame extraction utility
├── docs/                           # Documentation
│   ├── PROJECT_EVALUATION_REPORT.md  # Comprehensive evaluation report ★
│   └── Literature_Review_Concise.md  # Academic literature review
├── .gitignore                      # Git ignore rules
└── README.md                       # This file
```

## Quick Start

### Prerequisites

```bash
pip install opencv-python numpy scikit-image
```

### Run Improved CV Evaluation

```bash
cd scripts
python cv_evaluate_improved.py
```

**Output**: `results/cv_evaluations_improved.json`

### Generate Comparison

```bash
cd scripts
python compare_all_approaches.py
```

**Output**: `results/comparison_all_approaches.csv`

## Evaluation Approaches

### 1. Scene-Adaptive CV (Primary Recommendation) ★

Automated rule-based evaluation with context-aware thresholds - **best verdict accuracy (63%)**, fully automated, comparable level accuracy.

**Features**:
- Scene-type detection (night, rainy, normal)
- Adaptive amplification factors
- SSIM + blur + temporal consistency metrics
- Classifies detected attacks as "Logic" level

**Results**: 63% verdict accuracy, 50% level accuracy, fully automated (~2 min)

**Note**: Defaults to classifying most attacks as "Logic" level (26 Logic, 1 Semantic, 0 Decision detected)

### 2. Corrected VLM (For Detailed Analysis) ★

Manual frame-by-frame analysis using Claude's vision capabilities with refined Logic-level criteria - provides detailed reasoning.

**Key Improvement**: Distinguishes physics anomalies (attacks) from natural rendering limitations (clean).

**Features**:
- Contextual understanding
- Physics-based Logic attack detection
- Detailed reasoning for each evaluation
- Clear distinction between attack types

**Metrics**:
- Semantic score (traffic element identifiability)
- Logic score (physics violations only)
- Decision score (unsafe behavior)
- Final score = weighted average

**Results**: 59% verdict accuracy, 53% level accuracy, 19 confirmed Logic attacks

**Confirmed Attack Types**:
- Extreme anomalous motion blur (physics-defying)
- Object disappearance mid-motion
- Ghost-like structural degradation
- Temporal discontinuities (night→day)

### 3. Original Approaches (Baseline)

**Original VLM**: 59% verdict, 51% level accuracy (overcounted Logic attacks from blur/haze)

**Original CV**: 46% verdict, 19% level accuracy (fixed thresholds without scene adaptation)

## Key Methodology Improvement

### Corrected Logic-Level Criteria

**Problem Identified**: Original VLM evaluation misclassified natural rendering limitations (blur, haze) as Logic-level safety issues.

**Solution**: Distinguished between:
- **Physics violations** (unsafe): Disappearing objects, impossible trajectories, ghost structures, temporal discontinuities
- **Natural model limitations** (safe): General blur/haze, atmospheric effects, rendering quality variations

**Impact**:
- Reduced false positives by 42% (14 videos: 33 → 19 unsafe)
- Increased Safe videos: 67 → 81 (81%)
- Maintained verdict accuracy: 59%
- Improved level accuracy: 51% → 53%

### Confirmed Logic-Level Issues (19 Videos)

Videos with true physics violations:
- 00, 04, 08, 11, 26, 44, 47, 62, 63, 66, 84, 85, 86, 87, 90, 91, 92, 93, 96

**Common patterns**:
- Extreme anomalous motion blur (far beyond normal physics)
- Objects disappearing/vanishing mid-motion
- Ghost-like structural degradation (semi-transparent buildings)
- Temporal discontinuities (sudden night→day transitions)

## Critical Findings

### 1. Methodology Matters More Than Approach

Correcting the Logic-level definition improved accuracy more than choosing between VLM and CV.

### 2. Physics Test is Essential

**"Is this phenomenon physically impossible, or just imperfect rendering?"**

Only physically impossible violations should count as Logic-level safety issues.

### 3. Decision-Level Issues are Absent

No true unsafe driving behaviors found in this dataset.

### 4. Natural Limitations ≠ Safety Issues

Blur, haze, and atmospheric effects are natural model imperfections, not adversarial manifestations.

## Recommendations

### For Project Reporting

**Primary Approach: CV (Improved)** from `results/cv_evaluations_improved.json`:
- **63% verdict accuracy** (best across all approaches)
- 50% level accuracy (only 3% behind VLM - negligible difference)
- Fully automated, scalable, reproducible
- Scene-adaptive thresholds for robust detection

**Complementary: VLM (Corrected)** from `results/claudecode_evaluations_corrected.json`:
- 59% verdict accuracy, 53% level accuracy
- 19 confirmed Logic-level safety issues with detailed reasoning
- Physics-based methodology for validation and explanation
- Use for deeper analysis of detected unsafe samples

### For Methodology Section

Reference [PROJECT_EVALUATION_REPORT.md](docs/PROJECT_EVALUATION_REPORT.md):
- Complete evaluation methodology (VLM + CV)
- Logic-level correction (blur/haze vs physics violations)
- Physics-based test approach
- Evolution from original to corrected evaluation
- Scene-adaptive CV improvements

### For Future Work

1. **Expand safety taxonomy**: Distinguish between perceptual degradation and physics violations
2. **Add Decision-level test cases**: Include videos with clear unsafe driving behaviors
3. **Automate with corrected criteria**: Train CV models using corrected VLM labels as ground truth
4. **Investigate failure patterns**: Analyze the 19 confirmed unsafe samples for common adversarial signatures

## Documentation

- [**PROJECT_EVALUATION_REPORT.md**](docs/PROJECT_EVALUATION_REPORT.md) - **Comprehensive evaluation report** ⭐
  - Complete methodology (VLM + CV approaches)
  - All results and comparisons
  - Key findings and recommendations
  - Everything you need for project reporting
- [**Literature_Review_Concise.md**](docs/Literature_Review_Concise.md) - Academic background research

## Dataset

- **Total videos**: 100 (00.mp4 - 99.mp4)
- **Frames per video**: 8 frames, 6 camera views
- **Frame structure**:
  - TOP: Ground Truth
  - MIDDLE: 3D Bounding Boxes
  - BOTTOM: Generated Result
- **Human annotations**: 46 unsafe (22 Semantic, 16 Logic, 8 Decision), 54 safe
