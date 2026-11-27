---
download: true
exportFilename: slides
export:
  waitUntil: load
  wait: 1000
  timeout: 120000
addons:
  - "../"
defaults:
  layout: bonn-content
layout: bonn-cover
subhead: Lecture 5
home: ../
---

<script setup>
import OverfittingDemo from './components/OverfittingDemo.vue'
import ThresholdLabeling from './components/ThresholdLabeling.vue'
import AspectsOfLearningDiagram from '../../components/AspectsOfLearningDiagram.vue'
import LinearHypothesisDemo from './components/LinearHypothesisDemo.vue'
import BiasVarianceDemo from './components/BiasVarianceDemo.vue'
import PolynomialBiasVarianceDemo from './components/PolynomialBiasVarianceDemo.vue'
import PolynomialBiasVarianceDemo2 from './components/PolynomialBiasVarianceDemo2.vue'
import PolynomialBiasVarianceDemo3 from './components/PolynomialBiasVarianceDemo3.vue'
</script>


# Generalization

## from data distributions to Bias-Variance the interpolation threshold

<!--
Lecture 4 ended with gradient-based learning and minimizing a training loss.
Lecture 5 continues directly from there: what does it mean to truly learn, not just memorize?
-->

---
layout: learning-outcomes
mode: before
meeting: lecture-05
section: opening
sectionTitle: Opening
---

# Learning outcomes

<LearningOutcome id="approximation-vs-generalization">
<strong>Distinguish</strong> approximating the training data from generalizing to unseen data.
</LearningOutcome>

<LearningOutcome id="distributions-iid">
<strong>Explain</strong> datasets as samples from distributions we shape, and the i.i.d. assumption.
</LearningOutcome>

<LearningOutcome id="distribution-shift">
<strong>Distinguish</strong> in- from out-of-distribution data, and covariate, concept, and label shift.
</LearningOutcome>

<LearningOutcome id="classical-generalization">
<strong>Explain</strong> optimization in the hypothesis space and the bias–variance trade-off.
</LearningOutcome>

<LearningOutcome id="interpolation-regime">
<strong>Explain</strong> generalization beyond the interpolation threshold, where VC theory fails.
</LearningOutcome>

<LearningOutcome id="scaling-laws">
<strong>Describe</strong> how scaling laws make performance predictable and unlocked LLMs.
</LearningOutcome>

<!--
Lecture 4 was about approximation: fitting a function to training data. Today: how good is that model on other data?
Outcomes 1–3: data, distributions, i.i.d. and its violations. Outcome 4: classical generalization theory (hypothesis space, bias–variance, VC dimension briefly).
Outcome 5 also covers double descent, version spaces and inductive biases. Outcome 6: how this enabled the modern AI acceleration.
Students rate their understanding now and again at the end of the lecture.
-->

---
section: opening
layout: bonn-two-cols-header
---

# Recap Lecture 4
 
::left::

## Models

<div class="flex items-center gap-2 text-[.75rem] font-semibold text-blue-900 mb-2">
  <span class="rounded-md border border-blue-200 bg-blue-50 px-2 py-1">Linear regression</span>
  <span>→</span>
  <span class="rounded-md border border-blue-200 bg-blue-50 px-2 py-1">Logistic regression</span>
  <span>→</span>
  <span class="rounded-md border border-blue-200 bg-blue-50 px-2 py-1">MLP</span>
</div>

<img
        src="./assets/model.svg"
        class="w-full h-[120px] object-contain"
        alt="A multi-layer perceptron transforms an input through layers into an output"
      />

::right::

## Parameter Optimization

<div class="flex items-center gap-2 text-[.75rem] font-semibold text-blue-900 mb-2">
  <span class="rounded-md border border-blue-200 bg-blue-50 px-2 py-1">Loss</span>
  <span>→</span>
  <span class="rounded-md border border-blue-200 bg-blue-50 px-2 py-1">Backpropagation</span>
  <span>→</span>
  <span class="rounded-md border border-blue-200 bg-blue-50 px-2 py-1">Gradient descent</span>
</div>

<img
        src="./assets/grad_descent_image.png"
        class="w-full h-[120px] object-contain"
        alt="Gradient descent iteratively updates parameters to reduce the training loss"
      />

::bottom::

<div v-click class="rounded-xl border border-blue-200 bg-blue-50 p-4">
  <div class="text-[.9rem] font-semibold text-blue-900">Takeaway: We can now fit a model (almost) perfectly to the training data.</div>
</div>

<div v-click class="mt-3 text-[.78rem] text-gray-500">But how good will this model be on other data?</div>

<!--
Lecture 4 built up from linear regression (MSE) and logistic regression (sigmoid/softmax, cross-entropy) to multi-layer perceptrons,
and trained them with backpropagation and gradient descent. That is approximation: fitting the training data.
Today: generalization, i.e. how well the fitted model works on data it has not seen.
-->

---
section: opening
---

# Today: Three Parts

<div class="grid grid-cols-3 gap-5 mt-8">

