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

# Deep Architectures and Self-Supervised Learning

## How do we learn general-purpose representations from geospatial data?

<!--
Lecture 5 ended with scaling laws and next-token prediction as a self-supervised objective.
Lecture 6 brings together three dimensions of designing a representation learning model:
architecture (how do we process structured data?), learning objective (which learning signal?),
and training data and modalities (what do we learn from?). Geospatial foundation models combine all three.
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

<LearningOutcome id="geospatial-foundation-models">
<strong>Explain</strong> how geospatial foundation models combine architectures, self-supervision and multimodal data into reusable representations.
</LearningOutcome>

<!--
Outcomes 1–2: Part 1, deep neural network architectures. Outcomes 3–5: Part 2, supervised and self-supervised learning.
Outcome 6: Part 3, geospatial foundation models.
Students rate their understanding now and again at the end of the lecture.
-->

---
section: opening
---

# Today: Three Parts

<div class="grid grid-cols-3 gap-5 mt-8">

<Link to="part-1" class="!border-0 no-underline text-current">
<div class="h-full p-4 rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100">
<div class="w-9 h-9 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold">1</div>
<div class="font-semibold text-[1.05rem] mt-3 leading-snug text-[#00457c]">Deep Neural Network Architectures</div>
<div class="text-sm italic mt-2 opacity-80">How do we design neural networks that exploit the structure of data?</div>
<div class="text-sm mt-3 leading-relaxed">MLPs · CNNs · RNNs · attention · transformers · vision transformers</div>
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

<Link to="part-3" class="!border-0 no-underline text-current">
<div class="h-full p-4 rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100">
<div class="w-9 h-9 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold">3</div>
<div class="font-semibold text-[1.05rem] mt-3 leading-snug text-[#00457c]">Geospatial Foundation Models</div>
<div class="text-sm italic mt-2 opacity-80">How can we learn reusable representations from large-scale, multimodal geospatial data?</div>
<div class="text-sm mt-3 leading-relaxed">SatMAE · CROMA · MMEarth · DOFA · multimodal learning · using pretrained models</div>
</div>
</Link>

</div>

<!--
Three dimensions of model design: architecture (Part 1), learning objective (Part 2), training data and modalities (Part 3).
Geospatial foundation models bring these dimensions together.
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

## Stack logistic regressions: the outputs of one layer are the inputs of the next.

::left::

<div class="h-[300px]">
  <StackedLogisticGraph />
</div>

::right::

<div class="text-[.78rem]">

**Hidden layer:** $\mathbf h = \sigma\left(\mathbf W_1\mathbf x\right)$, logistic regressions on $\mathbf x$

**Output layer:** $p = \sigma\left(\mathbf w_2^\top\mathbf h\right)$, a logistic regression on $\mathbf h$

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

## Generalization requires inductive bias: choose a model that suits the data.

::left::

<div class="text-[.78rem]">

**From lecture 5**

- Training fit alone cannot explain generalization: many models fit the training data equally well.
- **Inductive biases** decide which of these solutions training selects.
- Sources: **architecture**, regularization, optimization, data and augmentation.

</div>

::right::

<div class="text-[.78rem]">

**Today: the architecture as inductive bias**

Images have structure: a pattern means the same, wherever it appears.

- **Locality:** small kernels look at neighboring pixels.
- **Weight sharing:** the same kernel at every position → **translation equivariance**.
- **Pooling:** summarizes positions → (approximate) **translation invariance**.

</div>

::bottom::

<div class="mt-2 rounded-lg bg-gray-100 px-5 py-2 text-center text-[.8rem]">

One way to improve generalization: an **architecture that suits the data**. CNNs encode translation equivariance.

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

## An image is not just a list of numbers: where a pixel is matters.

::left::

<ImageStructure class="mt-1" />

::right::

<div class="text-[.72rem]">

**Images: pixels on a grid, with spatial structure**

- **Neighboring pixels are similar** (hover over the photo)
- **Local patterns:** edges, corners, textures
- **Patterns appear anywhere:** a roof is a roof, wherever it is (translation)
- **Hierarchy:** edges → parts → objects
- **Channels:** RGB or many spectral bands

