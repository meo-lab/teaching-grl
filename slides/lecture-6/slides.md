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
subhead: Lecture 6
home: ../
---

# Learning from Structured Data

## From Deep Architectures to Self-Supervised Learning

<!--
Guiding question: how do we learn general-purpose representations from geospatial data?
Lecture 5 ended with scaling laws and next-token prediction as a self-supervised objective.
Lecture 6 has two parts, two dimensions of designing a representation learning model:
architecture (Part 1: how do we process structured data?) and learning objective
(Part 2: which learning signal, if there are no labels?). Together with large data they give foundation models.
Lecture 7 (Earth Embeddings) follows: how the Earth itself is represented through learned embeddings.
-->

---
layout: learning-outcomes
mode: before
meeting: lecture-06
section: opening
sectionTitle: Opening
---

# Learning outcomes

<LearningOutcome id="cnn-rnn-structure">
<strong>Explain</strong> how convolutional and recurrent neural networks exploit spatial and temporal data structures.
</LearningOutcome>

<LearningOutcome id="self-attention-transformers">
<strong>Explain</strong> the principle of self-attention and how transformers process language and image tokens.
</LearningOutcome>

<LearningOutcome id="supervised-vs-self-supervised">
<strong>Distinguish</strong> supervised from self-supervised representation learning.
</LearningOutcome>

<LearningOutcome id="reconstruction-masked-prediction">
<strong>Explain</strong> how autoencoders and masked prediction learn representations through reconstruction.
</LearningOutcome>

<LearningOutcome id="contrastive-learning">
<strong>Explain</strong> how contrastive learning constructs embedding spaces from similarities and differences between observations.
</LearningOutcome>

<LearningOutcome id="pretraining-transfer">
<strong>Explain</strong> how self-supervised pre-training yields reusable representations for downstream tasks (linear probing, fine-tuning).
</LearningOutcome>

<!--
Outcomes 1–2: Part 1, deep neural network architectures. Outcomes 3–6: Part 2, supervised and self-supervised learning (outcome 6: transfer of pre-trained representations).
Students rate their understanding now and again at the end of the lecture.
-->

---
section: opening
---

# Today: Two Parts

<div class="grid grid-cols-2 gap-6 mt-8">

<Link to="part-1" class="!border-0 no-underline text-current">
<div class="h-full p-4 rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100">
<div class="w-9 h-9 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold">1</div>
<div class="font-semibold text-[1.05rem] mt-3 leading-snug text-[#00457c]">Deep Neural Network Architectures</div>
<div class="text-sm italic mt-2 opacity-80">How do we design neural networks that exploit the structure of data?</div>
<div class="text-sm mt-3 leading-relaxed">MLPs · CNNs · RNNs and LSTMs · attention · Transformer encoder · CNN vs. Vision Transformer</div>
</div>
</Link>

<Link to="part-2" class="!border-0 no-underline text-current">
<div class="h-full p-4 rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100">
<div class="w-9 h-9 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold">2</div>
<div class="font-semibold text-[1.05rem] mt-3 leading-snug text-[#00457c]">Supervised and Self-Supervised Learning</div>
<div class="text-sm italic mt-2 opacity-80">How can we learn structure and patterns from the data itself?</div>
<div class="text-sm mt-3 leading-relaxed">Reconstruct: autoencoders, BERT, MAE · Relate: contrastive learning, CLIP · Discover: DeepCluster, DINO · Transfer</div>
</div>
</Link>

</div>

<!--
Two dimensions of model design: the architecture (Part 1) and the learning objective (Part 2).
Together with large, diverse data they lead to foundation models (end of Part 2); geospatial models and Earth embeddings follow in Lecture 7.
The cards link to the part dividers via routeAlias, so inserting slides does not break them.
-->

---
layout: bonn-section
sectionColor: "#00457c"
section: architectures
sectionTitle: 1 Architectures
routeAlias: part-1
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 1</span>Deep Neural Network Architectures

<div class="self-center px-16 text-[1.15rem] leading-snug italic text-[#00457c]">How do we design neural networks that exploit the structure of data?</div>

<!--
Block I: architectures. Dimension of model design: how do we process and represent structured data?
Takeaway: transformers are general-purpose architectures for processing tokens (words, image patches, temporal observations, ...).
-->

---
section: architectures
routeAlias: s1-1
layout: bonn-two-cols-header
---

# Recap: Multilayer Perceptrons

## Stacked logistic regressions: each layer feeds the next.

::left::

<div class="h-[300px]">
  <StackedLogisticGraph />
</div>

::right::

<div class="text-[.78rem]">

**Hidden layer:** $\mathbf h = \sigma\left(\mathbf W_1\mathbf x\right)$

**Output layer:** $p = \sigma\left(\mathbf w_2^\top\mathbf h\right)$

<div class="mt-3">
  <MlpCodeEditor />
</div>

</div>

<!--
Reproduced from lecture 4 ("Going Deeper with Logistic Regressions").
Several logistic regressions side by side form the hidden layer; one more logistic regression on their outputs is the output layer.
Each hidden neuron draws its own boundary in the input space; the output combines them. The hidden layer h is a learned intermediate representation.
The code is editable: add nn.Linear layers or swap activations and the graph updates.
-->

---
section: architectures
layout: bonn-two-cols-header
---

# Recap: Inductive Biases and Generalization

## Generalization needs inductive bias: a model that suits the data.

::left::

<div class="text-[.78rem]">

**From lecture 5**

- Many models fit the training data equally well.
- **Inductive biases** decide which one training selects.
- Sources: **architecture**, regularization, optimization, data.

</div>

::right::

<div class="text-[.78rem]">

**Today: the architecture as inductive bias**

A pattern means the same wherever it appears.

- **Locality:** small kernels see neighboring pixels.
- **Weight sharing:** same kernel everywhere → **translation equivariance**.
- **Pooling:** approximate **translation invariance**.

</div>



<!--
Bridge from lecture 5 (generalization, inductive biases) to today's architectures.
Lecture 5: with enough parameters, many functions fit the training data perfectly; which one we get, and whether it generalizes, depends on the inductive biases (architecture, parameterization, optimization, regularization, data / augmentation).
Today: the architecture is the inductive bias. An MLP treats every pixel as an independent input dimension: it has to learn "a 7 is a 7" separately for every position. A CNN builds in that patterns are local and position-independent: locality (small kernels), weight sharing (same kernel everywhere → translation equivariance), pooling (→ translation invariance).
Preview of the demos: an MLP trained without shift augmentation drops from 98 % to 47 % accuracy when digits are shifted by 4 px; a tiny CNN (1,340 parameters vs ~100 k) keeps ~94 %.
Alternative inductive bias via data: shift augmentation (Strategy 2 in lecture 5) teaches the same invariance with more data instead of architecture.
-->

---
section: architectures
layout: bonn-two-cols-header
---

# Structure in Data: Images

## An image is more than a list of numbers: position matters.

::left::

<ImageStructure class="mt-1" />

::right::

<div class="text-[.72rem]">

- **Neighboring pixels are similar**
- **Local patterns:** edges, corners, textures
- **Patterns appear anywhere:** a roof is a roof
- **Hierarchy:** edges → parts → objects
- **Channels:** RGB or many spectral bands

</div>

::bottom::

<div class="mt-2 rounded-lg bg-gray-100 px-5 py-2 text-center text-[.8rem]">

Shuffled pixels destroy the image, yet an **MLP learns just as well**: it ignores this structure.

</div>

<!--
Before flattening: what is special about image data?
Hover: the 8 × 8 patch of pixel values; neighbouring values are similar (small average difference). Shuffle: one fixed random permutation of all 57,600 pixels; the numbers are the same, the structure (and the neighbour similarity) is gone.
Key point for the next slides: an MLP treats the input as an unordered list of numbers. Training it on images whose pixels are all shuffled with the same fixed permutation gives exactly the same accuracy, so it cannot be exploiting the spatial structure. CNNs build this structure in (locality, weight sharing → translation equivariance): the inductive bias from the previous slide.
Photo: Poppelsdorfer Schloss, Wolkenkratzer, CC BY-SA 3.0, Wikimedia Commons (cropped).
-->

---
section: architectures
---

# Flatten: from an image to a vector

## Each pixel becomes one dimension of $\mathbf x$.

<FlattenAnimation class="mt-2" />

<!--
Lecture 4: x = (NDVI, green), every dimension a measured variable with its own meaning.
An MLP takes any vector, so we can also feed it an image: read the pixels row by row and stack them into one long vector (nn.Flatten / image.view(-1)).
The animation plays on slide entry; click it to replay. For MNIST: 28 × 28 image → 784 input dimensions, one per pixel (next slide).
-->

---
section: architectures
---

# Demo: an MLP classifies handwritten digits

## Flatten 28 × 28 pixels, then an MLP: 784 → 128 → 10.

<MnistMlpDemo class="mt-2" />

<!--
A real MLP pre-trained on MNIST (784 → 128 ReLU → 10 softmax, ~98% test accuracy on binarized, centred digits); it runs live in the browser.
Draw a digit (right-click or shift erases). Hover a pixel to see where it ends up in the flattened vector x: the 28 image rows are laid end to end (alternating bands).
The hidden circles show the actual ReLU activations of 12 of the 128 hidden units; the bars are the softmax output.
Then load a sample and press "sweep" (or the arrows): shifted, completely different entries of x light up and the prediction breaks after a few pixels.
Full test set, horizontal shift: 98% at 0 px, 88% at 2 px, 47% at 4 px, 14% at 6 px. Trained without shift augmentation, same data as the CNN on the next slide.
Weights: lib/mnistCnnWeights.ts (MLP part), generated by scripts/train-mnist-cnn.py.
-->

---
section: architectures
routeAlias: s1-2
---

# Convolution: a kernel slides over the image

## Multiply by the kernel weights and sum – the same weights everywhere.

<CnnConvolution />

<!--
Core idea:
- The kernel runs over the whole image: the same operation at every position (translation equivariance: shift the input, the output shifts along; invariance only comes later with pooling, cf. the CNN demo).
- Input values under the kernel are multiplied by the kernel weights and summed.
- Changing a kernel weight changes the result everywhere in the image: weights are shared → very parameter efficient (9 weights here, independent of image size).
- Stride and dilation change the scale: stride = step size (smaller output), dilation = gaps between taps (larger area covered).