<Link to="part-1" class="!border-0 no-underline text-current">
<div class="h-full p-4 rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100">
<div class="w-9 h-9 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold">1</div>
<div class="font-semibold text-[1.05rem] mt-3 leading-snug text-[#00457c]">Data Samples and Distributions</div>
<div class="text-sm italic mt-2 opacity-80">How does a dataset relate to the world?</div>
<div class="text-sm mt-3 leading-relaxed">Distributions and the i.i.d. assumption · train, validation, test · in- vs. out-of-distribution · distribution shifts</div>
</div>
</Link>

<Link to="part-2" class="!border-0 no-underline text-current">
<div class="h-full p-4 rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100">
<div class="w-9 h-9 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold">2</div>
<div class="font-semibold text-[1.05rem] mt-3 leading-snug text-[#00457c]">Classical Generalization Theory</div>
<div class="text-sm italic mt-2 opacity-80">When does fitting the training data generalize?</div>
<div class="text-sm mt-3 leading-relaxed">Hypothesis space · Occam’s razor · bias–variance trade-off · VC dimension</div>
</div>
</Link>

<Link to="part-3" class="!border-0 no-underline text-current">
<div class="h-full p-4 rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100">
<div class="w-9 h-9 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold">3</div>
<div class="font-semibold text-[1.05rem] mt-3 leading-snug text-[#00457c]">Generalization beyond the Interpolation Threshold</div>
<div class="text-sm italic mt-2 opacity-80">Why do huge models still generalize?</div>
<div class="text-sm mt-3 leading-relaxed">Double descent · effective capacity · inductive biases · scaling laws and the modern AI acceleration</div>
</div>
</Link>

</div>

---
section: opening
layout: bonn-two-cols-header
---

# Approximation vs Generalization

::left::

## Approximation

When training, we minimize the empirical risk

$$
\widehat{\mathcal{R}}(\theta)
= \frac{1}{N}\sum_{i=1}^{N}
\mathcal{L}\bigl(f_{\theta}(\mathbf{x}_i), \mathbf{y}_i\bigr)
$$

## Generalization

But in practice, we want the population (test) risk to be small

$$
\mathcal{R}(\theta)
= \mathbb{E}_{(\mathbf{x},\mathbf{y}) \sim \mathcal{P}}
\mathcal{L}\bigl(f_\theta(\mathbf{x}),\mathbf{y}\bigr)
$$

::right::

<div class="flex flex-col justify-center">
    <OverfittingDemo />
</div>

---
section: opening
layout: bonn-two-cols-header
---

::left:: 

# What is wrong here?

<div v-click class="mt-6 rounded-xl border border-blue-200 bg-blue-50 p-4">
  <div class="text-[.9rem] font-semibold text-blue-900">🧑‍🍳 Takeaway: The Pizza Baker Apprentice does not need to hold 📦 boxes to pick up a 🍕 pizza.</div>
</div>

::right::

<div class="flex flex-col items-center justify-center h-[100%] gap-6">
  <video
    src="./assets/pizza.mp4"
    controls
    class="rounded-xl shadow-lg max-h-[400px]"
    style="max-width: 230px;"
  ></video>
</div>

---
section: opening
---

# What is needed for a system to learn?

<AspectsOfLearningDiagram/>

<!--
Green = today. Block 1 looks at experiences/data from a distribution perspective (Lectures 2–3 gave concrete geospatial examples).
Blocks 2–3 are about generalization: the classical bias–variance trade-off and the interpolation regime.
Model and learning algorithm: Lecture 4 (linear models to MLPs, gradient descent, backprop) and Lecture 6 (self-supervised learning).
-->

---
layout: bonn-section
sectionColor: "#00457c"
section: data
sectionTitle: 1 Data
routeAlias: part-1
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 1</span>Data Samples and Distributions

<div class="flex flex-col items-center justify-center h-[100%] gap-6">
  <img
    src="./assets/window.jpg"
  ></img>
</div>

---
section: data
---

# Reality → Distribution → Dataset

<img src="./assets/data_1.svg">

---
section: data
---

# Reality → Distribution: Generative Perspective

<img src="./assets/data_2.svg">

---
section: data
---

# Reality → Distribution: Discriminative Perspective

<img src="./assets/data_3.svg">

---
section: data
---

# Data as Samples from a Distribution

<img src="./assets/data_4.svg">

---
section: data
---

# Distribution → Dataset: I.I.D Assumption

<img src="./assets/data_5.svg">

---
section: data
---

# Distribution → Dataset: In-Distribution Generalization

<img src="./assets/data_6.svg">

---
section: data
---

# In Practice: Training, Validation, Test Data

<img src="./assets/data_7.svg">

---
section: data
---

# Distribution → Dataset: Random Sampling

<img src="./assets/data_8.svg">

---
section: data
---

# Real-World Models need to generalize Out-of-Distribution

<img src="./assets/data_9.svg">

---
section: data
---

# Types of Distribution Shifts