</div>

::bottom::

<div class="mt-2 rounded-lg bg-gray-100 px-5 py-2 text-center text-[.8rem]">

Shuffle the pixels: the image is gone, yet an **MLP would learn just as well**. It ignores this structure.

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

## A dimension of $\mathbf x$ does not have to be a separate variable: it can be a pixel.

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

## Flatten the 28 × 28 image into a vector, then apply the MLP: 784 → 128 → 10.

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

## Multiply input values by the kernel weights and sum – the same weights everywhere.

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

## Common fixed kernels from computer vision: first and second derivatives, and blurring.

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

## Reduce every window to one number (max, min or average): no weights, smaller feature map.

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

## Pick the 4 kernels that make the circle score high – and everything else low.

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

## Every kernel, activation map and weight of a 3-layer CNN with only 1,340 parameters.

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

## In a sequence, the order matters: time steps depend on what came before.

::left::

<SequenceStructure class="mt-1" />

::right::

<div class="text-[.72rem]">

**Sequences: ordered along time (or position)**

- **Neighboring steps are similar** (hover over the series)
- **Order matters:** "dog bites man" ≠ "man bites dog"
- **Patterns occur at any time:** green-up looks alike every year (translation in time)
- **Long-range dependencies:** harvest depends on when the season started
- **Variable length:** sentences, trajectories, time series

<div class="mt-3 rounded-lg bg-gray-100 px-3 py-2 text-center">

Again an architecture that suits the data: **share weights over time** and carry information forward.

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

## BasicMotions: 6 sensor channels over 10 seconds, four activities.

::left::

<div class="text-[.72rem]">

**Data:** four students performed four activities while wearing a smart watch.

- **Sensors:** 3D accelerometer + 3D gyroscope → **6 channels**
- **Sampling:** every 0.1 s for 10 s → **100 time steps**
- **Classes:** walking, standing (resting), running, badminton
- **Size:** 80 recordings (40 for training, 40 for testing)

Each recording is a sequence of 100 vectors with 6 values: $\mathbf x_1, \dots, \mathbf x_{100} \in \mathbb R^6$.

Pick an activity: running and walking are periodic, standing is flat, badminton is irregular with bursts.

<div class="mt-3 text-[.6rem] text-gray-500">
Data: BasicMotions, UEA multivariate time series archive (Bagnall et al., 2018),
<a href="https://www.timeseriesclassification.com/description.php?Dataset=BasicMotions" target="_blank">timeseriesclassification.com</a>
</div>

</div>

::right::

<BasicMotionsData />

<!--
A real, small sequence dataset for the next two slides (1D CNN and RNN).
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

## The same layer and weights are reused at every time step, even for longer sequences.

<LinearToRnn class="mt-3" />

<div class="mt-1 mx-auto w-fit rounded-lg bg-[#e8f0f8] px-4 py-1 text-[.8rem] text-[#00457c]">
<strong>Shared weights:</strong> more time steps repeat the computation without adding parameters.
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

## A hidden state carries information through time, with the same weights at every step.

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

## Change the recurrent eigenvalue magnitude to see gradients shrink or grow through time.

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

## LSTM and GRU gates learn when to keep or update information across time.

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

## Each step updates a hidden state and a cell state; the final state compresses the sequence.

<LstmAttentionBridge mode="memory" class="mt-1" />

<!--
The six LSTM boxes are repeated uses of one set of learned weights. At every time step, the cell receives x_t and the previous hidden and cell states, then produces h_t and c_t. The upper orange link carries each four-element cell-state vector c_t to the next step. The separate lower orange path branches from the hidden-state output vector and bends into the next LSTM cell as h_t. The right card draws the final c_6 as a horizontal four-element vector and h_6 as a vertical three-element vector, following the supplied SVG's orientation.
This slide adapts the user's lstm_memory.svg into the lecture's component style. The source asks the key question: the final state summarizes the sequence, but recovering a particular early detail from that compact state can be difficult. An LSTM helps carry information across time; it does not provide direct access to every earlier state from the final state alone.
-->

---
section: architectures
---

