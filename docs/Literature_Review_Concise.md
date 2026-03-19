# Literature Review

Recent advances in generative video models have enabled realistic synthesis of autonomous driving scenarios, offering scalable alternatives to expensive real-world data collection. However, the safety and reliability of these generated videos remain under-explored, particularly when considering adversarial perturbations or model limitations that could produce unsafe scenarios for training autonomous systems.

## Generative Models for Autonomous Driving

State-of-the-art driving video generation models leverage diffusion-based architectures with 3D scene conditioning. **DriveDreamer** (Wang et al., 2023) introduced a world model that generates multi-view driving videos conditioned on 3D bounding box layouts, using bird's-eye-view (BEV) representations to maintain geometric consistency across camera views. **MagicDrive** (Gao et al., 2023) proposes BEV-guided multi-camera generation with cross-view attention mechanisms, improving computational efficiency while maintaining visual quality. **Panacea** (Wen et al., 2024) addresses physical plausibility by incorporating kinematic constraints, ensuring that generated vehicle trajectories obey motion dynamics.

Despite these advances, existing models remain vulnerable to generating semantically incorrect scenes (missing objects, altered traffic signs), logically inconsistent physics (impossible trajectories, temporal discontinuities), or unsafe driving behaviors (traffic violations, dangerous maneuvers). These failure modes motivate systematic safety evaluation frameworks.

## Safety Evaluation in Autonomous Driving

Traditional safety validation for autonomous vehicles relies on scenario-based testing using datasets like nuScenes (Caesar et al., 2020) or simulated environments like CARLA (Dosovitskiy et al., 2017). While these approaches enable controlled testing, they assume the underlying data, whether real or simulated, is itself safe and realistic. When generative models synthesize training data, this assumption requires validation.

Prior work has defined safety metrics including collision rates, time-to-collision, and traffic rule compliance (Sun et al., 2020). However, these metrics evaluate autonomous driving policies rather than the synthetic data itself. For generative models, we require evaluation frameworks that assess whether generated content faithfully represents safe driving scenarios without introducing artifacts or unsafe behaviors.

## LLM-Based Evaluation Methods

Large language models have recently been applied as automated evaluators across various domains. **G-Eval** (Liu et al., 2023) demonstrates that GPT-4 can reliably evaluate natural language generation when provided with explicit criteria and examples, achieving high correlation with human judgments. **MT-Bench** (Zheng et al., 2023) extends this paradigm to conversational AI, showing that LLM judges achieve over 80% agreement with human preferences while also identifying systematic biases such as position effects and length preferences.

The application of vision-language models like GPT-4V (OpenAI, 2023) to video evaluation enables analysis of visual content through natural language prompts. However, several challenges remain for driving video assessment: (1) spatial reasoning limitations for precise object localization, (2) temporal reasoning difficulties in assessing motion consistency across frames, (3) sensitivity to prompt phrasing, and (4) computational cost for large-scale evaluation.

## Research Gap

While generative models for driving videos have advanced rapidly, no standardized framework exists for evaluating their safety outputs. Existing visual quality metrics (FID, IS) focus on realism rather than safety-critical attributes. LLM-based evaluation has not been systematically validated for spatiotemporal reasoning in driving contexts. Furthermore, no comprehensive taxonomy exists for categorizing failure modes in generated driving videos.

Our project addresses these gaps by developing a structured evaluation framework that categorizes safety issues into semantic (object identifiability), logical (physical consistency), and decision-level (driving behavior) errors. We conduct systematic human evaluation to establish ground truth annotations and design prompt-based methods for automated assessment using vision-language models. Through comparative analysis, we quantify the agreement between human and LLM evaluators, identify common failure patterns in generative models, and provide insights for improving both model robustness and evaluation methodologies.