<img src="./assets/data_10.svg">

---
section: data
---

# Geospatial Models Need to Generalize Out-of-Distribution

<img src="./assets/data_11.svg">

---
section: data
layout: bonn-image-right
image: /images/lecture-5-window.jpg
---

# Takeaway: Data

<div class="mt-4 border-l-4 border-[#f2c300] pl-4 text-[1.3rem] leading-snug font-semibold text-[#00457c]">
Data is the window through which a learner has access to our world.
</div>

<div class="mt-6 text-[.82rem]">

<v-clicks>

- Data are **samples from a distribution** $P(X, Y)$
- **We design the distribution** by how we sample and create data
- **Generative** (labels first) vs. **discriminative** (annotate later)
- The **i.i.d. assumption** is often violated in practice
- **Distribution shifts:** covariate, concept, and label shift

</v-clicks>

</div>

<!--
Core statement first: the learner never sees the world, only the data we give it.
Then one bullet per part of block 1: distributions, our design choices when sampling, the generative (stratified, label-first) vs. discriminative (collect, then annotate) perspective,
the i.i.d. assumption behind random train/val/test splits, and the distribution shifts that break it in deployment.
-->

---
layout: bonn-section
sectionColor: "#00457c"
section: classical-generalization
sectionTitle: 2 Classical Theory
routeAlias: part-2
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 2</span>Classical Generalization Theory


<img src="./assets/bias_variance_belkin.svg" />

<!--
Block 1 placeholder. Topics to develop: finite datasets vs. underlying distribution, training vs. population loss, train/val/test splits, generalization gap, model capacity, underfitting/overfitting, bias–variance trade-off, regularization.
-->



---
section: classical-generalization
layout: bonn-two-cols-header
---

# The Hypothesis Space $\mathcal H$

::left::

A **hypothesis** is a prediction function:

$$
h:\mathcal X\rightarrow\mathcal Y
$$

The **hypothesis space** is the set of functions the model can represent:

$$
\mathcal H=\{h_\theta:\theta\in\Theta\}
$$

- $\Theta$ is the **parameter space**
- $\theta\in\Theta$ is one parameter choice
- $h_\theta\in\mathcal H$ is the corresponding prediction function
- Training selects a hypothesis from $\mathcal H$

$$
\boxed{\text{parameters }\theta
\quad\longrightarrow\quad
\text{hypothesis }h_\theta}
$$

::right::

<img src="./assets/hypothesis_space.svg">


---
section: classical-generalization
layout: bonn-two-cols-header
---

# Example $\mathcal H_\text{linear}$

::left::

A **hypothesis** is a prediction function:

$$
h:\mathcal X\rightarrow\mathcal Y
$$

The **hypothesis space** is the set of functions the model can represent:

$$
\mathcal H=\{h_\theta:\theta\in\Theta\}
$$

- $\Theta$ is the **parameter space**
- $\theta\in\Theta$ is one parameter choice
- $h_\theta\in\mathcal H$ is the corresponding prediction function
- Training selects a hypothesis from $\mathcal H$

$$
\boxed{\text{parameters }\theta
\quad\longrightarrow\quad
\text{hypothesis }h_\theta}
$$

::right::

<div class="flex flex-col h-full gap-2">

**Example:** $\mathcal H_{\text{linear}} = \{h_{w,b}(x) = wx+b : (w,b) \in \mathbb{R}^2\}$

<div class="flex-1 min-h-0">
<LinearHypothesisDemo />
</div>

</div>


---
section: classical-generalization
layout: bonn-two-cols-header
---

# Parameter Space and Hypothesis Space

## Two parameter sets can map to the same Hypothesis

::left::

The **parameter space** contains the numerical values optimized during training:

$$
\theta\in\Theta
$$

The **hypothesis space** contains the prediction functions the model can represent:

$$
h_\theta\in\mathcal H
$$

A parameterization maps parameter values to hypotheses:

$$
\Phi:\Theta\rightarrow\mathcal H,
\qquad
\theta\mapsto h_\theta
$$

This mapping does not have to be one-to-one:

$$
\theta_1\neq\theta_2
\qquad\text{but}\qquad
\Phi(\theta_1)=\Phi(\theta_2)
$$

::right::

<img src="./assets/parameter_hypothesis_space.svg">



<div class="mt-5 rounded-lg bg-gray-100 px-4 py-3">

**Training moves through parameter space, but predictions are determined by the corresponding hypothesis.**

</div>

---
section: classical-generalization
layout: bonn-two-cols-header
---

# From Optimization to a Learned Hypothesis


::left::

## Navigate parameter space

Gradient descent updates the parameters in a direction that aims to reduce the empirical risk:

<img src="./assets/grad_descent_image.png" class="w-full mt-3">

::right::

## Induce a path through $\mathcal H$

Every parameter value represents a prediction function:


$$
h_{\theta^{(0)}}
\rightarrow
h_{\theta^{(1)}}
\rightarrow\cdots\rightarrow
h_{\theta^{(T)}}\text{, so that } 
\hat h_D=h_{\theta^{(T)}}\in\mathcal H
$$