# Attention lets the LSTM look back

## The final cell state queries all stored hidden states to retrieve useful earlier information.

<LstmAttentionBridge mode="attention" class="mt-1" />

<!--
First show the same six-step LSTM. Click once to reveal six weighted paths from the stored hidden states to the retrieved context vector, matching the supplied SVG's visual structure. The differing red arrow widths illustrate attention weights; they are not calculated from sample data. In this teaching example, c_6 and h_i both have three elements, so the final cell state can be used directly as the query q = c_6^T. K = [h_1 ... h_6] has shape 3 × 6. The product qK gives six logits; alpha = softmax(qK) gives six attention weights. The same hidden states serve as values: V = K^T has one hidden state per row, so z = alpha V = sum_i alpha_i h_i, with h_i treated as row vectors in this equation. This is a weighted retrieval of earlier hidden states.
General attention layers usually add learned query, key and value projections (e.g. q = c_6^T W_q), which also allow states of different sizes. Attention provides a direct read path to earlier stored states, which can help with long-range dependencies; it does not guarantee that information lost before being written into those states can be recovered.
This slide adapts the user's lstm_attention (1).svg into a click-reveal Vue component. It derives the query directly from the last cell state to match the supplied reference.
-->

---
section: architectures
routeAlias: convlstm-clouds
---

# Example: A Convolutional LSTM Learns to Ignore Clouds

<ConvLstmCloudActivations />

<div v-click="4" class="mt-1 text-[.85rem] text-[#00457c]">
The <strong>input gate i</strong> closes on cloudy pixels (t<sub>13</sub>, t<sub>26</sub>, t<sub>31</sub>, t<sub>33</sub>), so clouds do not overwrite the cell state c. Learned from crop-type labels only: <strong>no cloud labels</strong>.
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
Place this slide after the LSTM/GRU cell slide.
-->

---
section: architectures
routeAlias: bahdanau-bleu
---

# Attention Keeps Long Sentences Translatable

<BleuSentenceLength />

<div v-click="2" class="mt-1 text-[.85rem] text-[#00457c]">
Without attention, the whole sentence must pass through <strong>one fixed-size vector</strong>, and quality drops for long sentences. With attention, the decoder <strong>looks back at all encoder states</strong>.
</div>