Interactive convolution. Press play (or step): the 3 × 3 kernel slides over the 9 × 9 input; at each position multiply element-wise and sum → one output value. The small ×w labels show which weight sits on which pixel.
Hover or click an output cell to jump to its window; click input pixels to toggle them; switch kernels (starts with "sum": all weights 1, output = number of 1-pixels in the window; then Sobel X = vertical edges, Sobel Y = horizontal edges, Laplacian = outlines: the same kernels as on the next slide, applied to the castle photo).
Same 9 weights at every position (weight sharing). No padding.
Stride s: the window jumps s pixels per step → output shrinks (stride 2: 9 × 9 → 4 × 4). Used instead of / in addition to pooling for downsampling.
Dilation d: gaps of d − 1 pixels between the kernel taps → the same 9 weights cover a (2d + 1) × (2d + 1) area (dilation 2: 5 × 5). Larger receptive field without more parameters or downsampling (e.g., in segmentation networks).
Output size: ⌊(n − d·(k − 1) − 1) / s⌋ + 1: 7 (s1 d1), 4 (s2 d1), 5 (s1 d2), 3 (s2 d2).
-->

---
section: architectures
---

# Demo: what convolution kernels do

## Classic hand-designed kernels: derivatives and blurring.

<KernelPlayground class="mt-1" />

<!--
Students type the kernel numbers themselves (the reference cards are not clickable). Fractions like 2/16 work.
Start: identity kernel [0 0 0; 0 1 0; 0 0 0] → output = input.
- Sobel X (smoothed 1st derivative along x): responds to brightness changes left→right → vertical edges (building walls, field borders). Blue/orange = sign of the change.
- Sobel Y: same along y → horizontal edges.
- Laplacian (2nd derivative, sum 0): edges and small spots in all directions.
- Gaussian (sum 1): weighted average → blur. Try typing 1 2 1 / 2 4 2 / 1 2 1 without /16: sum 16 → image saturates white. Normalisation matters.
Curves: Gaussian bell, its 1st derivative (Sobel), its 2nd derivative (Laplacian); orange dots = middle row (column for Sobel Y) of the 3 × 3 kernel.
Sum = 0 kernels are shown signed (blue negative, orange positive); otherwise grayscale.
Key message: a CNN LEARNS these 9 numbers per kernel (cf. the learned kernels in the MNIST CNN demo); first layers typically learn edge/blob detectors like these.
As in CNNs, the kernel is applied as cross-correlation (not flipped); borders are replicated.
Photo: Poppelsdorfer Schloss, Wolkenkratzer, CC BY-SA 3.0, Wikimedia Commons.
-->

---
section: architectures
---

# Pooling: summarize each neighborhood

## Each window becomes one number: no weights, smaller map.

<PoolingDemo class="pool-demo" />

<style>
.pool-demo { display: block; width: 100%; height: 305px; margin-top: 6px; }
</style>

<!--
Press play (or step): each window of the feature map is reduced to a single value; click an output cell to compute just that one; click input cells to change values.
- max pooling (most common): keeps the strongest response in each window → "is the feature present somewhere here?"; the blue ring marks the winning cell.
- min: the weakest response (rarely used, for contrast). avg: the mean of the window (e.g. global average pooling at the end of a CNN, cf. the CNN demo).
- size 2 × 2 / 3 × 3 / 4 × 4 with stride = size (no overlap): the feature map shrinks by that factor (8 × 8 → 4 × 4 → 2 × 2). With 3 × 3, the last rows/columns are not covered (grey).
- "global": one window over the whole feature map → a single value per channel (C feature maps → a vector of length C). Global average pooling (avg + global) is the standard bridge between the convolutional part and the classifier in modern CNNs (ResNet etc.); it makes the output independent of the input size and forgets where a feature occurred → translation invariance (this is what the CNN digit demo uses after conv 3).
- No learnable weights: pooling is a fixed operation.
- Why: smaller maps (less compute), larger receptive field for the next layers, and robustness to small shifts (a maximum stays the maximum when it moves within its window).
-->

---
section: architectures
---

# Game: build a circle detector

## Pick 4 kernels: high score for circles, low for everything else.

<CircleCnnDemo class="mt-1" />

<!--
Task for the students: drag 4 kernels from the bank (A–H) into the 4 conv slots (or click a tile; click a slot to remove). The rest of the network is fixed.
Pipeline: conv (+ bias −3) → global max pooling → linear z = 6·(f₁ + f₂ + f₃ + f₄) − 18 → σ(z).
Test bench: circle must score ≥ 90 %, line, diagonal line, diamond and square ≤ 20 %. Click a test shape in the test bench to show it as input with its feature maps.
Solution (unique among all 162 combinations): B, D, G, H = the oriented line detectors (vertical, ↗, horizontal, ↘; +2 along the line, −1 elsewhere). Slot order doesn't matter. Names appear under the tiles once solved.
Why: a circle contains strokes of all four orientations, a line only one, a square only two, a diamond only the diagonals → only the circle reaches f₁ + … + f₄ ≈ 4.
- Conv bias −3: only good matches survive as positive values (a 3-pixel stroke gives 6 → 3); partial matches, e.g. at corners, end up ≤ 0.
- Activation maps (orange = match, blue = no match) and global max pooling: "does this orientation occur anywhere?" → position no longer matters. The coloured outline (one colour per slot) marks the max-pooled pixel on the activation map and in the input: where on the circle each kernel found its stroke.
- No ReLU here: before a global max pool it would be redundant, max(ReLU(x)) = ReLU(max(x)); it would only clip negative pooled values to 0. In deeper networks (conv after conv, or average pooling) the ReLU is essential: without a non-linearity, stacked convolutions collapse into a single linear convolution.
Distractors: A all ones (counts pixels, not orientation), C Sobel Y and F Sobel X (edges between dark and bright areas, not 1-pixel lines), E identity (too weak after the bias).
Take-away: a CNN layer is a bank of pattern detectors; a real CNN LEARNS these kernels from data (next slide: MNIST).
-->

---
section: architectures
---

# Demo: a complete CNN on MNIST

## All kernels and activations of a 3-layer CNN with 1,340 parameters.

<MnistTinyCnnDemo class="mt-1" />

<!--
Everything of the network is visible: input 28 × 28 → conv 1 (6 kernels 3 × 3) + ReLU → max pool (28 → 14) → conv 2 (8 output channels × 6 kernels = 48) + ReLU → max pool (14 → 7) → conv 3 (10 × 8 = 80 kernels) + ReLU → global average pooling (10 numbers) → linear 10 → 10 (100 lines) → softmax.
Reading conv 2 / conv 3: each row is one output channel; its columns are the kernels applied to the numbered maps of the previous layer, summed up.
Colours: kernels orange = positive / blue = negative weight; activation maps orange = strong response; linear lines colour = sign, width = |weight|, brightness = contribution for the current input (|w · f|). Probabilities = colour intensity of the digit circles; the prediction has a dark ring.
Load a sample, then "sweep" or the arrow buttons: all activation maps shift along with the digit (translation equivariance); the 10 pooled values and the prediction stay (invariance through global pooling).
Deeper = larger receptive field: after two poolings, one conv-3 pixel sees a 18 × 18 region of the input → whole strokes and loops (the 2-layer version confused 6s).
Same building blocks as the circle game: kernels detect local patterns, pooling forgets the position, a linear layer combines. Differences: the kernels are LEARNED, and deeper layers combine the patterns of earlier ones.
Model trained WITHOUT shift augmentation: ~95 % test accuracy centred (digit 6: 97 %), 93–95 % at ±4 px, 88–92 % at ±6 px. Bigger CNNs reach > 99 %; this one is deliberately tiny to be drawable (1,340 parameters vs ~100 k for the MLP demo).
Self-drawn digits can still fool it; the "MNIST sample" digits are test images it keeps right for shifts of up to ±4 px.
-->

---
section: architectures
routeAlias: s1-3
layout: bonn-two-cols-header
---

# Structure in Data: Sequences

## Order matters: each step depends on what came before.

::left::

<SequenceStructure class="mt-1" />

::right::

<div class="text-[.72rem]">

- **Neighboring steps are similar**
- **Order matters:** "dog bites man" ≠ "man bites dog"
- **Patterns recur at any time:** green-up every year
- **Long-range dependencies:** harvest depends on the season start
- **Variable length:** sentences, trajectories, time series

<div class="mt-3 rounded-lg bg-gray-100 px-3 py-2 text-center">

Suitable architecture: **share weights over time** and carry information forward.

</div>

</div>

<!--
Bridge from CNNs (2-D spatial structure) to sequence models (1-D order).
The series is synthetic (an idealised crop-field NDVI: bare soil → green-up → peak → senescence → harvest, two seasons, 5-day steps, a little noise).
Hover: 8 consecutive values; neighbouring steps differ only a little. Shuffle: the same values in a fixed random order; season and trend are gone, just as the shuffled image lost its structure.
Inductive biases for sequences: weight sharing over time (the same operation at every time step → equivariance in time; 1-D convolutions do exactly this), a state that carries information forward (RNNs, next slide), and handling variable lengths. Long-range dependencies motivate attention later.
-->

---
section: architectures
layout: bonn-two-cols-header
---

# Example: Activities from a Smart Watch

## BasicMotions: 6 sensor channels, 10 seconds, four activities.

::left::

<div class="text-[.72rem]">

- **Sensors:** 3D accelerometer + 3D gyroscope → **6 channels**
- **Sampling:** 10 s at 10 Hz → **100 time steps**
- **Classes:** walking, standing, running, badminton
- **Size:** 80 recordings (40 train, 40 test)

Each recording: $\mathbf x_1, \dots, \mathbf x_{100} \in \mathbb R^6$

Walking and running are periodic, standing is flat, badminton is bursty.

<div class="mt-3 text-[.6rem] text-gray-500">
Data: BasicMotions, UEA multivariate time series archive (Bagnall et al., 2018),
<a href="https://www.timeseriesclassification.com/description.php?Dataset=BasicMotions" target="_blank">timeseriesclassification.com</a>
</div>

</div>

::right::

<BasicMotionsData />