<img src="./assets/optimize.svg" width="250px" class="mt-2">

<div class="mt-2 rounded-lg bg-gray-100 px-3 py-2 text-center text-sm">

</div>

---
section: classical-generalization
layout: bonn-two-cols-header
---

# Occam's Razor Idea

## Simpler functions should generalize better.

::left::

Willian of Ockham (c. 1287 – 9/10 April 1347)
<img width="200px" src="./assets/William_of_Ockham.png">

::right::

<img src="./assets/occams_razor.svg">

---
section: classical-generalization
layout: bonn-two-cols-header
---

# Bias and Variance

$$
\text{test risk}
=
\underbrace{\text{training risk}}_{\text{related to bias}}
+
\underbrace{
\left(\text{test risk}-\text{training risk}\right)
}_{\text{related to variance}}
$$

::left::

## Bias

**How systematically wrong is the model?**

$$
\operatorname{Bias}(x)
=
\mathbb E_D[\hat f_D(x)]-f^*(x)
$$

- Difference between the average learned model and the true function
- Often caused by a restrictive hypothesis space
- High bias leads to underfitting
- Both training and test error are typically high

::right::

## Variance

**How much does the model depend on the dataset?**

$$
\operatorname{Var}(x)
=
\mathbb E_D\!\left[
\left(
\hat f_D(x)-\mathbb E_D[\hat f_D(x)]
\right)^2
\right]
$$

- Measures variation across different training datasets
- Often increases with model flexibility
- High variance leads to overfitting
- Test error can be much higher than training error


---
section: classical-generalization
layout: bonn-two-cols-header
---

# Example: Linear Regression 

<div style="height: 74%">
  <BiasVarianceDemo />
</div>

::left::

<div class="rounded-xl border border-blue-200 bg-blue-50 p-4">
  <div class="text-[.9rem] font-semibold text-blue-900">Task 1: Discuss the bias and variance of Linear Regression models.</div>
</div>


::right::

<div class="rounded-xl border border-blue-200 bg-blue-50 p-4">
  <div class="text-[.9rem] font-semibold text-blue-900">Task 2: Increase and Decrease the dataset size N, how does the variance change?</div>
</div>


---
section: classical-generalization
layout: bonn-two-cols-header
---

# Controlling Bias and Variance

::left::

## Strategy 1: Introduce Inductive Bias

Use domain knowledge to **restrict or prioritize** hypotheses:

- choose informative features;
- select an appropriate architecture;
- encode known invariances;
- regularize model complexity.

## Strategy 2: Reduce Variance by more Data

Use additional information to rule out hypotheses that fit only by chance:

- collect more labelled data;
- apply valid data augmentation;
- exploit unlabelled data through pretraining.


::right::

<div class="flex items-center justify-center h-full">
<img width=250px src="./assets/inductive_bias2.svg">
</div>


---
section: classical-generalization
layout: bonn-two-cols-header
---

# Bias Variance Trade-Off

::left::

- **Under-fitting of simpler models** have high bias: they do not fit the training data well. Their predictions are fairly consistent across different training sets, so they have low variance.

- **Over-fitting of complex models** have lower bias: they fit the training data closely, sometimes perfectly. Their predictions depend more strongly on the training sample, so they have high variance and may perform poorly on new data.

- The classical **sweet spot** balances bias and variance to minimize test risk.

::right::

<img
  src="./assets/bias_variance_belkin.svg"
  alt="Classical bias–variance trade-off"
  class="w-full max-h-[430px] object-contain"
/>

---
section: classical-generalization
layout: bonn-two-cols-header
---

# Vapnik-Chervonenkis (VC) Dimension 

## How to measure the Capacity of H

::left::

<div class="flex flex-col h-full gap-2">

<div class="compact-math text-[0.72rem] leading-snug shrink-0" style="line-height: 1.3;">

A set of $n$ points is **shattered** by $\mathcal H$ if classifiers in $\mathcal H$ can realize all $2^n$ possible binary labelings. The **VC dimension** is the largest number of points that $\mathcal H$ can shatter:

$$
\operatorname{VCdim}(\mathcal H)
=
\max\left\{
n:\text{some }n\text{ points are shattered by }\mathcal H
\right\}.
$$

</div>

<div class="flex-1 min-h-0 flex flex-col items-center justify-center gap-1">
  <img src="./assets/shattered.png" class="max-w-full max-h-full object-contain" />
  <div class="text-[0.7rem] font-semibold text-[#00457c] text-center">Linear classifier in 2D: 3 parameters (w₁, w₂, b) → VCdim = 3</div>
  <div class="text-[0.6rem] text-gray-500 text-center">
    Image: <a href="https://en.wikipedia.org/wiki/Vapnik%E2%80%93Chervonenkis_dimension" target="_blank" rel="noopener noreferrer">Wikipedia</a>, CC BY-SA 3.0
  </div>
</div>

</div>

