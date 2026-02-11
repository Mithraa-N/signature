# Technical Design Document: Signature Analysis via Stroke-Line Distributions

**Date:** 2026-02-11  
**Project:** Forensic Stroke-Line Analysis System  
**Role:** Research Engineer & Forensic Analyst

---

## 1. Formal Mathematical Definition

We define a handwritten signature $S$ as a finite set of $N$ trajectories in $\mathbb{R}^2$, where each trajectory $T_i$ is a sequence of points $(x, y, t)$ (if temporal data is available) or $(x, y)$ (for static images).

**Cloud of Line Distribution ($\mathcal{C}$):**
A signature is modeled as a set of discrete stroke segments $s \in \mathcal{S}$. Each segment $s$ is approximated by a linear primitive defined by a tuple $(\theta, l, \kappa, \Delta \phi)$, where:
- $\theta \in [0, \pi)$: Orientation (angle relative to the horizontal axis).
- $l \in \mathbb{R}^+$: Normalized length.
- $\kappa$: Local curvature (approximated as the inverse of the radius of the osculating circle).
- $\Delta \phi$: Directional transition (the change in angle between contiguous segments).

The **Cloud of Line Distribution** is the joint probability density function:
$$ P(\theta, l, \kappa, \Delta \phi) = \frac{1}{|\mathcal{S}|} \sum_{s \in \mathcal{S}} \delta(s - s_i) $$
where $\delta$ is the Dirac delta function or a smoothing kernel. In practice, this is represented as a marginal or joint histogram over the feature space.

**Segmentation Process:**
Strokes are segmented at points of maximum curvature or velocity minima (if temporal data exists). For static images, we use a constant-arc-length sampling or recursive subdivision until the approximation error (Perpendicular Distance) falls below a threshold $\epsilon$.

---

## 2. Feature Validity Audit

| Feature | Forensic/Writing Habit | Statistical Meaning | Confounding Factors |
| :--- | :--- | :--- | :--- |
| **Orientation ($\theta$)** | Slant habit; influenced by pen grip and wrist pivot. | Peak density in $\theta$ reflects dominant slant. | Paper orientation, surface incline, desk height. |
| **Normalized Length ($l$)** | Fluency and "speed" (longer strokes often imply higher velocity in ballistic motion). | Distribution of stroke sizes; identifies "choppy" vs. "fluid" writers. | Scanning resolution, pen bleed, signature size scaling. |
| **Curvature ($\kappa$)** | Motor control precision; identifies angular (Germanic style) vs. loopy (Latin style) scripts. | Variance in $\kappa$ indicates complexity of motor programs. | Stroke width (heavy ink can mask high-frequency curvature). |
| **Directional Transition ($\Delta \phi$)** | Connectivity and ligature habits; how the writer transitions between discrete movements. | Measures the "abruptness" of writing. | Image noise, pixel quantization at low resolutions. |

---

## 3. Stroke Extraction Robustness

### Failure Modes in Skeletonization
1. **Spurious Spurs:** Noise in the binary image creates "hairs" on the skeleton.
2. **Junction Distortion:** The intersection of two strokes (e.g., an 'X' or 'f') causes the skeleton to deviate from the true stroke center.
3. **Broken Connectivity:** Low pressure or "dry" pen ink leads to fragmented strokes.

### Mitigation Strategies
- **Pruning:** Remove skeleton branches shorter than a significance threshold based on the median stroke width ($W_{med}$).
- **Iterative Adaptive Thresholding (Niblack/Sauvola):** Handle non-uniform lighting and ink gradients before binarization.
- **Path Reconnection:** Use a Kalman-filter-like approach to bridge gaps if the endpoint tangents are aligned within a $\sigma$ range.

---

## 4. Distribution Modeling Choices

| Methodology | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Histogram-based** | Extremely fast; fixed-length feature vector. | Sensitive to bin edges; ignores local topology. | **Recommended** for hackathon-scale for simplicity. |
| **Kernel Density (KDE)** | Smooth; better representation of underlying habits. | Computationally expensive; requires bandwidth tuning. | Secondary preference for higher precision. |
| **Learned Embeddings** | Captures non-linear relationships and context. | Opaque; requires large datasets; "Black Box" nature. | **Rejected** for this specific forensic task due to lack of interpretability. |

**Justification:** For a valid forensic pipeline, the **histogram-based approach** (with circular wrapping for $\theta$) is most appropriate as it allows direct inspection: "High density at $45^\circ$ confirms a right-leaning slant."

---

## 5. Discriminative Power Analysis

- **High Encode Potential:** The ratio of high-curvature to low-curvature strokes ($\kappa_{high} / \kappa_{low}$) is strongly tied to script families (e.g., Cyrillic vs. Latin vs. Arabic).
- **Weak/Misleading Features:** Total ink area or global bounding box dimensions. These are easily manipulated by the writer and are highly dependent on the "available space" rather than internal habit.
- **Directional Transitions ($\Delta \phi$):** These are hypothesized to be the most "hard-wired" habits, as they represent the transitions between stored motor impulses.

---

## 6. Experimental Design

### Evaluation Protocol
- **Dataset:** Must include multiple scripts (Latin, Hanzi, Arabic) across multiple subjects (at least 50 per script).
- **Train-Test Split:** Group-wise split (User A's signatures should never appear in both training and testing).
- **Metrics:** 
    - **Jensen-Shannon Divergence:** To measure overlap between individual distributions.
    - **Kullback-Leibler (KL) Divergence:** To evaluate how much information is lost when approximating a script habit.
    - **Entropy ($H$):** To measure the "predictability" or "stylization" of a signature.

---

## 7. Interpretability Enforcement

The system must output a **"Forensic Evidence Report"** instead of a single probability score.
- **Statistic:** "The orientation distribution peaked at $72^\circ$, which is $2.4\sigma$ from the script mean of $45^\circ$."
- **Visualization:** Overlay the skeleton segments colored by their curvature $\kappa$.
- **Constraint:** Rejection of neural network "attention maps" unless they can be mapped back to these specific geometric primitives.

---

## 8. Limitations & Boundary Conditions

1. **Origin Fallacy:** The model **cannot** determine the nationality of a writer. It can only determine script-style confluence (e.g., "This signature exhibits features common in Cyrillic-taught motor patterns").
2. **Medium Sensitivity:** Performance on signatures written on digital tablets vs. paper/ink may vary significantly due to friction coefficients.
3. **Complexity Ceiling:** For very short or "dot-line" signatures (initials), the distribution lacks sufficient samples to be statistically significant.

---

## 9. Ablation & Stress Testing

- **Feature Necessity:** Systematically remove orientation information (rotate signatures randomly) to see if curvature/length alone can distinguish scripts.
- **Adverse Case Simulation:**
    - **Lower Resolution:** Downsample to 72dpi.
    - **Forgery (Tracing):** Simulate "slow" strokes (high segment count, high $\kappa$ variance) to test if the model detects the lack of ballistic motion.

---

## 10. Scope Discipline

### Rejected Claims
*   "Determining the age/gender of the writer." (Biologically unfounded via stroke geometry alone).
*   "Exact geographic location of the writer." (Scripts cross borders; education systems vary).

### Defensible Alternative
"Analysis of script-confluence and motor-habit consistency." This focuses on the *how* of the writing rather than the *who* or *where*, which is the only statistically valid path for distribution-based analysis.