<!--
A real, small sequence dataset for the next two slides (1D CNN and RNN). Four students performed the four activities while wearing a smart watch.
Every recording: 6 channels (acc x/y/z, gyro x/y/z), 10 Hz for 10 s → a 6 × 100 sequence. Values are standardised per channel (training mean / std).
Use the picker: walking and running show periodic patterns (steps; running faster and larger), standing is almost flat, badminton has irregular bursts.
The pattern that identifies the activity can occur anywhere in the 10 s → translation in time, just as a roof can be anywhere in an image.
Source: BasicMotions, UEA multivariate time series classification archive (Bagnall et al. 2018, arXiv:1811.00075), timeseriesclassification.com.
-->

---
section: architectures
---

# 1D CNN: Convolution over Time

## Kernels slide along time; global max pooling forgets *when* a pattern occurred.

<Cnn1dDemo class="mt-1" />

<!--
A 1D CNN on BasicMotions with 109 parameters: 3 kernels, each covering all 6 channels × 5 time steps (0.5 s), slide over time → ReLU → global max pooling → linear 3 → 4. 100 % accuracy on the 40 test recordings.
Same building blocks as the image CNN, but the kernel moves along one dimension (time) instead of two.
Each kernel learns a short motion pattern; the coloured windows on the input show where in the recording each kernel fired most.
Shift the recording in time (± 1 s, sweep): the activation strips move along (equivariance in time), the max-pooled values and the prediction stay (invariance). On the whole test set: 97.5 % still correct when shifted by 2 s.
Limitation: a kernel only sees 0.5 s; longer context needs more layers / pooling, or a model that carries information along: RNNs (next slide).
-->

---
section: architectures
---

# From a Linear Layer to Recurrence

## The same layer and weights at every time step.

<LinearToRnn class="mt-3" />

<div class="mt-1 mx-auto w-fit rounded-lg bg-[#e8f0f8] px-4 py-1 text-[.8rem] text-[#00457c]">
<strong>Shared weights:</strong> longer sequences, no extra parameters.
</div>

<!--
Start with the same blue Linear layer applied independently at three time steps: h_t = σ(W x_t + b). The same W and b are reused at every step.
Click once: the three views of that layer become RNN cells, with each h_{t−1} feeding into the next step: h_t = σ(W x_t + U h_{t−1} + b). The same W, U and b are reused at every time step.
The diagram shows three steps, but the computation can be repeated for a sequence of any length without adding new weights; only the number of times those weights are applied changes.
The previous hidden state is a learned summary, not simply the previous input vector. The next slide applies this idea to smart-watch recordings.
-->

---
section: architectures
---

# RNN on a Whole Recording

## A hidden state carries information through time.

<RnnDemo class="mt-1" />

<!--
An RNN on BasicMotions with 4 hidden units (68 parameters): h_t = tanh(W x_t + U h_{t−1} + b), read out from the mean of h_1 … h_t → linear 4 → 4. 100 % on the 40 test recordings.
Press play: the recording is processed step by step; the hidden state h_t (middle) summarises everything seen so far; the prediction "so far" (bottom) builds up evidence: on the test set it stays correct from ≈ 2 s on (median; at the latest after 5.7 s).
Right: the cell at the current step with the actual numbers: W (input weights), U (recurrent weights), h_{t−1} → h_t. The same W, U, b are used at every step (weight sharing over time, like a kernel in a CNN), so the RNN handles sequences of any length.
Training note: a plain RNN that only uses the last state h_100 trained badly here (≈ 50–80 %): gradients through 100 tanh steps vanish. Averaging the hidden states helps; gated RNNs (LSTM, GRU) solve this in general (a 4-unit GRU reached ≈ 85–97 %). Long-range dependencies and the sequential (not parallel) computation are the main limitations that attention / transformers address (next part).
-->

---
section: architectures
---

# Training RNNs: Backpropagation Through Time

## Gradients vanish or explode as they flow back through time.

<RnnBptt class="mt-1" />