::right::

<img width=300px src="./assets/vc-dimension.svg">

---
section: classical-generalization
---

# VC Dimension of $\mathcal H_1$

## Linear classifier in 1D: $h(x) = \operatorname{sign}(w_1 x + w_0)$ is a threshold with 2 parameters

<v-switch>
<template #1>
<div class="mt-2">
<div class="text-[.78rem] font-semibold mb-1">2 points: all 2² = 4 labelings are realizable → shattered</div>
<div class="grid grid-cols-4 gap-2 w-fit">
  <ThresholdLabeling labels="++" />
  <ThresholdLabeling labels="--" />
  <ThresholdLabeling labels="-+" />
  <ThresholdLabeling labels="+-" />
</div>
<div class="mt-2 text-[.62rem] text-gray-500">dashed line = threshold · shaded = classified as +</div>
</div>
</template>
<template #2-4>
<div class="mt-2">
<div class="text-[.78rem] font-semibold mb-1">3 points: only 6 of 2³ = 8 labelings are realizable → not shattered</div>
<div class="grid grid-cols-4 gap-2 w-fit">
  <ThresholdLabeling labels="+++" />
  <ThresholdLabeling labels="---" />
  <ThresholdLabeling labels="-++" />
  <ThresholdLabeling labels="--+" />
  <ThresholdLabeling labels="+--" />
  <ThresholdLabeling labels="++-" />
  <ThresholdLabeling labels="+-+" />
  <ThresholdLabeling labels="-+-" />
</div>
<div class="mt-2 text-[.62rem] text-gray-500">dashed line = threshold · shaded = classified as +</div>
</div>
</template>
</v-switch>

<div v-click="3" class="mt-4 rounded-xl border border-blue-200 bg-blue-50 px-4 py-2 text-[.78rem] text-blue-900">
A threshold lets the label change <strong>only once</strong> from left to right, so + − + is impossible: <strong>VCdim(ℋ₁) = 2</strong>.
For linear classifiers, VCdim = number of parameters (d + 1); in general the two can differ.
</div>

<!--
Resolves the apparent contradiction with the Wikipedia picture: that picture is a linear classifier in 2D (w1, w2, b), which has 3 parameters and shatters 3 points.
H1 from our polynomial example has a 1D input and 2 parameters: as a classifier it is a threshold on the number line, the sign of w1 decides which side is +.
2 points: every labeling works. 3 points: +-+ and -+- need two label changes, a threshold gives at most one.
Caveat: VCdim is not the parameter count in general, e.g. sign(sin(wx)) has 1 parameter and infinite VC dimension.
-->

---
section: classical-generalization
layout: bonn-two-cols-header
---

# Worst-Case Generalization Gap

For a bounded loss, ignoring constants and logarithmic terms:

$$
\left|R(h)-\widehat R_D(h)\right|
\lesssim
\sqrt{\frac{d}{n}}
$$

with VC dimension $d$ and sample size $n$

::left::

- A larger VC dimension gives a weaker guarantee for the same sample size.
- More training data reduces the worst-case gap approximately as $1/\sqrt n$.
- For a target gap $\varepsilon$, the required sample size scales approximately as

  $$
  n \propto \frac{d}{\varepsilon^2}.
  $$

- The guarantee is useful only when $d\ll n$. When $d\approx n$, the bound becomes uninformative.

::right::

<img width="80%" src="./assets/generalization_gap.svg">

<div v-click class="mt-4 text-center">

**VC bounds are distribution-free and robust, but often pessimistic.**

</div>

---
section: classical-generalization
---

# Example Polynomial Regression: 
## Increasing Polynomial Degree D: ↓ Bias ↑ Variance

<div class="h-[220px]">
  <PolynomialBiasVarianceDemo2 />
</div>

---
section: classical-generalization
layout: bonn-two-cols-header
---

# Takeaways Classical Generalization Theory

::left::

- Training minimizes **training risk**, while the goal is low **testing risk**.
- Simpler models are more stable but may underfit because of high bias.
- More flexible models reduce bias but may overfit because of high variance.
- When overfitting, reduce model complexity, increase regularization, or use more data.
- When underfitting, increase model capacity or reduce regularization.
- Use validation data to find the model complexity that best balances bias and variance.

::right::

<img width=300px src="./assets/bias_variance_belkin.svg">

---
layout: bonn-section-image-right
sectionColor: "#00457c"
section: modern-generalization
sectionTitle: 3 Beyond Interpolation
routeAlias: part-3
image: /images/lecture-5-sailor.jpg
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 3</span>Generalization beyond the Interpolation Threshold

<div class="bonn-section-citation">
<a href="https://www.pexels.com/@ludvighedenborg/" target="_blank" rel="noopener noreferrer">
Photo by Ludvig Hedenborg, Pexels License
</a>
</div>

---
section: modern-generalization
---

# Beyond the Threshold: Double Descent in Polynomial Regression

<div class="h-[220px]">
  <PolynomialBiasVarianceDemo3 />
</div>