<div class="mt-1 text-[0.6rem] text-gray-500">
Bahdanau, Cho &amp; Bengio (2015): Neural Machine Translation by Jointly Learning to Align and Translate. ICLR. <a href="https://arxiv.org/abs/1409.0473" rel="noopener noreferrer">arXiv:1409.0473</a>, Fig. 2 (redrawn from the paper's data)
</div>

<!--
English-to-French translation; BLEU on the test set grouped by sentence length.
RNNenc: encoder-decoder (Cho et al. 2014) that compresses the source sentence into one fixed-length vector.
RNNsearch: the same encoder-decoder with attention ("soft alignment") over all encoder hidden states.
-30 / -50: trained on sentences of up to 30 / 50 words.
Start: both RNNenc models degrade with sentence length, even below the training length. Click 1: RNNsearch-50 stays at about 26-27 BLEU up to 60 words; RNNsearch-30 still drops beyond its training length, but later.
Click 2: the bottleneck is the fixed-size vector, not the RNN itself. Attention lets the decoder look back. Next step: drop the recurrence entirely (Vaswani et al. 2017).
Place this slide after "Attention lets the LSTM look back".
-->

---
section: architectures
routeAlias: s1-4
---

# From CNNs to Vision Transformers

<VitFromCnns />

---
section: architectures
---

# One convolution sees only a local „field of view“

<VitReceptiveField />

---
section: architectures
---

# Attention allows contextual information in one layer

<VitAttentionContext />

---
section: architectures
---

# Vision Transformer Models (ViT) - 2020

<VitModel />

---
section: architectures
---

# Transformer Attention – Keys Queries Values

<VitKeysQueriesValues />

---
section: architectures
---

# Transformers – Attention Scores

<VitAttentionScores />

---
section: architectures
---

# Transformers – Attention Calculation

<VitAttentionCalculation />

---
section: architectures
---

# Transformers – Self-Attention Module

<VitSelfAttention />

---
section: architectures
---

# Transformers – Multi-head Self-Attention MHSA

<VitMultiHead />

---
section: architectures
---

# Transformers – Layers of MHSA & Feed Forward MLPs

<VitTransformerBlock />

---
section: architectures
routeAlias: s1-5
---

# Transformers – Full architecture

<TransformerFull />

---
section: architectures
routeAlias: s1-6
---

# Vision Transformers (ViTs)

<!--
1.6 placeholder. Intended content: Language tokens to image tokens · patch embeddings · spatial positional information · tokens for other modalities.
Insert content slides after this one with `section: architectures`.
-->

---
section: architectures
routeAlias: takeaway-1
---

# Takeaway: Architectures

<!--
Block 1 takeaway placeholder.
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

## Data is abundant, labels are scarce: learning is limited by our ability to annotate.

<div class="grid grid-cols-2 gap-6 mt-6 text-[.95rem]">
<div class="p-4 rounded-lg border border-slate-200 bg-slate-50">

**Data: cheap**

- Sentinel-2 images the land surface every few days
- Another satellite image costs (almost) nothing
- Petabytes of unlabeled imagery

</div>
<div class="p-4 rounded-lg border border-[#b0413e]/40 bg-[#f8e5e4]/50">

**Labels: expensive**

- Land-cover maps, crop-type annotations, biodiversity observations
- Need experts, field campaigns or crowd work
- Task-specific: a new task needs new labels

</div>
</div>

<div class="mt-6 border-2 border-dashed border-slate-300 rounded-lg p-3 text-sm text-slate-500">

**Scaffold – visual idea:** progressively remove the label from the training diagram of the previous slide (or a bar: amount of imagery vs. labeled samples).

</div>

<!--
Particularly relevant in Earth observation: acquiring another satellite image is relatively easy compared with acquiring a reliable land-cover map, crop-type annotation or biodiversity observation.
-->

---
section: self-supervised-learning
routeAlias: s2-3
---

# ImageNet: The effort behind the labels

## Millions of images, thousands of categories, verified by humans.

<div class="grid grid-cols-[1.2fr_1fr] gap-6 mt-4 text-[.95rem]">
<div>

- **2009:** 3.2 M images in 5,247 categories, every image **verified by humans** on Amazon Mechanical Turk
- Later grown to ~14 M images; ILSVRC subset: 1.28 M images, 1,000 classes
- **2012:** AlexNet wins ILSVRC – supervised pre-training on ImageNet becomes the default for a decade
- Could we repeat this for every sensor, region and task in Earth observation?

</div>
<div class="border-2 border-dashed border-slate-300 rounded-lg p-4 text-sm text-slate-500">

**Scaffold – visual idea:** grid of ImageNet example images with their labels; timeline 2009 → 2012.

</div>
</div>

<!--
Reference: Deng, J., Dong, W., Socher, R., Li, L.-J., Li, K. & Fei-Fei, L. (2009). ImageNet: A large-scale hierarchical image database. CVPR. (3.2 M images, 5,247 synsets in the CVPR 2009 paper.)
The success of deep learning was built on an enormous labelling effort that is hard to repeat for every domain.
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
routeAlias: s2-7
---

# From PCA to nonlinear autoencoders

## A linear autoencoder recovers the PCA subspace; nonlinearity allows curved manifolds.

<div class="mt-6 border-2 border-dashed border-slate-300 rounded-lg p-4 text-sm text-slate-500">

**Scaffold – planned content**

- A linear undercomplete autoencoder with squared reconstruction loss recovers the principal subspace of the data
- Nonlinear (deep) encoder/decoder → can follow curved data manifolds
- Link back to the PCA lecture (Lecture 3)
- Visual: 2-D point cloud on a curve – PCA projection line vs. nonlinear AE reconstruction

</div>

<!--
Reference: Baldi, P. & Hornik, K. (1989). Neural networks and principal component analysis. Neural Networks.
Limitation to set up the next slide: plain reconstruction can learn low-level detail rather than semantics.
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

## Mask ~15 % of the tokens and predict them from both sides of the context.

<div class="mt-8 text-center text-[1.5rem]">
The farmer harvested the <span class="px-3 py-1 rounded bg-[#00457c] text-white font-mono">[MASK]</span> in autumn.
</div>

<div class="mt-8 grid grid-cols-[1fr_1fr] gap-6 text-[.95rem]">
<div>

- To predict a useful token, the model must learn something about **language and the world**
- Transformer encoder (Part 1) with bidirectional context
- Related: next-token prediction (GPT, Lecture 5)

</div>
<div class="border-2 border-dashed border-slate-300 rounded-lg p-3 text-sm text-slate-500">

**Scaffold – visual idea:** the same principle for a missing image patch and a missing observation in a Sentinel-2 time series (reuse the NDVI curve from "Structure in Data: Sequences").

</div>
</div>

<!--
Reference: Devlin, J. et al. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL.
-->

---
section: self-supervised-learning
routeAlias: s2-10
---

# Masked image modeling and MAE

## Mask 75 % of the image patches; a ViT encoder sees only the rest, a light decoder fills in.

<div class="mt-6 border-2 border-dashed border-slate-300 rounded-lg p-4 text-sm text-slate-500">

**Scaffold – planned content**

- Patchify (as in ViT) → randomly mask most patches → encode visible patches → decode all → loss on masked patches
- Images are highly redundant: a high masking ratio is needed to make the task hard
- Encoder only processes ~25 % of the patches → efficient pre-training
- SatMAE: masking across space, time and spectral bands
- Visual: MAE pipeline; original / masked / reconstructed (e.g. on an aerial image of Bonn)

</div>

<!--
Reference: He, K. et al. (2022). Masked autoencoders are scalable vision learners. CVPR.
Forward link to Part 3: SatMAE adapts MAE to multispectral and temporal satellite data.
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

<div class="mt-6 border-2 border-dashed border-slate-300 rounded-lg p-4 text-sm text-slate-500">

**Scaffold – planned content**

- InfoNCE: $\mathcal L = -\log \dfrac{\exp(\mathrm{sim}(\mathbf z, \mathbf z^+)/\tau)}{\sum_{k} \exp(\mathrm{sim}(\mathbf z, \mathbf z_k)/\tau)}$
- Reads as classification: "which of these $K$ samples is my positive?"
- Temperature $\tau$ controls how strongly hard negatives are weighted
- Visual: one anchor, one positive, many negatives; softmax bar chart

</div>

<!--
Reference: van den Oord, A. et al. (2018). Representation learning with contrastive predictive coding. arXiv:1807.03748.
InfoNCE is cross-entropy over the batch.
-->

---
section: self-supervised-learning
routeAlias: s2-14
---

# SimCLR and data augmentation

## Two random augmentations of the same image are a positive pair; the rest of the batch are negatives.

<div class="mt-6 border-2 border-dashed border-slate-300 rounded-lg p-4 text-sm text-slate-500">

**Scaffold – planned content**

- Augment twice (crop, colour jitter, blur, …) → shared encoder → projection head → InfoNCE
- Augmentations define the invariances the model learns – a design choice, i.e. an inductive bias
- Large batches = many negatives
- Visual: SimCLR diagram; augmentation gallery on a satellite tile (which augmentations make sense for EO?)

</div>

<!--
Reference: Chen, T. et al. (2020). A simple framework for contrastive learning of visual representations. ICML.
Geospatial variant: SeCo (Mañas et al., 2021) uses the same location at different seasons as positives.
-->

---
section: self-supervised-learning
routeAlias: s2-15
---

# MoCo and momentum encoders

## Keep a queue of past embeddings as negatives, encoded by a slowly moving copy of the network.

<div class="mt-6 border-2 border-dashed border-slate-300 rounded-lg p-4 text-sm text-slate-500">

**Scaffold – planned content**

- Problem: many negatives need huge batches
- Solution: queue of keys from previous batches
- Momentum update keeps the keys consistent: $\theta_k \leftarrow m\,\theta_k + (1-m)\,\theta_q$, $m \approx 0.999$
- Visual: query encoder, momentum key encoder, FIFO queue

</div>

<!--
Treat MoCo as a historical stepping stone – no need to understand it mathematically in detail.
Reference: He, K. et al. (2020). Momentum contrast for unsupervised visual representation learning. CVPR.
The momentum (EMA) encoder reappears as the teacher in DINO.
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

<div class="grid grid-cols-[1.2fr_1fr] gap-6 mt-4 text-[.95rem]">
<div>

- The architecture already encodes assumptions: **locality, spatial hierarchy, shared patterns** (Part 1)
- Features of an untrained network cluster better than chance
- Can we take this initially weak structure and **progressively amplify** it through learning?

</div>
<div class="border-2 border-dashed border-slate-300 rounded-lg p-4 text-sm text-slate-500">

**Scaffold – visual idea:** t-SNE / k-NN of features from the *untrained* tiny MNIST CNN of Part 1, coloured by digit.

</div>
</div>

<!--
Potentially the most intellectually interesting family: it connects back to the inductive biases of the first half.
Evidence: DeepCluster (Caron et al., 2018) reports a linear classifier on a random AlexNet far above chance on ImageNet. Related: Deep Image Prior (Ulyanov et al., 2018).
TODO: run the random-CNN clustering experiment on MNIST to get a concrete number.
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

<div class="mt-6 border-2 border-dashed border-slate-300 rounded-lg p-4 text-sm text-slate-500">

**Scaffold – planned content**

- Joint objective for the network and the label assignment, with an equipartition constraint
- Solved efficiently with the Sinkhorn–Knopp algorithm
- Prevents the degenerate "everything in one cluster" solution of DeepCluster
- Visual: assignment matrix samples × clusters, before / after Sinkhorn balancing

</div>

<!--
Treat SeLa (and SwAV) as historical stepping stones rather than methods students must understand mathematically.
Reference: Asano, Y. M., Rupprecht, C. & Vedaldi, A. (2020). Self-labelling via simultaneous clustering and representation learning. ICLR.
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

<div class="mt-6 border-2 border-dashed border-slate-300 rounded-lg p-4 text-sm text-slate-500">

**Scaffold – planned content**

- The famous DINO visualisations: self-attention of the [CLS] token outlines object boundaries – never trained to segment
- k-NN classification on frozen features works well
- Visual: DINO attention maps (natural image + aerial image); PCA of DINOv2 patch features as RGB on a Bonn aerial image (e.g. Poppelsdorf)

</div>

<!--
Climax of the Discover family. Ties back to the ViT attention slides of Part 1.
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

<div class="mt-4 text-[.95rem]">

| Strategy | What is trained? |
|---|---|
| Training from scratch | The entire randomly initialised model |
| Linear probing | Only a linear prediction head on frozen features |
| Fine-tuning | Some or all pre-trained parameters |
| Few-shot learning | Adaptation or inference with very few examples |
| Zero-shot inference | No task-specific training examples (e.g. CLIP prompts) |

</div>

<div class="mt-4 border-2 border-dashed border-slate-300 rounded-lg p-3 text-sm text-slate-500">

**Scaffold – visual idea:** encoder blocks shown frozen (lock) vs. trainable for each strategy.

</div>

<!--
Linear probing (and k-NN) is the standard evaluation protocol for SSL methods: how linearly separable is the representation already? Fine-tuning is the standard deployment choice.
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

<div class="text-[.9rem] mt-4">

- The gap is largest when labels are scarce – exactly the Earth-observation setting
- **DINOv2:** frozen features with simple linear heads already perform well on many tasks

<div class="mt-4 text-[.78rem] text-slate-500">Conceptual illustration of label efficiency, not experimental results.</div>

</div>

<!--
The most important plot of the section.
TODO: replace or complement with real numbers – e.g. SimCLR semi-supervised results on 1 % / 10 % ImageNet labels, or an EO benchmark (EuroSAT / BigEarthNet with few labels).
Possible demo: tiny MNIST CNN trained with 1 %, 10 %, 100 % labels, scratch vs. pre-trained.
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
- Ingredients: architecture (Part 1) + self-supervised objective (Part 2) + large, diverse data (Part 3)
- Examples: BERT / GPT (language), CLIP, MAE, DINOv2 (vision)

</div>
<div class="p-3 rounded-lg bg-slate-50 border border-slate-200 text-[.85rem]">

**Segment Anything (SAM)** shows the paradigm spectacularly – but it is *not* purely self-supervised: it was trained on over one billion masks collected with a model-assisted data engine. The relevant point is its generalisation without task-specific training.

</div>
</div>

<!--
References: Bommasani, R. et al. (2021). On the opportunities and risks of foundation models. arXiv:2108.07258. · Kirillov, A. et al. (2023). Segment Anything. ICCV.
Bridge to Part 3: geospatial foundation models.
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
layout: bonn-section
sectionColor: "#00457c"
section: foundation-models
sectionTitle: 3 Foundation Models
routeAlias: part-3
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 3</span>Geospatial Foundation Models

<div class="self-center px-16 text-[1.15rem] leading-snug italic text-[#00457c]">How can we learn reusable representations from large-scale, multimodal geospatial data?</div>

<!--
Block III: brings architectures (Block I) and objectives (Block II) together with large-scale, multimodal geospatial data.
Focus on the models: architecture choices, pretraining strategies, data modalities, learning objectives.
Scope: Earth embeddings and location encoders belong to Lecture 7, not here.
-->

---
section: foundation-models
routeAlias: s3-1
---

# From Task-Specific Models to Foundation Models

<!--
3.1 placeholder. Intended content: Task-specific supervised learning · large-scale pretraining · general-purpose representations · reuse across downstream tasks.
Insert content slides after this one with `section: foundation-models`.
-->

---
section: foundation-models
routeAlias: s3-2
---

# Self-Supervised Learning on Geospatial Data

<!--
3.2 placeholder. Intended content: Abundant observations, scarce labels · spatial, temporal and spectral structure · multiple sensors, same location · constructing learning signals.
Insert content slides after this one with `section: foundation-models`.
-->

---
section: foundation-models
routeAlias: s3-3
---

# SatMAE

<!--
3.3 placeholder. Intended content: Masked autoencoding for satellite imagery · multispectral and temporal observations · adapting vision foundation models to remote sensing.
Insert content slides after this one with `section: foundation-models`.
-->

---
section: foundation-models
routeAlias: s3-4
---

# CROMA

<!--
3.4 placeholder. Intended content: Optical and radar imagery · multimodal contrastive learning · masked reconstruction · combining objectives.
Insert content slides after this one with `section: foundation-models`.
-->

---
section: foundation-models
routeAlias: s3-5
---

# MMEarth

<!--
3.5 placeholder. Intended content: Multimodal geospatial pretraining · predicting complementary modalities · multimodal reconstruction · convolutional alternative to transformers.
Insert content slides after this one with `section: foundation-models`.
-->

---
section: foundation-models
routeAlias: s3-6
---

# DOFA

<!--
3.6 placeholder. Intended content: Different EO sensors · different bands and wavelengths · sensor-flexible architecture · wavelength-conditioned components.
Insert content slides after this one with `section: foundation-models`.
-->

---
section: foundation-models
routeAlias: s3-7
---

# Geospatial Multimodal Learning

<!--
3.7 placeholder. Intended content: Many observations of one geographic reality · optical, radar, elevation, environmental variables · spatial, temporal, spectral relations · fusion and alignment · comparing approaches.
Insert content slides after this one with `section: foundation-models`.
-->

---
section: foundation-models
routeAlias: s3-8
---

# Using Pretrained Foundation Models

<!--
3.8 placeholder. Intended content: Frozen encoders · feature extraction · linear probing · fine-tuning · transfer learning · downstream applications.
Insert content slides after this one with `section: foundation-models`.
-->

---
section: foundation-models
routeAlias: takeaway-3
---

# Takeaway: Geospatial Foundation Models

<!--
Block 3 takeaway placeholder.
-->

---
section: closing
sectionTitle: Closing
---

# Summary

<!--
Summary placeholder: architecture, learning objective, and training data/modalities, and how geospatial foundation models combine them into reusable representations.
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