<!--
The six copies are one shared RNN cell. W labels each input connection, U each recurrent connection. Hidden states h_1 … h_6 sit outside the cells. At the final step, h_6 goes through a linear head to ŷ_6; the loss compares ŷ_6 with the target y_6. Orange arrows trace gradients back from the loss through ŷ_6 and h_6, then through earlier states.
Move the slider. This is deliberately a linear toy model with U = λI and σ'(a_k) = 1. The gradient norm at h_k is |λ|^(6−k) times the norm at h_6. Orange arrow thickness shows this relative scale: |λ| < 1 vanishes toward early steps, |λ| = 1 preserves magnitude, and |λ| > 1 grows. In this special case the product of recurrent Jacobians is exactly U^(6−k). A negative λ would flip gradient direction each step but have the same magnitude behaviour.
In a nonlinear RNN, J_k = diag(σ'(a_k)) U. The same U appears at each step, but the activation derivative changes, so the product is generally not U raised to a power; eigenvalues of U alone do not determine gradient behaviour. The slide's slider isolates the effect of repeated recurrent multiplication.
The gradient with respect to the shared U is a sum of contributions from its uses at each time step, not U raised to a power. Repeated Jacobian products explain how distant contributions can vanish or explode. See Pascanu, Mikolov & Bengio (2013): https://proceedings.mlr.press/v28/pascanu13.html.
This is why the simple final-state RNN mentioned on the previous slide was difficult to train on 100 time steps. The actual demo reads out the mean hidden state, giving the loss shorter routes to early states. Gated cells such as LSTMs and GRUs help maintain useful information over longer spans.
-->

---
section: architectures
---

# From RNNs to Gated Memory

## Gates learn when to keep or update information.

<RnnGatedCells class="mt-1" />

<!--
The plain RNN applies one nonlinear transform to x_t and h_{t−1}; its gradient traverses that transformation at every time step.
LSTM adds a separate cell state c_t. The forget gate f_t scales the old cell state, the input gate i_t controls writing a candidate g_t, and the output gate o_t controls what becomes h_t. The direct cell-state path c_t = f_t ⊙ c_{t−1} + i_t ⊙ g_t can preserve information and allow gradients to pass when f_t stays near 1. It does not guarantee that gradients never vanish.
GRU has one state h_t and two gates. The reset gate r_t controls how much past state enters the candidate. In the convention shown here, z_t controls how much new candidate state is written: z_t near 0 keeps the old state; z_t near 1 replaces it. Other references, including Cho et al. (2014), define z_t as the complementary carry fraction, so their equation swaps z_t and 1−z_t. Both conventions describe the same gating idea.
The LSTM diagram is a newly drawn vertical adaptation of Guillaume Chevalier’s “LSTM Cell” SVG supplied for this lecture (13 May 2017, CC BY 4.0). It retains the reference’s shared hidden-state input bus, separate cell-state path, sigmoid gate blocks, and pointwise operations. The GRU diagram is a newly drawn, vertically flipped schematic based on Jeblad’s “Gated Recurrent Unit, base type” (CC BY-SA 4.0): https://commons.wikimedia.org/wiki/File:Gated_Recurrent_Unit,_base_type.svg . The GRU diagram adaptation is licensed CC BY-SA 4.0: https://creativecommons.org/licenses/by-sa/4.0/ . Each gate is vector-valued and acts elementwise. ⊙ denotes elementwise multiplication. All gate weights and biases are reused at every time step.
References: https://en.wikipedia.org/wiki/Long_short-term_memory ; https://commons.wikimedia.org/wiki/File:Long_Short-Term_Memory.svg ; https://en.wikipedia.org/wiki/Gated_recurrent_unit ; https://docs.pytorch.org/docs/stable/generated/torch.nn.LSTM.html ; https://aclanthology.org/D14-1179/ .
-->

---
section: architectures
---

# LSTMs carry memory through time

## The final state compresses the whole sequence.

<LstmAttentionBridge mode="memory" class="mt-1" />

<!--
The six LSTM boxes are repeated uses of one set of learned weights. At every time step, the cell receives x_t and the previous hidden and cell states, then produces h_t and c_t. The upper orange link carries each four-element cell-state vector c_t to the next step. The separate lower orange path branches from the hidden-state output vector and bends into the next LSTM cell as h_t. The right card draws the final c_6 as a horizontal four-element vector and h_6 as a vertical three-element vector, following the supplied SVG's orientation.
This slide adapts the user's lstm_memory.svg into the lecture's component style. The source asks the key question: the final state summarizes the sequence, but recovering a particular early detail from that compact state can be difficult. An LSTM helps carry information across time; it does not provide direct access to every earlier state from the final state alone.
-->

---
section: architectures
routeAlias: convlstm-clouds
---

# Example: A ConvLSTM Learns to Ignore Clouds

<ConvLstmCloudActivations />

<div v-click="4" class="mt-1 text-[.85rem] text-[#00457c]">
The <strong>input gate i</strong> closes on clouds, so they do not overwrite the cell state c – learned without <strong>cloud labels</strong>.
</div>

<div class="mt-1 text-[0.6rem] text-gray-500">
Rußwurm &amp; Körner (2018): Convolutional LSTMs for Cloud-Robust Segmentation of Remote Sensing Imagery. NeurIPS Spatiotemporal Workshop. <a href="https://arxiv.org/abs/1811.02471" rel="noopener noreferrer">arXiv:1811.02471</a>, Fig. 2 (CC BY 4.0)
</div>

<!--
One convolutional LSTM cell from a crop-type segmentation network, trained end to end on a time series of 46 Sentinel-2 images (2016) with field-parcel crop labels only.
Rows: x input image (RGB), i input gate (sigmoid, 0..1), j modulation gate (tanh, candidate input), c cell state.
Cell update: c_t = f_t ⊙ c_{t-1} + i_t ⊙ j_t. Where i ≈ 0, the new (cloudy) input is not written into the memory.
Clicks: 1 input gate, 2 modulation gate, 3 cell state, 4 highlight cloudy steps t = 13, 26, 31, 33.
At t = 32 the input gate stays open, but the modulation gate changes sign (paper, Sec. 4).
-->

---
section: architectures
---

# Attention lets the LSTM look back

## The final state queries all earlier hidden states.

<LstmAttentionBridge mode="attention" class="mt-1" />

<!--
First show the same six-step LSTM. Click once to reveal six weighted paths from the stored hidden states to the retrieved context vector, matching the supplied SVG's visual structure. The differing red arrow widths illustrate attention weights; they are not calculated from sample data. In this teaching example, c_6 and h_i both have three elements, so the final cell state can be used directly as the query q = c_6^T. K = [h_1 ... h_6] has shape 3 × 6. The product qK gives six logits; alpha = softmax(qK) gives six attention weights. The same hidden states serve as values: V = K^T has one hidden state per row, so z = alpha V = sum_i alpha_i h_i, with h_i treated as row vectors in this equation. This is a weighted retrieval of earlier hidden states.
General attention layers usually add learned query, key and value projections (e.g. q = c_6^T W_q), which also allow states of different sizes. Attention provides a direct read path to earlier stored states, which can help with long-range dependencies; it does not guarantee that information lost before being written into those states can be recovered.
This slide adapts the user's lstm_attention (1).svg into a click-reveal Vue component. It derives the query directly from the last cell state to match the supplied reference.
-->

---
section: architectures
routeAlias: bahdanau-bleu
---

# Attention Keeps Long Sentences Translatable

<div class="bahdanau-row">
  <BleuSentenceLength />
  <div v-click="1" class="bahdanau-model">
    <RnnSearchDiagram />
    <div class="max-w-[11rem] text-[0.62rem] text-gray-500 text-center leading-tight">RNNsearch: s<sub>t</sub> attends to all h<sub>i</sub></div>
  </div>
</div>

<style>
.bahdanau-row { display: flex; align-items: center; gap: 16px; height: 290px; margin: 0 -40px; }
.bahdanau-row .pptx-figure { flex: 1 1 0; width: auto; height: 100%; margin: 0; }
.bahdanau-model { flex: 0 0 auto; height: 100%; display: flex; flex-direction: column; align-items: center; }
.bahdanau-model .rnnsearch-figure { height: calc(100% - 32px); width: auto; }
</style>

<div v-click="2" class="mt-1 text-[.85rem] text-[#00457c]">
Without attention, the whole sentence must fit into <strong>one fixed-size vector</strong>. With attention, the decoder <strong>looks back at every word</strong>.
</div>

<div class="mt-1 text-[0.6rem] text-gray-500">
Bahdanau, Cho &amp; Bengio (2015): Neural Machine Translation by Jointly Learning to Align and Translate. ICLR. <a href="https://arxiv.org/abs/1409.0473" rel="noopener noreferrer">arXiv:1409.0473</a>, Fig. 2 (redrawn from the paper's data) and Fig. 1
</div>

<!--
English-to-French translation; BLEU on the test set grouped by sentence length.
RNNenc: encoder-decoder (Cho et al. 2014) that compresses the source sentence into one fixed-length vector.
RNNsearch: the same encoder-decoder with attention ("soft alignment") over all encoder hidden states.
-30 / -50: trained on sentences of up to 30 / 50 words.
Start: both RNNenc models degrade with sentence length, even below the training length. Click 1: RNNsearch-50 stays at about 26-27 BLEU up to 60 words; RNNsearch-30 still drops beyond its training length, but later.
Click 2: the bottleneck is the fixed-size vector, not the RNN itself. Attention lets the decoder look back. Next step: drop the recurrence entirely (Vaswani et al. 2017).
-->

---
section: architectures
routeAlias: attention-is-all-you-need
clicks: 5
---

# Attention Is All You Need?

## Vaswani et al. (2017): what if we drop the recurrence entirely?

<AttentionIsAllYouNeed class="mt-1" />

<!--
Continues "Attention lets the LSTM look back" with the same diagram.
Start: LSTM + attention as before: q = c6, K = V = the hidden states.
Click 1: if attention does the work, do we still need the RNN? The recurrence is crossed out.
Click 2: replace the LSTM with three linear layers per step, q_t = W_Q x_t, k_t = W_K x_t, v_t = W_V x_t. Same weights at every step, no connections between steps, so all steps can be computed in parallel.
Click 3: the look-back of before: one query (q6) scores all keys, alpha = softmax(q6 K^T), and z6 = sum_i alpha_i v_i.
Click 4: every token sends its own query: Z = softmax(Q K^T) V gives one output token per input token. This is self-attention, the core of a transformer layer (scaling by sqrt(d), multiple heads and the feed-forward layer follow later).
Click 5: without recurrence the model sees a set, not a sequence: which token came first? This motivates positional encodings (later).
Vaswani, A., et al. (2017): Attention Is All You Need. NeurIPS. arXiv:1706.03762.
-->

---
section: architectures
routeAlias: matrix-attention
clicks: 5
---

# Self-Attention in Matrix Form

## Stack the tokens as rows: all queries are answered at once.

<MatrixAttention class="mt-1" />

<!--
Falk scheme: in each product, the second factor sits above the result and the first factor to its left; every result entry is where a row meets a column. Built backwards from the result (six tokens, d = 3; example values).
Start: the attention row of token 6 (weights sum to 1) times the first column of V gives one entry of z6: z_{6,1} = sum_j alpha_6j v_j1 (the numbers add up).
Click 1: the full attention matrix A (T x T) times V gives all outputs Z = A V; row t of Z is z_t.
Click 2: A comes from Q (left, one query per row) and K^T (above, one key per column): a_tj compares q_t with k_j; softmax runs along each row.
Click 3: scaled dot-product attention, Z = softmax(QK^T / sqrt(d)) V. The variance of q.k grows with d; large scores push the softmax towards one-hot and its gradients towards zero. Dividing by sqrt(d) keeps the scores at unit scale (Vaswani et al. 2017).
Click 4: the inputs X (one token per row, T x D) pass through three linear layers W_Q, W_K, W_V (the same ones as on the previous slide): Q = XW_Q, K = XW_K, V = XW_V. Attention for all tokens is a handful of matrix products, computed in parallel on a GPU.
Click 5: hide the internals and treat the layer as one function, Z = SelfAttention_{W_Q,W_K,W_V}(X): T tokens in, T tokens out; the learned parameters are W_Q, W_K, W_V. This notation is reused on the next slides.
-->

---
section: architectures
routeAlias: positional-encoding
clicks: 3
---

# Positional Encoding

## Without recurrence, the position has to be part of the input.

<PositionalEncoding class="mt-1" />

<!--
Start: the indices t = 1..6 are fixed slots; the tokens x_t carry the content. Six tokens pass through one self-attention layer to six outputs.
Click 1: swap the contents x2 and x5 (the indices stay). Because attention weights depend only on token contents, the outputs z2 and z5 swap in exactly the same way and nothing else changes: f(PX) = P f(X) for any permutation P. Self-attention sees a set, not a sequence; "dog bites man" and "man bites dog" look the same.
Click 2: add a position vector p_t = PE(t) to every slot, x~_t = x_t + p_t; the centre box becomes SelfAttention(X + P). p_t depends only on the index t, not on the data, so the same content at another index becomes a different input.
Click 3: the sinusoidal encoding of Vaswani et al. (2017) over the index t (d = 16, t = 0..63; the six slots are marked). Each pair of dimensions is a sine/cosine wave with its own frequency: fast waves separate neighbouring indices, slow waves encode the coarse position. Learned position embeddings (e.g. ViT) are a common alternative.
-->

---
section: architectures
routeAlias: multi-head-attention
clicks: 3
---

# Multi-Head Attention

## Different heads learn different relationships between the same tokens.

<MultiHeadAttention class="mt-1" />

<!--
Start: one head, Z^1 = SelfAttention_{W_Q^1,W_K^1,W_V^1}(X), as on the previous slides. The small matrix is its attention pattern (rows: queries, columns: keys).
Click 1: add heads with their own projections W_Q^h, W_K^h, W_V^h. Each head learns a different pattern; the sketch shows three typical ones: neighbouring tokens, a few key tokens, broad context. The next slide shows real heads on a satellite time series (same colours).
Click 2: concatenate the head outputs token by token: [Z^1 Z^2 Z^3] has size T x 3d.
Click 3: the output projection W_O mixes the heads and maps back to the token size, so layers can be stacked: MultiHead(X) = [Z^1 ... Z^H] W_O. With d = d_model / H per head, H heads cost about as much as one full-size head (Vaswani et al. 2017: H = 8, d_model = 512, d = 64). The attention patterns are illustrative.
-->

---
section: architectures
routeAlias: self-attention-sits
clicks: 0
---

# Self-Attention for Satellite Time Series

## Each attention head learns which acquisition dates to look at.

<img src="./assets/architectures/self-attention-sits.gif" class="w-full max-h-[222px] object-contain mt-1" alt="Raw optical satellite time series (top) and the attention weights of three self-attention heads (bottom, one head per frame): each head focuses on a few dates and largely ignores bright, cloudy observations" />

<div class="mt-2 grid grid-cols-3 gap-4 text-[.74rem] text-[#00457c] leading-snug">
<div><strong>Top:</strong> raw time series of one field, one line per band</div>
<div><strong>Bottom:</strong> attention of one head; each frame is another head</div>
<div><strong>Clouds</strong> (bright in all bands) get almost no attention</div>
</div>

<div class="mt-2 text-[0.6rem] text-gray-500">
Rußwurm &amp; Körner (2020): Self-attention for raw optical Satellite Time Series Classification. ISPRS J. Photogramm. Remote Sens. 169, 421–435. <a href="https://doi.org/10.1016/j.isprsjprs.2020.06.006" rel="noopener noreferrer">doi:10.1016/j.isprsjprs.2020.06.006</a>
</div>

<!--
Back to geospatial data: a transformer encoder classifies crop types from raw Sentinel-2 time series (top-of-atmosphere reflectances, no atmospheric correction or cloud masking).
Top: the input time series of one field parcel, one line per spectral band over the acquisition dates.
Bottom: the attention weights of one self-attention head; lines connect each output position to the input dates it attends to (darker = higher weight). The animation cycles through three heads.
Observation: each head concentrates on a few dates. The bright peaks across all bands (clouds, e.g. around t = 15) receive almost no attention, so the model learns to suppress cloudy observations without cloud labels, similar to the input gate of the ConvLSTM earlier, but with direct access to every date.
Animation from github.com/MarcCoru/crop-type-mapping.
-->

---
section: architectures
routeAlias: transformer-encoder
clicks: 4
---

# Transformer Encoder Block

## Token mixing plus per-token feature mixing.

<TransformerEncoder class="mt-1" />

<!--
Start: the input tokens (with positional encoding) pass through multi-head self-attention, which mixes information across positions.
Click 1: residual connection and layer normalization: Z' = LayerNorm(X + MultiHead(X)). As in ResNets, the layer learns a correction to its input, which makes deep stacks trainable.
Click 2: a feed-forward network (two linear layers with a ReLU) is applied to every token separately and identically: it mixes features within a token, not across tokens.
Click 3: second residual and normalization: Y = LayerNorm(Z' + FFN(Z')). T tokens in, T contextualized tokens out.
Click 4: stack N identical blocks (with separate weights) to build the encoder. Original Transformer (Vaswani et al. 2017): N = 6, 8 heads, d_model = 512, FFN size 2048. This is the post-normalization layout of the original paper; most current models (including ViTs) normalize before each sub-layer (pre-norm).
-->

---
section: architectures
routeAlias: transformer-encoder-full
clicks: 3
---

# Transformer Encoder

## From one block to the full encoder.

<TransformerEncoderFull class="mt-1" />

<!--
Start: exactly the last view of the previous slide (the encoder block), so the slide change is seamless.
Click 1: zoom out. The block shrinks into a stack: the encoder stacks N such blocks with identical structure but separate weights (original Transformer N = 6, ViT-Base N = 12). Deeper blocks combine information from more tokens.
Click 2: the input side. Raw inputs (word IDs, image patches, satellite observations) are mapped to tokens of size d_model by the input embedding (a lookup table for words, a linear layer for patches); the positional encoding is added before the first block: X0 = Embed(X) + P.
Click 3: the output side. One contextualized token per input token: Encoder(X) = Block_N(...Block_1(X0)). These tokens are a learned representation of each input in its context; a small task head (classifier, segmentation decoder) turns them into predictions. The next slides apply exactly this encoder to image patches (Vision Transformer).
-->

---
section: architectures
routeAlias: one-encoder-many-modalities
clicks: 2
---

# One Encoder, Many Modalities

## Change tokenization and head, keep the encoder.

<OneEncoderManyModalities class="mt-1" />

<!--
Start: three tasks with very different inputs. Text is split into (sub)word tokens; images are split into 16 x 16 pixel patches. For classification, an extra learnable class token [CLS] is added.
Click 1: each token is embedded into a vector of the same size (lookup table for words, linear layer for flattened patches) and gets a positional encoding. From here on, all three use the same Transformer encoder: N blocks of multi-head self-attention and MLP.
For next-word prediction (GPT-style), the blocks use a causal mask: each word attends only to earlier words, so the model cannot look ahead at the word it should predict. Otherwise the block is identical.
Click 2: only the head differs. Language: the last output token goes through a linear layer and softmax over the vocabulary to predict the next word. Classification: the [CLS] output token goes through an MLP head to one label for the whole image (the Vision Transformer, next slides). Segmentation: every patch token gets its own class, and the patch classes form a coarse map (models like SegFormer or UNETR add a decoder for full resolution).
The message: the Transformer is a general-purpose token processor. Tokens can be words, image patches, or dates of a satellite time series (earlier slide).
-->

---
section: architectures
routeAlias: cnn-vs-vit-receptive-field
clicks: 2
---

# CNN vs. Vision Transformer: Receptive Fields

<CnnVsVitReceptiveField class="mt-1" />

<div class="mt-1 text-[0.6rem] text-gray-500">
Effective receptive fields averaged over 100 Cityscapes images: Xie et al. (2021), SegFormer: Simple and Efficient Design for Semantic Segmentation with Transformers. NeurIPS. <a href="https://arxiv.org/abs/2105.15203" rel="noopener noreferrer">arXiv:2105.15203</a>
</div>

<!--
Merges the former slides "One convolution sees only a local field of view" and "Attention allows contextual information in one layer".
Start (CNN): a 3x3 convolution only sees its direct neighbours; every further layer adds one ring (3x3, 5x5, 7x7, ...), pooling and strides speed this up. Distant pixels only interact in deep layers. The measured effective receptive field of a CNN (DeepLabv3+) stays small and local in stages 1-4.
Click 1 (Vision Transformer): the image is cut into patches; in self-attention every patch can attend to every other patch, already in the first layer. The measured effective receptive field of a transformer (SegFormer, a hierarchical vision transformer) covers the whole image from stage 1 on, while still emphasizing the neighbourhood: which context matters is learned.
Click 2: locality is a built-in assumption (inductive bias) of CNNs: data-efficient, but context grows slowly. Transformers make few assumptions: global context and flexibility, but they need more training data or large-scale pre-training, which leads to foundation models (end of Part 2).
-->

---
section: architectures
routeAlias: takeaway-1
---

# Takeaway: Architectures

<div class="border-l-4 border-[#f2c300] pl-4 text-[1.15rem] leading-snug font-semibold text-[#00457c]">
Architectures encode assumptions about the structure of data.
</div>

<div class="mt-2 grid grid-cols-2 gap-4 text-[.78rem] text-[#263c4f] leading-snug">
<div><strong class="text-[#00457c]">Images:</strong> grids with correlated neighbours; patterns appear anywhere.</div>
<div><strong class="text-[#00457c]">Sequences:</strong> ordered, mostly smooth, with events far apart.</div>
</div>

<div v-click class="arch-table mt-3">
  <div class="th"></div><div class="th">Assumption (inductive bias)</div><div class="th">Gives</div><div class="th">Limit</div>
  <div class="arch cnn">CNN</div><div>locality and weight sharing</div><div>translation equivariance, hierarchical features</div><div>context grows slowly with depth</div>
  <div class="arch rnn">RNN</div><div>the past fits into a state, updated step by step</div><div>order, memory, causality</div><div>state bottleneck, sequential processing</div>
  <div class="arch vit">Transformer</div><div>any token can relate to any other token</div><div>global context, any modality via tokens</div><div>needs much data; order only via positional encoding</div>
</div>

<div v-click class="mt-2 flex items-center gap-5">
  <div class="flex-1 border-l-4 border-[#f2c300] pl-4 text-[1.02rem] leading-snug font-semibold text-[#00457c]">
    The more data we have, the less we need to build in (i.e., inductive bias).
  </div>
  <div class="w-[215px] shrink-0">
    <DataVsInductiveBias />
    <div class="text-[0.5rem] text-gray-500 text-right leading-tight">after Dosovitskiy et al. (2020), ViT, Fig. 3</div>
  </div>
</div>

<style>
.arch-table { display: grid; grid-template-columns: 92px 1.15fr 1fr 1fr; font-size: .74rem; line-height: 1.3; color: #263c4f; }
.arch-table > div { padding: 3px 8px; border-bottom: 1px solid #dbe5ee; }
.arch-table .th { font-size: .66rem; font-weight: 700; color: #52697d; text-transform: uppercase; letter-spacing: .04em; border-bottom: 1.5px solid #9aaaba; }
.arch-table .arch { font-weight: 800; border-radius: 6px; margin: 2px 0; }
.arch-table .arch.cnn { background: #fff6e0; color: #a97800; }
.arch-table .arch.rnn { background: #ffead8; color: #9b4200; }
.arch-table .arch.vit { background: #fbe6e6; color: #b3302f; }
</style>

<!--
Headline: each architecture builds in an assumption about the structure of the data.
Data has structure: images are grids with local correlations and patterns that can appear anywhere (which justifies sharing weights across positions); sequences are ordered, mostly smooth signals with specific events that may be far apart in time.
Click 1, the table:
CNN: locality (small kernels) and weight sharing (the same filter everywhere) give translation equivariance (pooling adds approximate invariance) and a hierarchy of features; but context only grows slowly with depth (receptive field slide).
RNN: the past is summarized in a fixed-size state that is updated step by step, which builds in order, memory and causality; but the state is a bottleneck and processing is sequential (BLEU plot).
Transformer: any token may relate to any other, and which relations matter is learned from data; this gives global context and works for any modality that can be tokenized (words, patches, dates); but it needs much data, and order has to be added with positional encodings.
Click 2: the trade-off. An inductive bias is a prior: it helps when data is scarce and limits when data is plentiful. Dosovitskiy et al. (2020): pre-trained on ImageNet (1.3M images), ResNets outperform Vision Transformers; with ImageNet-21k (14M) they are on par; with JFT-300M (300M) the ViT is better. The plot is schematic. Link to Lecture 5: inductive biases select among interpolating solutions; scaling laws.
-->

---
layout: bonn-section
sectionColor: "#00457c"
section: self-supervised-learning
sectionTitle: 2 Self-Supervision
routeAlias: part-2
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 2</span>Supervised and Self-Supervised Learning

<div class="self-center px-16 text-[1.15rem] leading-snug italic text-[#00457c]">How can we learn structure and patterns from the data itself?</div>

<!--
Block II: learning objectives, separate from architecture. A CNN or transformer can be trained supervised, by reconstruction, contrastively or by self-distillation.
Structure (28 slides, ~40–45 min): motivation (1–5) · Reconstruct (6–10) · Relate (11–16) · Discover (17–23) · Transfer (24–27) · Summary (28).
Takeaway: the learning signal can be constructed from the data itself – exploiting structure in data. Multimodal learning (CLIP) and foundation models lead into Block III.
-->

---
section: self-supervised-learning
routeAlias: s2-1
layout: bonn-two-cols-header
columns: "minmax(0, 1.45fr) minmax(0, 1fr)"
---

# Recap: How do neural networks learn?

## Prediction, loss, gradient: the label tells the network what to learn.

::left::

<SupervisedLoop />

::right::

<div class="text-[.95rem] leading-relaxed mt-4">

$$\mathcal L = \operatorname{CE}\big(f_\theta(\mathbf x),\, y\big)$$

The learning signal is provided **externally** by a human annotation $y$.

The hidden layers learn intermediate representations only as a side effect of fitting $y$.

</div>

<!--
Reuse the familiar training diagram from Lecture 4 and Lab 4 rather than introducing new notation.
Bridge from Part 1: in the first half we changed the architecture while keeping the learning objective fixed. In the second half we change the learning objective, while potentially keeping the architecture fixed.
Part 1: exploit structure in the architecture (inductive biases). Part 2: exploit structure in the objective (supervision signals).
Set up the question: everything here hinges on y. Where does y come from?
-->

---
section: self-supervised-learning
routeAlias: s2-2
---

# The bottleneck of supervised learning

## Data is abundant, labels are scarce.

<div class="grid grid-cols-[1.25fr_1fr] gap-6 mt-3 items-center">
<DataVsLabels />
<div class="flex flex-col gap-3 text-[.85rem]">
<div class="p-3 rounded-lg border border-slate-200 bg-slate-50">

**Data: cheap**
- Sentinel-2 revisits every few days
- Petabytes of unlabeled imagery

</div>
<div class="p-3 rounded-lg border border-[#b0413e]/40 bg-[#f8e5e4]/50">

**Labels: expensive**
- Experts, field campaigns, crowd work
- A new task needs new labels

</div>
</div>
</div>

<!--
Particularly relevant in Earth observation: acquiring another satellite image is relatively easy compared with acquiring a reliable land-cover map, crop-type annotation or biodiversity observation.
Visual: 50 Sentinel-2 patches, only 3 with a label (illustrative ratio; in practice the gap is many orders of magnitude).
-->

---
section: self-supervised-learning
routeAlias: s2-3
---

# ImageNet: The effort behind the labels

## Millions of images, thousands of categories, verified by humans.

<div class="grid grid-cols-[1fr_1.1fr] gap-6 mt-4 text-[.92rem] items-center">
<div>

- **2009:** 3.2 M images in 5,247 categories, **verified by humans** (Mechanical Turk)
- Later ~14 M images; challenge subset: 1.28 M images, 1,000 classes
- **2012:** AlexNet wins – supervised ImageNet pre-training becomes the default
- Repeat this for every sensor, region and task in EO?

</div>
<div>
<ImageNetErrors />
<div class="mt-1 text-[0.6rem] text-gray-500">Deng et al. (2009), CVPR · Russakovsky et al. (2015), IJCV (ILSVRC results, human estimate)</div>
</div>
</div>

<!--
Reference: Deng, J., Dong, W., Socher, R., Li, L.-J., Li, K. & Fei-Fei, L. (2009). ImageNet: A large-scale hierarchical image database. CVPR. (3.2 M images, 5,247 synsets in the CVPR 2009 paper.)
The success of deep learning was built on an enormous labelling effort that is hard to repeat for every domain.
Chart: ILSVRC top-5 error of the winning entries: 2010 28.2 %, 2011 25.8 %, 2012 16.4 % (AlexNet, first CNN winner), 2013 11.7 %, 2014 6.7 % (GoogLeNet), 2015 3.6 % (ResNet); human estimate about 5.1 % (Russakovsky et al. 2015).
-->

---
section: self-supervised-learning
routeAlias: s2-4
layout: bonn-two-cols-header
columns: "minmax(0, 1.3fr) minmax(0, 1fr)"
---

# Can data supervise its own learning?

## Self-supervised learning: construct the training signal from the data itself.

::left::

<SupervisedLoop :label="false" />

::right::

<div class="mt-4 text-[1.15rem] leading-snug italic text-[#00457c]">

We have enormous amounts of data. Why should learning be limited by our ability to annotate it?

</div>

<div v-click class="mt-6 text-[.9rem]">

**Pretext task:** a task whose targets are derived automatically from unlabeled data.

The pretext task is not the goal – the learned **representation** is.

</div>

<!--
End the introduction with this single question. Then reveal the idea of a pretext task.
Central idea of Part 2. Recurring theme: exploiting structure in data – the same theme as the inductive biases in Part 1, now on the level of the learning objective.
-->

---
section: self-supervised-learning
routeAlias: s2-5
---

# Three families of self-supervised learning

## The families differ in where the learning signal comes from – not in their architecture.

<div class="mt-3">
<SslOverview />
</div>

<!--
Roadmap of Part 2: three intuitive verbs – Reconstruct, Relate, Discover – are more memorable than a succession of paper names; each is a fundamentally different way of obtaining supervision from data.
The three families are a didactic taxonomy, not a strict scientific classification: modern methods such as DINOv2 combine ideas from several families.
Cards link to the first slide of each family.
-->

---
section: self-supervised-learning
routeAlias: ssl-reconstruct
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-1">Reconstruct</span>Autoencoders: Learning through compression

## Encode into a small latent code, decode back – the bottleneck forces a summary.

<div class="grid grid-cols-[1.6fr_1fr] gap-6 items-center mt-2">
<AutoencoderDiagram />
<div class="text-[.95rem]">

$$\mathcal L = \lVert \mathbf x - g_\phi(f_\theta(\mathbf x)) \rVert^2$$

The input is its own target: no label needed.

$\dim \mathbf z \ll \dim \mathbf x$: the code must keep what matters most.

</div>
</div>

<!--
Most intuitive starting point: students already understand regression losses and dimensionality reduction.
Reference: Hinton, G. E. & Salakhutdinov, R. R. (2006). Reducing the dimensionality of data with neural networks. Science.
Demo idea: MNIST autoencoder with a 2-D latent space, coloured by the (unused) digit label.
-->

---
section: self-supervised-learning
routeAlias: s2-pca
clicks: 2
---

# PCA is a linear autoencoder

## Per pixel: 13 Sentinel-2 bands → $k$ components → 13 bands.

<PcaSentinelAutoencoder class="mt-1 max-h-[300px]" />

<div class="text-[.9rem] -mt-1">

Encoder $\mathbf z = W^\top(\mathbf x - \boldsymbol\mu)$, decoder $\hat{\mathbf x} = W\mathbf z + \boldsymbol\mu$: one linear layer each, $W$ = top-$k$ eigenvectors. Correlated bands make a few components enough.

</div>

<!--
Bridge from Lecture 3 (PCA) to autoencoders: the principal component transform (PCT) is the encoder, the inverse PCT the decoder, the principal components are the bottleneck z.
Clicks: k = 2 (93 % explained variance), k = 3 (96 %), k = 6 (99 %). Ask students what is lost at k = 2: fine colour differences (red roofs, water), which carry little variance.
PCA finds W in closed form (eigendecomposition); an autoencoder learns it by gradient descent on the reconstruction loss – and can add nonlinearities (next slide).
-->

---
section: self-supervised-learning
routeAlias: s2-pca-nn
clicks: 1
---

# Replace PCT by neural networks

## Encoder and decoder become learned, nonlinear networks.

<MlpSentinelAutoencoder class="mt-1 max-h-[210px]" />

<div v-click class="mt-1 text-[.72rem] leading-tight">

| | PCA | Neural autoencoder |
|---|---|---|
| Encoder / decoder | $W^\top(\mathbf x-\boldsymbol\mu)$ / $W\mathbf z+\boldsymbol\mu$ — linear | $f_\theta$ / $g_\phi$ — layers with nonlinearities (ReLU) |
| How it is fitted | closed form (eigenvectors of band covariance) | gradient descent on $\lVert \mathbf x - g_\phi(f_\theta(\mathbf x)) \rVert^2$ |
| Code $\mathbf z$ | orthogonal, ordered by explained variance | unordered, entangled – but can follow curved structure |

</div>

<!--
Direct continuation of the PCA slide: keep the per-pixel 13-band setting and k = 3, swap PCT / inverse PCT for small MLPs (13 → hidden → 3 → hidden → 13).
The right image is the target, not a reconstruction: the input is its own label.
With linear activations and squared loss the optimum spans the same subspace as PCA (next slide, Baldi & Hornik 1989); the nonlinearities are what make the autoencoder more expressive.
Per pixel only: spatial context needs convolutional encoders (CNN autoencoders, later MAE).
Click: comparison table PCA vs. neural autoencoder.
-->

---
section: self-supervised-learning
routeAlias: s2-7
clicks: 2
---

# From PCA to nonlinear autoencoders

## A linear autoencoder recovers the PCA subspace; nonlinearity allows curved manifolds.

<PcaVsAutoencoder class="mt-4" />

<div class="mt-2 text-[.8rem] text-slate-500">PCA: Lecture 3 · linear autoencoder ≡ PCA subspace (Baldi &amp; Hornik, 1989)</div>

<!--
Reference: Baldi, P. & Hornik, K. (1989). Neural networks and principal component analysis. Neural Networks.
Limitation to set up the next slide: plain reconstruction can learn low-level detail rather than semantics.
Clicks: 1 linear autoencoder = PCA (reconstructions on the first principal axis, grey lines = errors); 2 nonlinear autoencoder (idealized: reconstructions on the curve). The legend shows the mean squared reconstruction errors of both.
-->

---
section: self-supervised-learning
routeAlias: s2-8
layout: bonn-two-cols-header
columns: "minmax(0, 1fr) minmax(0, 1fr)"
---

# What if we hide parts of the input?

## Removing information forces the model to exploit dependencies within the data.

::left::

<AutoencoderDiagram />
<AutoencoderDiagram masked class="mt-2" />

::right::

<div class="text-[.85rem]">

| Method | Core idea |
|---|---|
| Classical autoencoder | Compress and reconstruct the input |
| Denoising autoencoder | Recover the original from a corrupted input |
| BERT (2018) | Predict missing words from their context |
| MAE (2022) | Predict missing image patches |
| SatMAE (2022) | Exploit spatial, temporal and spectral structure in satellite data |

</div>

<!--
The main transition: from compression as a constraint to missing information as a learning signal.
With masking, no bottleneck is needed: the identity function cannot fill in what it does not see.
References: Vincent, P. et al. (2008). Denoising autoencoders. ICML. · Cong, Y. et al. (2022). SatMAE. NeurIPS.
-->

---
section: self-supervised-learning
routeAlias: s2-9
---

# Masked language modeling and BERT

## Hide part of the input, predict it from the context: the same task in every modality.

<MaskedPrediction class="mt-4" />

<div class="mt-4 grid grid-cols-2 gap-6 text-[.9rem]">
<div>

- **BERT:** mask ~15 % of the tokens, predict them from **both sides**
- To fill the gap, the model must learn language and the world

</div>
<div>

- Transformer encoder (Part 1)
- Related: next-token prediction (GPT, Lecture 5)

</div>
</div>

<!--
Reference: Devlin, J. et al. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL.
Visual: the same pretext task in three modalities: a masked word (BERT), a masked image patch (MAE), masked observations in an NDVI time series (as in self-supervised SITS models). The [CLS]-free bidirectional context is what distinguishes BERT from GPT-style next-token prediction.
-->

---
section: self-supervised-learning
routeAlias: s2-10
---

# Masked image modeling and MAE

## Mask 75 % of the patches; the encoder sees only the rest, a light decoder fills in.

<div class="grid grid-cols-[1.35fr_1fr] gap-5 mt-2 items-center">
<img src="./assets/ssl/mae-architecture.svg" class="w-full" alt="MAE architecture: masked patches, encoder on visible patches only, decoder reconstructs the image" />
<div class="text-[.85rem]">

- Images are redundant: a **high masking ratio** makes the task hard
- Encoder processes only ~25 % of the patches → efficient
- Loss only on the masked patches

</div>
</div>

<div class="grid grid-cols-3 gap-3 mt-3">
<img src="./assets/ssl/mae-sample-1.jpg" class="w-full rounded" alt="MAE example: masked, reconstruction, original" />
<img src="./assets/ssl/mae-sample-2.jpg" class="w-full rounded" alt="MAE example: masked, reconstruction, original" />
<img src="./assets/ssl/mae-sample-3.jpg" class="w-full rounded" alt="MAE example: masked, reconstruction, original" />
</div>
<div class="flex justify-between text-[0.6rem] text-gray-500 mt-1">
<span>each: masked (80 %) · reconstruction · original</span>
<span>He et al. (2022), Masked Autoencoders Are Scalable Vision Learners, CVPR, Figs. 1–2 (arXiv:2111.06377, CC BY 4.0)</span>
</div>

<!--
Reference: He, K. et al. (2022). Masked autoencoders are scalable vision learners. CVPR.
Geospatial variant: SatMAE adapts MAE to multispectral and temporal satellite data.
Figures from the MAE paper (CC BY 4.0): Fig. 1 architecture, Fig. 2 examples on ImageNet validation images with 80 % masking (left: masked input, middle: reconstruction, right: original).
-->

---
section: self-supervised-learning
routeAlias: ssl-relate
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-1">Relate</span>Learning relationships between samples

## No more reconstruction: we directly learn the geometry of the representation space.

<div class="grid grid-cols-[1.35fr_1fr] gap-6 mt-4">
<div class="text-[.85rem]">

| Method | Where does the supervision come from? |
|---|---|
| Spatial triplets (Tile2Vec) | Nearby vs. distant locations |
| SimCLR (2020) | Two augmented views of the same image |
| MoCo (2020) | Augmented views, momentum encoder, queue of negatives |
| CLIP (2021) | Corresponding images and text descriptions |
| SatCLIP (2024) | Corresponding locations and satellite images |

</div>
<div class="text-[.9rem]">

**Progression:** from similarity within one modality to **alignment across modalities**.

<div class="mt-4 p-3 rounded-lg bg-slate-50 border border-slate-200 text-[.82rem]">

**Nuance:** a triplet loss is not inherently self-supervised – it becomes so when the triplets are built without manual labels. CLIP uses naturally occurring image–text pairs rather than being strictly annotation-free.

</div>
</div>
</div>

<!--
The objective changes fundamentally. Positive pairs should be close, negative pairs far apart.
Geospatial intuition (Tobler's first law): nearby locations tend to be similar – a free source of positive pairs.
-->

---
section: self-supervised-learning
routeAlias: s2-12
layout: bonn-two-cols-header
columns: "minmax(0, 1.3fr) minmax(0, 1fr)"
---

# Triplet loss

## The anchor must be closer to the positive than to the negative – by at least a margin.

::left::

<TripletSpace />

::right::

<div class="text-[.95rem]">

$$\mathcal L = \max\big(0,\; d(\mathbf z_a, \mathbf z_p) - d(\mathbf z_a, \mathbf z_n) + m\big)$$

- Geometric and easy to interpret – the starting point before InfoNCE
- Origin: face verification (FaceNet, 2015)
- **Tile2Vec:** neighbouring satellite tiles are positives, distant tiles negatives

</div>

<!--
Start with the triplet loss because its geometric interpretation is much easier to understand than InfoNCE.
Click "gradient step": the positive is pulled in, the negative pushed out, until the margin is satisfied and the loss is zero.
References: Schroff, F. et al. (2015). FaceNet. CVPR. · Jean, N. et al. (2019). Tile2Vec. AAAI.
-->

---
section: self-supervised-learning
routeAlias: s2-13
---

# From triplets to contrastive learning

## Compare one positive against many negatives at once: a softmax over similarities.

<div class="text-center text-[1rem] mt-1">

$\mathcal L = -\log \dfrac{\exp(\mathrm{sim}(\mathbf z, \mathbf z^+)/\tau)}{\sum_{k} \exp(\mathrm{sim}(\mathbf z, \mathbf z_k)/\tau)}$

</div>

<InfoNce class="mt-2" />

<!--
Reference: van den Oord, A. et al. (2018). Representation learning with contrastive predictive coding. arXiv:1807.03748.
InfoNCE is cross-entropy over the batch.
Interactive: move the temperature slider. Low tau sharpens the softmax, so hard negatives (z1, close to the anchor) dominate the gradient; high tau spreads the weight over all negatives. The loss is the cross-entropy of picking the positive.
-->

---
section: self-supervised-learning
routeAlias: s2-14
---

# SimCLR and data augmentation

## Two augmentations of one image are a positive pair; the rest of the batch are negatives.

<SimclrDiagram class="mt-3" />

<div class="mt-1 text-[0.6rem] text-gray-500">Framework after Chen et al. (2020), A Simple Framework for Contrastive Learning of Visual Representations, ICML, Fig. 2 · redrawn with a Sentinel-2 patch</div>

<!--
Reference: Chen, T. et al. (2020). A simple framework for contrastive learning of visual representations. ICML.
Geospatial variant: SeCo (Mañas et al., 2021) uses the same location at different seasons as positives.
Augmentation gallery: crops, flips/90° rotations and blur are usually harmless for satellite images (no canonical orientation). Colour jitter and grayscale change or remove the spectral signal that often carries the class information (e.g. vegetation in the near infrared) – augmentations are an inductive bias and must fit the data.
-->

---
section: self-supervised-learning
routeAlias: s2-15
---

# MoCo and momentum encoders

## A queue of past keys as negatives, encoded by a slowly moving copy of the network.

<div class="grid grid-cols-[1.4fr_1fr] gap-6 mt-3 items-center">
<MocoDiagram />
<div class="text-[.88rem]">

- **Problem:** many negatives need huge batches
- **Queue:** reuse keys of previous batches
- **Momentum encoder** keeps the keys consistent, $m \approx 0.999$

</div>
</div>

<div class="mt-1 text-[0.6rem] text-gray-500">After He et al. (2020), Momentum Contrast for Unsupervised Visual Representation Learning, CVPR, Fig. 1 (redrawn)</div>

<!--
Treat MoCo as a historical stepping stone – no need to understand it mathematically in detail.
Reference: He, K. et al. (2020). Momentum contrast for unsupervised visual representation learning. CVPR.
The momentum (EMA) encoder reappears as the teacher in DINO.
Diagram redrawn after MoCo Fig. 1: the query encoder is trained by backpropagation; the key encoder is a moving average of it (no gradient), which keeps the keys in the queue comparable over many batches.
-->

---
section: self-supervised-learning
routeAlias: s2-16
layout: bonn-two-cols-header
columns: "minmax(0, 1.2fr) minmax(0, 1fr)"
---

# CLIP: Aligning different modalities

## Image–text pairs: maximise the similarity of matching pairs along the diagonal.

::left::

<ClipMatrix />

::right::

<div class="text-[.9rem]">

- Image encoder + text encoder → one shared embedding space
- The similarity matrix extends the triplet loss to **many samples at once**: each row is a classification over the batch
- ~400 M image–text pairs from the web
- **Zero-shot:** compare an image with "a satellite image of {class}"
- Geospatial: RemoteCLIP (image–text), SatCLIP (image–location)

</div>

<!--
Values in the matrix are illustrative. Toggle "softmax per row" to show the InfoNCE view.
Brings us back to the central topic of Geospatial Representation Learning: representation spaces in which very different modalities can be compared. Location encoders: Lecture 7.
Reference: Radford, A. et al. (2021). Learning transferable visual models from natural language supervision. ICML.
-->

---
section: self-supervised-learning
routeAlias: ssl-discover
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-1">Discover</span>There is structure even before training

## A randomly initialised CNN already produces somewhat meaningful features.

<div class="grid grid-cols-[1.2fr_1fr] gap-6 mt-4 text-[.95rem] items-center">
<div>

- The architecture encodes assumptions: **locality, hierarchy, shared patterns** (Part 1)
- Can we **amplify** this weak structure through learning?

</div>
<div>
<RandomCnnBars />
<div class="mt-1 text-[0.6rem] text-gray-500">Caron et al. (2018), Deep Clustering for Unsupervised Learning of Visual Features, ECCV</div>
</div>
</div>

<!--
Potentially the most intellectually interesting family: it connects back to the inductive biases of the first half.
Evidence: DeepCluster (Caron et al., 2018) reports a linear classifier on a random AlexNet far above chance on ImageNet. Related: Deep Image Prior (Ulyanov et al., 2018).
The number on the slide is from the DeepCluster introduction: "a multilayer perceptron classifier on top of the last convolutional layer of a random AlexNet achieves 12% in accuracy on ImageNet while the chance is at 0.1%".
-->

---
section: self-supervised-learning
routeAlias: s2-18
layout: bonn-two-cols-header
columns: "minmax(0, 1.25fr) minmax(0, 1fr)"
---

# DeepCluster: Amplifying structure

## Cluster the features, use the cluster ids as labels, train, and repeat.

::left::

<DeepClusterLoop />

::right::

<div class="text-[.9rem]">

Every component is already known:

- CNN feature extraction
- k-means clustering
- classification with cross-entropy
- backpropagation

The innovation is the **feedback loop**.

<div class="mt-3 p-3 rounded-lg bg-slate-50 border border-slate-200 text-[.82rem]">

Back to the first diagram: we recover the missing labels – except that we now **generate them ourselves**.

</div>
</div>

<!--
DeepCluster alternates between clustering the representations and using the cluster assignments as classification targets.
Pitfalls: empty clusters, one giant cluster absorbing everything (degenerate solutions) – motivates SeLa.
Reference: Caron, M., Bojanowski, P., Joulin, A. & Douze, M. (2018). Deep clustering for unsupervised learning of visual features. ECCV.
-->

---
section: self-supervised-learning
routeAlias: s2-19
---

# SeLa: Learning our own labels

## Assign pseudo-labels so that every cluster is used equally – an optimal-transport problem.

<SinkhornDemo class="mt-3" />

<div class="mt-1 text-[0.6rem] text-gray-500">Asano, Rupprecht &amp; Vedaldi (2020), Self-labelling via simultaneous clustering and representation learning, ICLR · toy example</div>

<!--
Treat SeLa (and SwAV) as historical stepping stones rather than methods students must understand mathematically.
Reference: Asano, Y. M., Rupprecht, C. & Vedaldi, A. (2020). Self-labelling via simultaneous clustering and representation learning. ICLR.
Interactive toy example: 8 samples, 4 clusters. The network predictions favour cluster c1 (collapse). Each Sinkhorn step rescales columns (equal cluster mass) and rows (one label per sample) of P^lambda (lambda = 3); after a few steps every cluster gets 2 samples. Dots: hard pseudo-label per sample; bars: cluster sizes.
-->

---
section: self-supervised-learning
routeAlias: s2-20
---

# From pseudo-labeling to self-distillation

## From hard cluster labels to the network's own soft predictions as targets.

<div class="mt-4 text-[.9rem]">

| Method | Learning signal | Mechanism |
|---|---|---|
| DeepCluster (Caron et al., 2018) | Cluster assignments | Alternating clustering and classification |
| SeLa (Asano et al., 2020) | Balanced pseudo-labels | Joint representation learning and optimal transport |
| SwAV (Caron et al., 2020) | Cluster assignments across views | Predict the assignment of one view from another |
| DINO (Caron et al., 2021) | Soft teacher predictions | Student–teacher self-distillation |
| DINOv2 (Oquab et al., 2023) | Image- and patch-level targets | Large-scale transferable visual representations |

</div>

<!--
Knowledge distillation (Hinton et al., 2015): a student mimics a teacher's output distribution. Self-distillation: the teacher is derived from the student itself.
Related without clusters: BYOL (Grill et al., 2020) – no negatives, predictor + momentum target network.
-->

---
section: self-supervised-learning
routeAlias: s2-21
layout: bonn-two-cols-header
columns: "minmax(0, 1.35fr) minmax(0, 1fr)"
---

# DINO: A model teaching itself

## The student matches the teacher's output on another view; the teacher follows the student.

::left::

<DinoDiagram />

::right::

<div class="text-[.9rem]">

$$\theta_t \leftarrow \lambda\,\theta_t + (1-\lambda)\,\theta_s$$

- Only the **student** receives gradients; the teacher is an exponential moving average of the student
- Loss: cross-entropy between teacher and student distributions
- **No negative examples** needed
- Centering + sharpening of the teacher outputs help prevent collapse

</div>

<!--
Multi-crop: the teacher sees only global crops, the student sees global and local crops → local-to-global correspondence.
Reference: Caron, M. et al. (2021). Emerging properties in self-supervised vision transformers. ICCV.
-->

---
section: self-supervised-learning
routeAlias: s2-22
---

# Emergent semantic structures

## Without any labels, DINO's attention maps segment objects.

<img src="./assets/ssl/dino-attention.jpg" class="w-full mt-3 rounded" alt="Images and the self-attention of the class token in DINO's last layer: the attention outlines the main objects" />

<div class="grid grid-cols-2 gap-6 mt-3 text-[.88rem]">
<div>

- Self-attention of the **[CLS] token**, last layer: it outlines objects – never trained to segment

</div>
<div>

- Frozen features work well for **k-NN** classification

</div>
</div>

<div class="mt-1 text-[0.6rem] text-gray-500">Caron et al. (2021), Emerging Properties in Self-Supervised Vision Transformers, ICCV, Fig. 1 (arXiv:2104.14294, CC BY 4.0)</div>

<!--
Climax of the Discover family. Ties back to the ViT attention slides of Part 1.
Figure: DINO Fig. 1 (CC BY 4.0): self-attention of the [CLS] token on the heads of the last layer of a ViT-S/8 trained without labels.
-->

---
section: self-supervised-learning
routeAlias: s2-23
---

# Why does the representation not collapse?

## A constant output minimises many SSL losses – every method needs a safeguard.

<div class="mt-4 text-[.92rem]">

If we only ask two representations to be identical, the easiest solution is to map **everything to the same vector**.

| Family | Mechanism discouraging trivial solutions |
|---|---|
| Reconstruction | Bottleneck, corruption and the reconstruction requirement |
| Contrastive learning | Negative samples |
| Clustering | Non-degenerate (balanced) cluster assignments |
| Self-distillation | Teacher dynamics (EMA, stop-gradient), centering and sharpening |

<div class="mt-4 text-[1.05rem] italic text-[#00457c]">The challenge is not simply to extract structure, but to extract informative, non-trivial structure.</div>

</div>

<!--
Unifying slide for the three families.
Related: VICReg (Bardes, Ponce & LeCun, 2022) – explicit variance and covariance regularisation.
-->

---
section: self-supervised-learning
routeAlias: ssl-transfer
layout: bonn-two-cols-header
columns: "minmax(0, 1.35fr) minmax(0, 1fr)"
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-1">Transfer</span>Pre-training and downstream tasks

## Learn general structure once – reuse it for many specific tasks.

::left::

<PretrainTransfer />

::right::

<div class="text-[.95rem] mt-4">

The pre-training task is often **not** the task we actually care about.

Nobody needs a model that fills in masked patches or predicts cluster indices – we need the **encoder** it produces.

</div>

<!--
This must be the conclusion of the section; otherwise students rightly ask why we spend so much effort reconstructing images or predicting meaningless cluster indices.
-->

---
section: self-supervised-learning
routeAlias: s2-25
---

# Linear probing and fine-tuning

## How much of the pre-trained model do we adapt?

<TrainableLayers class="mt-5" />

<!--
Linear probing (and k-NN) is the standard evaluation protocol for SSL methods: how linearly separable is the representation already? Fine-tuning is the standard deployment choice.
Few-shot learning sits between linear probing and fine-tuning: adapt with only a handful of labelled examples. Zero-shot: no task-specific training at all, e.g. CLIP compares image embeddings with embeddings of text prompts.
-->

---
section: self-supervised-learning
routeAlias: s2-26
layout: bonn-two-cols-header
columns: "minmax(0, 1.4fr) minmax(0, 1fr)"
---

# Learning with fewer labels

## Good pre-trained representations reach the same performance with far fewer labels.

::left::

<LabelEfficiency />

::right::

<div class="mt-2">
<SimclrFewLabels />
<div class="mt-1 text-[0.6rem] text-gray-500">ImageNet top-1 · Chen et al. (2020), SimCLR, Table 7</div>
<div class="mt-3 text-[.85rem]">

The gap is largest when labels are scarce – exactly the Earth-observation setting.

</div>
<div class="mt-1 text-[.7rem] text-slate-500">Left: conceptual · right: measured</div>
</div>

<!--
The most important plot of the section.
Right: measured ImageNet top-1 accuracy with 1 % / 10 % of the labels (SimCLR, Table 7): supervised ResNet-50 25.4 / 56.4 %; SimCLR ResNet-50 48.3 / 65.6 %; SimCLR ResNet-50 (4x) 63.0 / 74.4 %. Dashed: supervised ResNet-50 with all labels, 76.5 %. With 1 % of the labels, pre-training more than doubles the accuracy.
DINOv2: frozen features with simple linear heads already perform well on many tasks.
Possible EO extension: EuroSAT / BigEarthNet with few labels.
-->

---
section: self-supervised-learning
routeAlias: s2-27
---

# From representations to foundation models

## Large-scale pre-training yields models that serve many tasks.

<div class="grid grid-cols-[1.2fr_1fr] gap-6 mt-4 text-[.92rem]">
<div>

- **Foundation model:** trained on broad data, adaptable to a wide range of downstream tasks
- Ingredients: architecture (Part 1) + self-supervised objective (Part 2) + large, diverse data
- Examples: BERT / GPT (language), CLIP, MAE, DINOv2 (vision)

</div>
<div class="p-3 rounded-lg bg-slate-50 border border-slate-200 text-[.85rem]">

**Segment Anything (SAM)** shows the paradigm spectacularly – but it is *not* purely self-supervised: it was trained on over one billion masks collected with a model-assisted data engine. The relevant point is its generalisation without task-specific training.

</div>
</div>

<!--
References: Bommasani, R. et al. (2021). On the opportunities and risks of foundation models. arXiv:2108.07258. · Kirillov, A. et al. (2023). Segment Anything. ICCV.
Geospatial foundation models and their Earth embeddings follow in Lecture 7.
-->

---
section: self-supervised-learning
routeAlias: takeaway-2
---

# Summary: Exploiting structure in data

## Better representations, fewer labels.

<div class="grid grid-cols-2 gap-6 mt-6">
<div class="p-4 rounded-lg border border-slate-200 bg-slate-50">
<div class="font-semibold text-[1.1rem] text-[#00457c]">Structure in the architecture</div>
<div class="text-sm italic opacity-80 mb-2">How should the model process data?</div>
<div class="text-[.92rem] leading-relaxed">CNNs – spatial locality<br>RNNs – sequential dependencies<br>Transformers – interactions</div>
<div class="mt-3 text-sm font-semibold text-[#00457c]">→ inductive biases</div>
</div>
<div class="p-4 rounded-lg border border-slate-200 bg-slate-50">
<div class="font-semibold text-[1.1rem] text-[#00457c]">Structure in the objective</div>
<div class="text-sm italic opacity-80 mb-2">How should the model learn from data?</div>
<div class="text-[.92rem] leading-relaxed">Reconstruct – missing information<br>Relate – similarities<br>Discover – emerging patterns</div>
<div class="mt-3 text-sm font-semibold text-[#00457c]">→ self-supervision</div>
</div>
</div>

<!--
Brings the two halves of Lecture 6 together and reinforces the central message of the course: we do not always need to teach a model how to solve a specific problem. We can first teach it how to represent the world, and then use that representation to solve many problems.
-->

---
section: closing
sectionTitle: Closing
---

# Summary

<!--
Summary placeholder: Part 1, architectures encode assumptions about the structure of data; Part 2, self-supervised objectives learn that structure from the data itself; together with large data they give reusable, pre-trained representations.
-->

---
section: closing
---

# Next: Earth Embeddings

<div class="mt-8 border-l-4 border-[#f2c300] pl-4 text-[1.2rem] leading-snug font-semibold text-[#00457c]">
We have learned how to construct and train models that produce meaningful representations of geospatial observations. In the next lecture, we will investigate how these representations can be used to represent the Earth itself.
</div>

<!--
Lecture 6: how representations are learned. Lecture 7: how the Earth itself is represented through learned embeddings.
-->

---
layout: learning-outcomes
mode: after
meeting: lecture-06
section: closing
sectionTitle: Closing
---

# Revisit the learning outcomes