---
section: modern-generalization
---

# Polynomial Regression in Interpolation Regime

<div class="grid grid-cols-3 gap-6 mt-4 text-center">

<div>

Underfitting — Degree 3

<div class="h-[220px] flex items-center justify-center">
  <img src="./assets/polyreg_d3.png" class="max-w-full max-h-[220px] object-contain rounded-lg" />
</div>

</div>

<div>

Overfitting — Degree 20

<div class="h-[220px] flex items-center justify-center">
  <img src="./assets/polyreg_d20.png" class="max-w-full max-h-[220px] object-contain rounded-lg" />
</div>

</div>

<div v-click>

Interpolating — Degree 1000

<div class="h-[220px] flex items-center justify-center">
  <img src="./assets/polyreg_d1000.png" class="max-w-full max-h-[220px] object-contain rounded-lg" />
</div>

</div>

</div>

<div class="mt-5 text-[0.65rem] text-gray-500 text-center">
Credit: Philip Isola, MIT 6.7960 Deep Learning (Fall 2024), Lecture 6: NN Generalization, <a href="https://ocw.mit.edu/courses/6-7960-deep-learning-fall-2024/resources/mit6_7960f24_lec06_captions_vtt/" target="_blank" rel="noopener noreferrer">MIT OpenCourseWare</a>
</div>

---
section: modern-generalization
---

# Double Descent Phenomenon

## Overparamterized Models Improve Again after Overfitting

<div class="flex items-center justify-center">
<img width=80% src="./assets/interpolation_regime_belkin.svg">
</div>

<div class="mt-5 text-[0.65rem] text-gray-500 text-center">
Credit: Belkin et al., 2019. <a href="https://arxiv.org/abs/1812.11118">Reconciling modern machine learning practice and the bias-variance trade-off</a>
</div>

---
section: modern-generalization
layout: bonn-two-cols-header
---

# The Simple + Spiky Hypothesis

::left::

<div class="h-[220px] flex items-center justify-center">
  <img src="./assets/polyreg_d1000.png" class="max-w-full max-h-[220px] object-contain rounded-lg" />
</div>

::right::

$$
\boxed{
\text{learned model}
=
\underbrace{\text{“simple”}}_{\text{predictive component}}
+
\underbrace{\text{“spiky”}}_{\text{overfitting / memorization component}}
}
$$

<div class="mt-4 text-[0.65rem] text-gray-500">
Belkin, Rakhlin &amp; Tsybakov, 2018. <a href="https://arxiv.org/abs/1806.09471" target="_blank" rel="noopener noreferrer">Does data interpolation contradict statistical optimality?</a>
</div>

::bottom::

<div class="mt-5 text-[0.65rem] text-gray-500 text-center">
Credit: Philip Isola, MIT 6.7960 Deep Learning (Fall 2024), Lecture 6: NN Generalization, <a href="https://ocw.mit.edu/courses/6-7960-deep-learning-fall-2024/resources/mit6_7960f24_lec06_captions_vtt/" target="_blank" rel="noopener noreferrer">MIT OpenCourseWare</a>
</div>

---
section: modern-generalization
layout: bonn-two-cols-header
---

# Neural Networks Interpolate and Generalize

## The same hypothesis class can memorize noise and learn structure

::left::

## The experiment

**Inception on CIFAR-10**

| Training labels | Train accuracy | Test accuracy |
|---|---:|---:|
| **True labels** | 100% | 85.75% |
| **Random labels** | 100% | 9.78% |

::right::

<div class="text-center mt-5 mb-5">
  <img width="180px" src="./assets/cifar-10.png" class="mx-auto">
</div>

## The VC bound becomes vacuous and does not explain Deep Networks' generalization

* **No contradiction:** The VC bound remains valid, but it is too pessimistic to distinguish the two learned solutions.


::bottom::


<div class="mt-5 text-[0.65rem] text-gray-500 text-center">
Zhang et al. (2017). <em>Understanding Deep Learning Requires Rethinking Generalization.</em> ICLR. <a href="https://arxiv.org/abs/1611.03530">arXiv:1611.03530</a>
</div>

---
section: modern-generalization
layout: bonn-two-cols-header
---

# How to measure the Model Complexity now??

::left::

## By the number of distinct functions the model can represent? (VC-dimension)

→ **No.** Not helpful — the generalization bound is too pessimistic. Following classical theory, neural networks should not generalize.

<div class="mt-5 text-[0.65rem] text-gray-500 text-center">
Slide from Philip Isola, MIT 6.7960 Deep Learning (Fall 2024), Lecture 6: NN Generalization, <a href="https://ocw.mit.edu/courses/6-7960-deep-learning-fall-2024/resources/mit6_7960f24_lec06_captions_vtt/" target="_blank" rel="noopener noreferrer">MIT OpenCourseWare</a>
</div>


<div v-click=2 class="rounded-xl border border-blue-200 bg-blue-50 p-4">
  <div class="text-[.9rem] font-semibold text-blue-900">Why parameter count alone doesn't determine generalization for deep learning is still an open question.</div>
</div>

::right::

## By the number of parameters in a neural network?

<div v-click=1 class="flex flex-col gap-1 text-[0.78rem] leading-snug">


<img src="./assets/two_nns.png" class="object-contain mx-auto" style="max-width: 100%; max-height: 200px;" />

Consider $h(x) = 10^{-100} f(x) + (1 - 10^{-100}) g(x)$. How many parameters does it have? Does it matter? **Not really.**

</div>

---
section: modern-generalization
layout: bonn-two-cols-header
---

# "Effective" Model Capacity

<div class="flex items-center justify-center">
<img width=80% src="./assets/interpolation_regime_belkin_modified.svg">
</div>

<div v-click class="mt-4 rounded-lg bg-gray-100 px-5 py-3 text-center">
<b>“Capacity” is intentionally abstract.</b> Parameter count may indicate when interpolation becomes possible, but it does not determine the complexity of the learned solution or its test performance.
</div>


---
section: modern-generalization
layout: bonn-two-cols-header
---

# Recap So Far

::left::

<div class="text-[.58rem] font-bold uppercase tracking-wide text-gray-400">What we observed</div>

<div class="mt-1 text-[0.66rem] leading-tight space-y-1">

**Deep networks generalize.**  
They make accurate predictions on inputs that were not part of the training data.

**Deep networks also interpolate.**  
The same architectures can perfectly fit true labels and random labels.

**Training fit alone cannot explain generalization.**  
Zero training error does not distinguish learning useful structure from memorizing the sample.

</div>

::right::

<div class="text-[.58rem] font-bold uppercase tracking-wide text-gray-400">What this implies</div>

<div class="mt-1 text-[0.66rem] leading-tight space-y-1">

**Generalization requires inductive bias.**  
Training must favor some interpolating solutions over many others that fit the data equally well.

**Worst-case capacity is insufficient.**  
Parameter count and VC dimension describe the entire hypothesis space, but their bounds become vacuous for highly expressive neural networks.

**The selected solution matters.**  
Architecture, optimization, regularization, and data properties all influence which solution training finds.

</div>

::bottom::

<div class="mt-1 rounded-lg bg-gray-100 px-5 py-1.5 text-center">

**Next question:** Which inductive biases make interpolating neural networks generalize?

</div>

<div class="mt-1 text-[0.6rem] text-gray-500 text-center">
Slide from Philip Isola, MIT 6.7960 Deep Learning (Fall 2024), Lecture 6: NN Generalization, <a href="https://ocw.mit.edu/courses/6-7960-deep-learning-fall-2024/resources/mit6_7960f24_lec06_captions_vtt/" target="_blank" rel="noopener noreferrer">MIT OpenCourseWare</a>
</div>


---
section: modern-generalization
layout: bonn-two-cols-header
---

# Version Space

::left::

The **version space** contains all hypotheses that fit the training data perfectly:

$$
\mathcal V_{\mathcal H}(D)
=
\left\{
h\in\mathcal H:
\widehat R_D(h)=0
\right\}.
$$

- In overparameterized models, many hypotheses belong to this set.
- Some generalize to unseen data, while others merely memorize.
- Training error cannot distinguish between them.

<div class="mt-5 rounded-lg bg-gray-100 px-4 py-3 text-center">

**Deep models do generalize. Therefore, the training system must favor generalizing hypotheses within the version space.**

</div>

::right::

<img width=100% src="./assets/version_space.svg">

<!--
---
section: modern-generalization
---

# Phillip Isola - MIT Lecture Generalization (2024)

<div class="flex flex-col h-full gap-1">

<div class="flex-1 min-h-0">
  <iframe width="100%" height="100%" src="https://www.youtube.com/embed/EiO8BBa-xdc?si=VBaY9A3PfJe9_F2x&amp;start=3911&amp;end=3971" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
</div>

<div class="text-[0.6rem] text-gray-500 text-center shrink-0">
Excerpt from &ldquo;Lec 06: Generalization Theory,&rdquo; Philip Isola, MIT 6.7960 Deep Learning, Fall 2024. MIT OpenCourseWare. Licensed under CC BY-NC-SA 4.0. <a href="https://www.youtube.com/watch?v=EiO8BBa-xdc&t=3651s" target="_blank" rel="noopener noreferrer">Source</a> · <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" target="_blank" rel="noopener noreferrer">License</a>
</div>

</div>
-->
---
section: modern-generalization
layout: bonn-two-cols-header
---

# Inductive Biases Select Interpolating Solutions

::left::

## Sources of inductive bias

- **Architecture:** locality, parameter sharing, recurrence, and equivariance
- **Parameterization:** makes some functions easier to represent and reach
- **Initialization:** influences the path taken through parameter space
- **Optimization and loss:** SGD, batch size, learning rate, and loss function
- **Explicit regularization:** weight decay, dropout, and early stopping
- **Data and augmentation:** encode structure, invariances, and prior knowledge

::right::

## What does “simpler” mean?

<div class="mt-3 rounded-lg bg-gray-100 px-4 py-3">

<strong>Not necessarily fewer parameters.</strong>

Depending on the setting, training may favor solutions with:

- low norm or large margin
- smoothness or invariance
- compressible representations

</div>

There is no single universal measure of the effective complexity of a deep network.

::bottom::

<div class="mt-3 text-[0.62rem] text-gray-500 text-center">
For concrete proposed theories, check Phillip Isola.
<a href="https://ocw.mit.edu/courses/6-7960-deep-learning-fall-2024/resources/mit6_7960f24_lec06_mp4/" target="_blank">
<em>Lecture 6: Generalization Theory</em>
</a>.
MIT 6.7960 Deep Learning, Fall 2024.
</div>

---
layout: bonn-section
sectionColor: "#00457c"
section: modern-generalization
---

# The Modern AI Acceleration


---
section: modern-generalization
layout: bonn-two-cols-header
---

# Scaling Laws for Transformers

## Held-out loss follows power laws of compute, data, and model size

<div class="mt-1 text-center">
  <img width="94%" class="mx-auto" src="./assets/kaplan_scaling_laws.svg">
</div>

<div class="grid grid-cols-3 gap-6 text-center">

<div>

**Compute**

$$
L(C_{\min})
=
\left(
\frac{C_{\min}}{2.3\times10^{8}}
\right)^{-0.050}
$$

</div>

<div>

**Training data**

$$
L(D)
=
\left(
\frac{D}{5.4\times10^{13}}
\right)^{-0.095}
$$

</div>

<div>

**Model size**

$$
L(N)
=
\left(
\frac{N}{8.8\times10^{13}}
\right)^{-0.076}
$$

</div>

</div>

::bottom::

<div class="mt-4 text-[0.65rem] text-gray-500 text-center">
Kaplan et al. (2020).
<a href="https://arxiv.org/abs/2001.08361">
<em>Scaling Laws for Neural Language Models.</em>
</a>
</div>


---
section: modern-generalization
layout: bonn-two-cols-header
---

# Modern AI Acceleration

<img width="100%" src="./assets/20260918-epoch-ml-trends-2.svg">

<div class="mt-4 text-[0.65rem] text-gray-500 text-center">
Epoch AI Database provided with CC-BY License
<a href="https://epoch.ai/data/ai-models">
</a>
</div>

---
section: modern-generalization
layout: bonn-two-cols-header
---

# Larger Datasets and More Parameters

<img width="100%" src="./assets/20260918-epoch-ml-trends.svg">

<div class="mt-4 text-[0.65rem] text-gray-500 text-center">
Epoch AI Database provided with CC-BY License
<a href="https://epoch.ai/data/ai-models">
</a>
</div>

---
section: modern-generalization
layout: bonn-two-cols-header
hide: true 
---

# LLMs and Next Token Prediction

::left::

Recap - LLMs are Transformers trained with ordinary cross entropy to predict the next token.

<div class="flex flex-col items-center justify-center h-[100%] gap-6">
<img width=100% src="./assets/Transformers.svg">
</div>

::right::

<div v-click class="flex flex-col items-center justify-center h-[100%] gap-6">
  <video
    src="./assets/sutskever_detective.mp4"
    controls
    class="rounded-xl shadow-lg max-h-[400px]"
    style="max-width: 150px;"
  ></video>
</div>

<div class="mt-5 text-[0.65rem] text-gray-500 text-center">
Copyright NVIDIA: <a href="https://resources.nvidia.com/en-us-summer-of-learning-for-students/gtcspring23-s52092" rel="noopener noreferrer">NVIDIA Fireside Chat with Ilya Sutskever</a>
</div>


---
section: modern-generalization
layout: bonn-two-cols-header
hide: true
---

# ... and the murderer is ___!

## Prediction requires more than memorization

::left::

Modern AI models **approximate** large corpora of training data while also **generalizing** by combining learned patterns into simple, plausible solutions for new inputs.

<div class="mt-2 text-center">
<img width="200" class="mx-auto" src="./assets/polyreg_d1000.png">
</div>

<strong v-click>Outlook: Lecture 6 will focus on self-supervised training objectives for modern AI models.</strong>

::right::


<div class="flex flex-col items-center justify-center h-[100%] gap-6">
  <video
    src="./assets/sutskever2.mp4"
    controls
    class="rounded-xl shadow-lg max-h-[400px]"
    style="max-width: 250px;"
  ></video>
</div>



<div class="mt-5 text-[0.65rem] text-gray-500 text-center">
Copyright NVIDIA: <a href="https://resources.nvidia.com/en-us-summer-of-learning-for-students/gtcspring23-s52092" rel="noopener noreferrer">NVIDIA Fireside Chat with Ilya Sutskever</a>
</div>

---
layout: learning-outcomes
mode: after
meeting: lecture-05
section: closing
sectionTitle: Closing
---

# Revisit the learning outcomes
