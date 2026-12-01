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
---

# Learning outcomes

<LearningOutcome id="convolutions">
<strong>Explain</strong> how CNNs exploit spatial structure and why residual connections enable depth.
</LearningOutcome>

<LearningOutcome id="reconstruction-masked-prediction">
<strong>Explain</strong> how autoencoders and masked models learn by reconstructing missing data.
</LearningOutcome>

<LearningOutcome id="recurrence">
<strong>Explain</strong> how RNNs and LSTMs carry memory through sequences such as time series.
</LearningOutcome>

<LearningOutcome id="contrastive-learning">
<strong>Explain</strong> how contrastive learning builds embeddings from positive and negative pairs.
</LearningOutcome>

<LearningOutcome id="self-attention-transformers">
<strong>Explain</strong> self-attention and how transformers process any input as tokens.
</LearningOutcome>

<LearningOutcome id="clustering-self-distillation">
<strong>Explain</strong> how clustering and self-distillation discover structure without labels.
</LearningOutcome>

<!--
One outcome per section. Left column = Part 1 (Convolutions, Recurrence, Attention), right column = Part 2 (Reconstruct, Relate, Discover) – the grid fills row by row, so the order in the source alternates.
Students rate their understanding now and again at the end of the lecture.
-->

---
layout: bonn-two-cols-header
section: opening
---

# Recap: Inductive Biases and Generalization

## Last week: inductive bias is central to learning and generalization.

::left::

<div class="text-[.82rem]">

**From lecture 5**

- Many models fit the training data equally well.
- **Inductive biases** decide which one training selects.
- Sources: **architecture**, regularization, optimization, data.

</div>

::right::

<div class="text-[.82rem]">

**Today: the structure in data we can exploit**

- **Part 1 – Architectures:** build the structure into the network – images, sequences, tokens.
- **Part 2 – Self-supervised learning:** learn the structure from unlabelled data.

</div>

<div class="mt-6 p-3 rounded-lg bg-slate-50 border border-slate-200 text-[.9rem] text-center">

Exploiting the structure in data is the inductive bias that makes learning work.

</div>

<!--
Bridge from lecture 5 (learning and generalization) to today. Lecture 5: with enough parameters, many functions fit the training data perfectly; which one we get, and whether it generalizes, depends on the inductive biases (architecture, parameterization, optimization, regularization, data / augmentation). Takeaway: inductive bias is central to learning and generalization.
Today is about all the structure in data that we can exploit: Part 1 builds it into the architecture (convolutions for images, recurrence for sequences, attention for tokens); Part 2 lets the model learn it from unlabelled data (reconstruct, relate, discover).
Preview of the demos: an MLP trained without shift augmentation drops from 98 % to 47 % accuracy when digits are shifted by 4 px; a tiny CNN (1,340 parameters vs ~100 k) keeps ~94 %. Alternative inductive bias via data: shift augmentation (Strategy 2 in lecture 5) teaches the same invariance with more data instead of architecture.
-->

---
section: opening
---

# Today: Two Parts

## The structure in data – built into the architecture, or learned from the data itself.

<div class="grid grid-cols-2 gap-6 mt-4">
<div class="p-4 rounded-lg" style="background: #00457c0d; border: 1.5px solid #00457c44">
<Link :to="5" class="!border-0 no-underline text-current"><div class="flex items-center gap-3"><div class="w-8 h-8 rounded-full text-white flex items-center justify-center font-bold" style="background: #00457c">1</div><div class="font-semibold text-[1.1rem]" style="color: #00457c">Architectures</div></div></Link>
<div class="text-sm italic mt-2 opacity-80">How can networks exploit the structure of data?</div>
<div class="grid grid-cols-1 gap-2 mt-3">
<Link :to="7" class="!border-0 no-underline text-current"><div class="px-3 py-2 rounded-md bg-white border hover:bg-slate-50" style="border-color: #00457c55"><div class="font-semibold text-[.9rem]" style="color: #00457c">Convolutions</div><div class="text-[.72rem] opacity-75">images</div></div></Link>
<Link :to="18" class="!border-0 no-underline text-current"><div class="px-3 py-2 rounded-md bg-white border hover:bg-slate-50" style="border-color: #00457c55"><div class="font-semibold text-[.9rem]" style="color: #00457c">Recurrence</div><div class="text-[.72rem] opacity-75">sequences</div></div></Link>
<Link :to="28" class="!border-0 no-underline text-current"><div class="px-3 py-2 rounded-md bg-white border hover:bg-slate-50" style="border-color: #00457c55"><div class="font-semibold text-[.9rem]" style="color: #00457c">Attention</div><div class="text-[.72rem] opacity-75">tokens</div></div></Link>
</div>
</div>
<div class="p-4 rounded-lg" style="background: #2e7d4f0d; border: 1.5px solid #2e7d4f44">
<Link :to="41" class="!border-0 no-underline text-current"><div class="flex items-center gap-3"><div class="w-8 h-8 rounded-full text-white flex items-center justify-center font-bold" style="background: #2e7d4f">2</div><div class="font-semibold text-[1.1rem]" style="color: #2e7d4f">Self-Supervised Learning</div></div></Link>
<div class="text-sm italic mt-2 opacity-80">How can we learn from the data itself?</div>
<div class="grid grid-cols-2 gap-2 mt-3">
<Link :to="41" class="!border-0 no-underline text-current"><div class="px-3 py-2 rounded-md bg-white border hover:bg-slate-50" style="border-color: #2e7d4f55"><div class="font-semibold text-[.9rem]" style="color: #2e7d4f">Why Self-Supervision?</div><div class="text-[.72rem] opacity-75">labels are scarce</div></div></Link>
<Link :to="47" class="!border-0 no-underline text-current"><div class="px-3 py-2 rounded-md bg-white border hover:bg-slate-50" style="border-color: #2e7d4f55"><div class="font-semibold text-[.9rem]" style="color: #2e7d4f">Reconstruct</div><div class="text-[.72rem] opacity-75">predict what is missing</div></div></Link>
<Link :to="55" class="!border-0 no-underline text-current"><div class="px-3 py-2 rounded-md bg-white border hover:bg-slate-50" style="border-color: #2e7d4f55"><div class="font-semibold text-[.9rem]" style="color: #2e7d4f">Relate</div><div class="text-[.72rem] opacity-75">compare samples</div></div></Link>
<Link :to="69" class="!border-0 no-underline text-current"><div class="px-3 py-2 rounded-md bg-white border hover:bg-slate-50" style="border-color: #2e7d4f55"><div class="font-semibold text-[.9rem]" style="color: #2e7d4f">Discover</div><div class="text-[.72rem] opacity-75">bootstrap structure</div></div></Link>
</div>
</div>
</div>

<!--
Two dimensions of model design: the architecture (Part 1) and the learning objective (Part 2) – the same colours as the navigation bar. Closing: pre-trained and foundation models.
All boxes are links (by slide number): Part 1 = 5, Convolutions 7, Recurrence 18, Attention 28; Part 2 = 41, Reconstruct 47, Relate 55, Discover 69 – update them when slides are inserted before them.
-->

---
layout: bonn-section
sectionColor: "#00457c"
section: opening
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 1</span>Deep Neural Network Architectures

<div class="self-center px-16 text-[1.15rem] leading-snug italic text-[#00457c]">How can networks exploit the structure of data?</div>

<!--
Block I: architectures. Dimension of model design: how do we process and represent structured data?
Takeaway: transformers are general-purpose architectures for processing tokens (words, image patches, temporal observations, ...).
-->

---
layout: bonn-two-cols-header
section: opening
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
layout: bonn-section
sectionColor: "#00457c"
section: convolutions
sectionTitle: Convolutions
navColor: "#00457c"
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 1 · Architectures</span>Convolutions

<div class="self-center px-16 text-[1.15rem] leading-snug italic" style="color: #00457c">Images: local patterns, shared weights, pooling – from LeNet-5 to ResNet</div>

---
layout: bonn-two-cols-header
section: convolutions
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
section: convolutions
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
section: convolutions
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
section: convolutions
---

# Convolution: a kernel slides over the image

## Multiply and sum – the same weights everywhere.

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
section: convolutions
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
section: convolutions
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
section: convolutions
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
section: convolutions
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
section: convolutions
---

# LeNet-5 (1998)

## The first successful CNN: conv → pool → conv → pool → dense.

<img src="./assets/architectures/lenet/lenet5-d2l.svg" class="w-full mt-4" alt="LeNet-5: 28×28 input image, convolution to 6 feature maps of 28×28, pooling to 14×14, convolution to 16 maps of 10×10, pooling to 5×5, dense layers with 120, 84 and 10 units" />

<div class="mt-2 text-[.85rem]">

Read bank cheques in the 1990s · ~60 k parameters · the building blocks of our MNIST demo, just larger

</div>

<div class="mt-1 text-[0.6rem] text-gray-500">LeCun, Bottou, Bengio &amp; Haffner (1998), Gradient-Based Learning Applied to Document Recognition, Proc. IEEE · figure: Zhang et al., Dive into Deep Learning, CC BY-SA 4.0</div>

<!--
LeNet-5 (LeCun et al., 1998): C1 convolution (6 kernels 5 × 5, padding → 6 maps of 28 × 28), S2 pooling (→ 14 × 14), C3 convolution (16 kernels 5 × 5 → 10 × 10), S4 pooling (→ 5 × 5), then dense layers F5 (120), F6 (84) and the 10 outputs. The figure shows the common modern variant (the original used 32 × 32 inputs, sigmoid-like activations and average pooling).
Historical context: deployed for reading cheques in the US in the late 1990s; the architecture pattern conv–pool–conv–pool–dense stayed the template until AlexNet (2012) scaled it up with GPUs, ReLU and much more data.
Figure licence: CC BY-SA 4.0, Zhang, A., Lipton, Z. C., Li, M. & Smola, A. J., Dive into Deep Learning, github.com/d2l-ai/d2l-en (Wikimedia Commons: LeNet-5_architecture.svg).
-->

---
section: convolutions
---

# Residual Connections

## Shortcuts make very deep networks trainable → more complex representations.

<div class="grid grid-cols-[0.75fr_2fr] gap-6 mt-1 items-center">
<ResidualBlock />
<div>
<div class="grid grid-cols-2 gap-3 items-end">
<div class="text-center"><img src="./assets/architectures/resnet/loss-surface-noshort.png" class="w-full max-h-[190px] object-contain mx-auto" alt="Loss surface of ResNet-56 without skip connections: chaotic, with many sharp peaks and valleys" /><div class="text-[.75rem] mt-1"><b>without</b> skip connections</div></div>
<div class="text-center"><img src="./assets/architectures/resnet/loss-surface-short.png" class="w-full max-h-[190px] object-contain mx-auto" alt="Loss surface of ResNet-56 with skip connections: smooth and convex-looking around the minimum" /><div class="text-[.75rem] mt-1"><b>with</b> skip connections</div></div>
</div>
<div class="text-[.8rem] mt-3">

- Same 56-layer network: shortcuts turn a chaotic loss surface into a smooth bowl
- Gradients flow through the shortcuts → 50, 101, 152+ layers (ResNet, 2016)

</div>
</div>
</div>

<div class="mt-1 text-[0.6rem] text-gray-500">He et al. (2016), Deep Residual Learning for Image Recognition, CVPR · loss surfaces: Li et al. (2018), Visualizing the Loss Landscape of Neural Nets, NeurIPS, Fig. 1</div>

<!--
Core idea (He et al., 2016): instead of learning a mapping H(x) directly, each block learns the residual F(x) = H(x) − x and outputs F(x) + x. If a layer is not needed, F(x) = 0 is easy to learn, so adding layers cannot make the network worse – before ResNet, plain networks with more than ~20 layers had a HIGHER training error than shallower ones (degradation problem).
Deeper networks = more stacked non-linear transformations and larger receptive fields → more complex, more abstract representations (ResNet-152 won ImageNet 2015). Residual connections are in every modern architecture, including the Transformer encoder block we saw (Add & Norm).
Figure (Li et al., 2018, Fig. 1): 2-D visualisation of the loss around the trained ResNet-56 along two random, filter-normalised directions, without (left) and with (right) skip connections; vertical axis logarithmic. Without shortcuts the landscape is highly non-convex and chaotic – gradient descent gets stuck; with shortcuts it is smooth and nearly convex around the minimum. Image licence: arXiv non-exclusive licence – used as a cited quotation for teaching.
-->

---
layout: bonn-section
sectionColor: "#00457c"
section: recurrence
sectionTitle: Recurrence
navColor: "#00457c"
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 1 · Architectures</span>Recurrence

<div class="self-center px-16 text-[1.15rem] leading-snug italic" style="color: #00457c">Sequences: a hidden state carries memory through time – RNN, LSTM, ConvLSTM</div>

---
layout: bonn-two-cols-header
section: recurrence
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

Needed: **shared weights over time** and memory.

</div>

</div>

<!--
Bridge from CNNs (2-D spatial structure) to sequence models (1-D order).
The series is synthetic (an idealised crop-field NDVI: bare soil → green-up → peak → senescence → harvest, two seasons, 5-day steps, a little noise).
Hover: 8 consecutive values; neighbouring steps differ only a little. Shuffle: the same values in a fixed random order; season and trend are gone, just as the shuffled image lost its structure.
Inductive biases for sequences: weight sharing over time (the same operation at every time step → equivariance in time; 1-D convolutions do exactly this), a state that carries information forward (RNNs, next slide), and handling variable lengths. Long-range dependencies motivate attention later.
-->

---
layout: bonn-two-cols-header
section: recurrence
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
section: recurrence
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
section: recurrence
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
section: recurrence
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
section: recurrence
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
section: recurrence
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
section: recurrence
---

# LSTMs carry memory through time

## The final state compresses the whole sequence.

<LstmAttentionBridge mode="memory" class="mt-1" />

<!--
The six LSTM boxes are repeated uses of one set of learned weights. At every time step, the cell receives x_t and the previous hidden and cell states, then produces h_t and c_t. The upper orange link carries each four-element cell-state vector c_t to the next step. The separate lower orange path branches from the hidden-state output vector and bends into the next LSTM cell as h_t. The right card draws the final c_6 as a horizontal four-element vector and h_6 as a vertical three-element vector, following the supplied SVG's orientation.
This slide adapts the user's lstm_memory.svg into the lecture's component style. The source asks the key question: the final state summarizes the sequence, but recovering a particular early detail from that compact state can be difficult. An LSTM helps carry information across time; it does not provide direct access to every earlier state from the final state alone.
-->

---
section: recurrence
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
layout: bonn-section
sectionColor: "#00457c"
section: attention
sectionTitle: Attention
navColor: "#00457c"
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 1 · Architectures</span>Attention

<div class="self-center px-16 text-[1.15rem] leading-snug italic" style="color: #00457c">Every element looks at every other – from attention in RNNs to Transformers</div>

---
section: attention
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
section: attention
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
clicks: 5
section: attention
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
clicks: 5
section: attention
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
clicks: 3
section: attention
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
clicks: 3
section: attention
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
clicks: 0
section: attention
---

# Self-Attention for Satellite Time Series

## Each attention head learns which acquisition dates to look at.

<img src="./assets/architectures/self-attention-sits.gif" class="w-full max-h-[222px] object-contain mt-1" alt="Raw optical satellite time series (top) and the attention weights of three self-attention heads (bottom, one head per frame): each head focuses on a few dates and largely ignores bright, cloudy observations" />

<div class="mt-2 grid grid-cols-3 gap-4 text-[.74rem] text-[#00457c] leading-snug">
<div><strong>Top:</strong> one field, one line per band</div>
<div><strong>Bottom:</strong> attention of one head (one head per frame)</div>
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
clicks: 4
section: attention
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
clicks: 3
section: attention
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
clicks: 2
section: attention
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
clicks: 2
section: attention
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
section: attention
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
sectionColor: "#2e7d4f"
section: ssl-motivation
sectionTitle: Why Self-Supervision?
navColor: "#2e7d4f"
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 2</span>Supervised and Self-Supervised Learning

<div class="self-center px-16 text-[1.15rem] leading-snug italic text-[#2e7d4f]">How can we learn from the data itself?</div>

<!--
Block II: learning objectives, separate from architecture. A CNN or transformer can be trained supervised, by reconstruction, contrastively or by self-distillation.
Structure (28 slides, ~40–45 min): motivation (1–5) · Reconstruct (6–10) · Relate (11–16) · Discover (17–23) · Transfer (24–27) · Summary (28).
Takeaway: the learning signal can be constructed from the data itself – exploiting structure in data. Multimodal learning (CLIP) and foundation models lead into Block III.
-->

---
layout: bonn-two-cols-header
columns: "minmax(0, 1.45fr) minmax(0, 1fr)"
section: ssl-motivation
---

# Recap: How do neural networks learn?

## Prediction, loss, gradient: the label tells the network what to learn.

::left::

<SupervisedLoop />

::right::

<div class="text-[.95rem] leading-relaxed mt-4">

$$\mathcal L = \operatorname{CE}\big(f_\theta(\mathbf x),\, y\big)$$

The label $y$ comes **from a human**.

Hidden representations are only a side effect of fitting $y$.

</div>

<!--
Reuse the familiar training diagram from Lecture 4 and Lab 4 rather than introducing new notation.
Bridge from Part 1: in the first half we changed the architecture while keeping the learning objective fixed. In the second half we change the learning objective, while potentially keeping the architecture fixed.
Part 1: exploit structure in the architecture (inductive biases). Part 2: exploit structure in the objective (supervision signals).
Set up the question: everything here hinges on y. Where does y come from?
-->

---
section: ssl-motivation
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
section: ssl-motivation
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
layout: bonn-two-cols-header
columns: "minmax(0, 1.3fr) minmax(0, 1fr)"
section: ssl-motivation
---

# Can data supervise its own learning?

## Self-supervised learning: construct the training signal from the data itself.

::left::

<SupervisedLoop :label="false" />

::right::

<div class="mt-4 text-[1.15rem] leading-snug italic text-[#00457c]">

We have plenty of data. Why should learning be limited by our ability to label it?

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
section: ssl-motivation
---

# Three families of self-supervised learning

## They differ in where the learning signal comes from, not in architecture.

<div class="mt-3">
<SslOverview />
</div>

<!--
Roadmap of Part 2: three intuitive verbs – Reconstruct, Relate, Discover – are more memorable than a succession of paper names; each is a fundamentally different way of obtaining supervision from data.
The three families are a didactic taxonomy, not a strict scientific classification: modern methods such as DINOv2 combine ideas from several families.
Cards link to the first slide of each family.
-->

---
layout: bonn-section
sectionColor: "#2e7d4f"
section: reconstruct
sectionTitle: Reconstruct
navColor: "#2e7d4f"
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 2 · Self-Supervised Learning</span>Reconstruct

<div class="self-center px-16 text-[1.15rem] leading-snug italic" style="color: #2e7d4f">Predict missing information – autoencoders, BERT, MAE</div>

---
section: reconstruct
---

# Autoencoders: Learning through compression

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
clicks: 2
section: reconstruct
---

# PCA is a linear autoencoder

## Per pixel: 13 Sentinel-2 bands → $k$ components → 13 bands.

<PcaSentinelAutoencoder class="mt-1 max-h-[300px]" />

<div class="text-[.9rem] -mt-1">

Encoder $\mathbf z = W^\top(\mathbf x - \boldsymbol\mu)$, decoder $\hat{\mathbf x} = W\mathbf z + \boldsymbol\mu$: one linear layer each ($W$ = top-$k$ eigenvectors). Correlated bands → few components suffice.

</div>

<!--
Bridge from Lecture 3 (PCA) to autoencoders: the principal component transform (PCT) is the encoder, the inverse PCT the decoder, the principal components are the bottleneck z.
Clicks: k = 2 (93 % explained variance), k = 3 (96 %), k = 6 (99 %). Ask students what is lost at k = 2: fine colour differences (red roofs, water), which carry little variance.
PCA finds W in closed form (eigendecomposition); an autoencoder learns it by gradient descent on the reconstruction loss – and can add nonlinearities (next slide).
-->

---
clicks: 1
section: reconstruct
---

# Autoencoder neural networks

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
With linear activations and squared loss the optimum spans the same subspace as PCA (Baldi & Hornik 1989, Neural networks and principal component analysis); the nonlinearities are what make the autoencoder more expressive.
Per pixel only: spatial context needs convolutional encoders (CNN autoencoders, later MAE).
Click: comparison table PCA vs. neural autoencoder.
-->

---
section: reconstruct
---

# Demo: an autoencoder on MNIST

## A 3-D code organizes the digits without seeing a single label.

<MnistAutoencoderDemo class="mt-1" />

<!--
Live demo, trained in the browser (TensorFlow.js): 3000 MNIST digits, encoder 784 → 256 → 64 → 3, decoder 3 → 64 → 256 → 784, binary cross-entropy, Adam.
Start: random weights – the digits form one mixed blob, reconstructions are grey noise.
Press train: within a few epochs the digits spread out and form clusters by class, although the labels are only used for the colours. Reconstructions sharpen, the loss drops.
Then draw a digit on the left: it is preprocessed like MNIST, encoded (yellow star) and reconstructed. Try ambiguous digits (4 vs 9, 3 vs 5) – they land between the clusters.
"random weights" resets to the same initialisation; drawing also works mid-training.
The 3-D code is the bottleneck itself – no t-SNE in between (it rotates slowly; drag to rotate). Cf. Hinton & Salakhutdinov (2006), Fig. 3. A 2-D code also works but separates the digits less well (5-NN label agreement 74 % vs. 82 % after 40 epochs).
-->

---
layout: bonn-two-cols-header
columns: "minmax(0, 1fr) minmax(0, 1fr)"
section: reconstruct
---

# What if we hide parts of the input?

## Hidden parts must be inferred from the rest of the data.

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
section: reconstruct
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
section: reconstruct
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
layout: bonn-section
sectionColor: "#2e7d4f"
section: relate
sectionTitle: Relate
navColor: "#2e7d4f"
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 2 · Self-Supervised Learning</span>Relate

<div class="self-center px-16 text-[1.15rem] leading-snug italic" style="color: #2e7d4f">Learn relationships between samples – triplets, SimCLR, MoCo, CLIP</div>

---
section: relate
---

# Learning relationships between samples

## No reconstruction: learn the geometry of the representation space directly.

<div class="grid grid-cols-[1.35fr_1fr] gap-6 mt-4">
<div class="text-[.85rem]">

| Method | Source of the pairs |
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

**Nuance:** triplets are self-supervised only if built without labels. CLIP uses naturally occurring image–text pairs.

</div>
</div>
</div>

<!--
The objective changes fundamentally. Positive pairs should be close, negative pairs far apart.
Geospatial intuition (Tobler's first law): nearby locations tend to be similar – a free source of positive pairs.
-->

---
section: relate
---

# Triplet loss

## The anchor must be closer to the positive than to the negative – by at least a margin $m$.

<TripletSpace />

<div class="mt-1 text-[0.6rem] text-gray-500">Schroff et al. (2015), FaceNet, CVPR · Jean et al. (2019), Tile2Vec, AAAI · contains modified Copernicus Sentinel data (2025)</div>

<!--
Start with the triplet loss because its geometric interpretation is much easier to understand than InfoNCE.
The three images are 1 km Sentinel-2 tiles of Bonn (same scene as the next demo): anchor in the city centre, positive = the adjacent tile (very nearby), negative = Venusberg forest, 3 km away. Nearby = positive, distant = negative is exactly the Tile2Vec idea (Tobler's first law).
Interactive: let students drag the images until the loss is zero. The green dotted circle has radius d(a,p); the red dotted circle radius d(a,p) + m. The shaded ring is the margin: the negative must lie outside the red circle. Increase m with the slider – the ring grows and the loss becomes positive again; m = 0 would allow the negative to sit right next to the positive.
Origin: face verification (FaceNet, Schroff et al., CVPR 2015). Tile2Vec (Jean et al., AAAI 2019) builds the triplets from geography, so no labels are needed.
-->

---
section: relate
---

# Demo: Tile2Vec on Sentinel-2 tiles of Bonn

## Geography gives the pairs: adjacent tiles are positives, distant tiles negatives.

<div class="text-[.8rem] -mt-2 mb-1 h-[26px]">

**Tile2Vec:** $\mathcal L = \max\big(0,\, d(\mathbf z_a, \mathbf z_p) - d(\mathbf z_a, \mathbf z_n) + m\big)$ · one positive, one negative per triplet

</div>

<Tile2VecSimclrDemo mode="triplet" />

<div class="mt-1 text-[0.6rem] text-gray-500">Jean et al. (2019), Tile2Vec: Unsupervised Representation Learning for Spatially Distributed Data, AAAI · contains modified Copernicus Sentinel data (2025)</div>

<!--
Live demo, trained in the browser: a Sentinel-2 scene of Bonn (6 × 6 km, 10 m) cut into 6 × 6 tiles of 1 km. Every training step uses all 36 tiles at once (full batch), so the tiles move smoothly; the highlighted example only shows one anchor. A small encoder maps every tile to a point in 2-D; the plane shows the tiles at their embedding. No labels anywhere. Landmarks (yellow) only help to read the plane.
Tile2Vec (Jean et al., AAAI 2019): every tile is an anchor; its adjacent tiles are positives, tiles at least 3 tiles away are negatives. The supervision is geography (Tobler: nearby things are similar). Press train: the tiles arrange themselves roughly like the map.
Limitation to set up SimCLR: Tile2Vec also pulls neighbours with different content together (a riverbank tile next to a city tile), and each triplet compares against only one negative.
-->

---
section: relate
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
section: relate
---

# SimCLR loss = classification over the batch

<SimclrLossMatrix>
<div class="text-[.7rem] -mt-3 -mb-1">

$$
\ell_{i,j} = -\log \frac{\overbrace{\exp\big(\mathrm{sim}(\mathbf z_i, \mathbf z_j)/\tau\big)}^{\text{logit of the correct class (partner } j)}}{\underbrace{\textstyle\sum_{k \neq i} \exp\big(\mathrm{sim}(\mathbf z_i, \mathbf z_k)/\tau\big)}_{\text{all other views in the batch = all classes}}}
$$

</div>
<div class="text-[.8rem] text-slate-600 -mt-1 mb-2">= cross-entropy with a softmax over the 2N − 1 other views</div>
</SimclrLossMatrix>

<div class="mt-1 text-[0.6rem] text-gray-500">Chen et al. (2020), A Simple Framework for Contrastive Learning of Visual Representations, ICML, Eq. 1 (NT-Xent) · numbers illustrative</div>

<!--
Reference: Chen, T., Kornblith, S., Norouzi, M. & Hinton, G. (2020). A simple framework for contrastive learning of visual representations. ICML. The loss is called NT-Xent (normalized temperature-scaled cross-entropy); sim is the cosine similarity, tau the temperature.
Read the formula as ordinary softmax cross-entropy: the logits are the similarities to all other views divided by tau, the classes are the other 2N − 1 views in the batch, and the label is "the other view of my own image". No human label is needed – the batch defines the classes.
Matrix: a batch of N = 3 images gives 2N = 6 views; every row is one classification problem; the diagonal (a view with itself) is excluded; the green cells are the correct classes. The total loss averages over all rows (both directions of every positive pair).
Click a row: the bars on the right are the softmax of that row; the loss is minus the log of the green probability. Bigger batches = more classes = a harder task with more negatives – one reason SimCLR needs large batches (and MoCo keeps a queue).
-->

---
section: relate
---

# Demo: SimCLR on the same tiles

## Augmentation gives the pairs: two views of a tile are positives, all other views negatives.

<Tile2VecSimclrDemo mode="simclr" />

<div class="mt-1 text-[0.6rem] text-gray-500">Chen et al. (2020), A Simple Framework for Contrastive Learning of Visual Representations, ICML · contains modified Copernicus Sentinel data (2025)</div>

<!--
Same 36 tiles and the same random initial weights as the Tile2Vec demo.
SimCLR (Chen et al., ICML 2020): in every step, each tile gets two random views (crop 60–100 %, flips / 90° rotations); the two views of a tile are the positive pair, the other 70 views are negatives – one positive against many negatives (InfoNCE).
Compare with Tile2Vec: Tile2Vec arranged the tiles roughly like the map (geography was the only supervision); SimCLR groups tiles by what they look like (forest, city, bright commercial areas), regardless of where they are. It only enforces invariance to the augmentations.
Technical detail: in 2-D, SimCLR uses a Cauchy kernel 1/(1 + d²) as similarity (t-SimCNE, Böhm, Berens & Kobak, ICLR 2023) – the formula on the slide is the standard cosine-similarity form.
Temperature τ: low τ sharpens the softmax so the hardest negatives dominate (the earlier InfoNCE slider demo, components/ssl/InfoNce.vue, is no longer on a slide).
-->

---
section: relate
---

# InfoNCE and NT-Xent

<div class="grid grid-cols-2 gap-8 -mt-2">
<div>

**InfoNCE:** queries $\mathbf q$ vs. keys $\mathbf k$

<div class="text-[.7rem] -my-2">

$$
\mathcal L_q = -\log \frac{\exp(\mathbf q \cdot \mathbf k^{+}/\tau)}{\sum_{i=0}^{K} \exp(\mathbf q \cdot \mathbf k_i/\tau)}
$$

</div>

<div class="flex items-center gap-5">
<InfoNceLossMatrix />
<div style="font-size: 11px; line-height: 1.35; color: #263c4f">
<table style="border-collapse: collapse; margin: 0; white-space: nowrap; width: auto; font-size: 10.5px">
<tr><td></td><td style="padding: 2px 6px; font-weight: 700">InfoNCE</td><td style="padding: 2px 6px; font-weight: 700">NT-Xent</td></tr>
<tr><td style="padding: 2px 6px; color: #52697d">matrix</td><td style="padding: 2px 6px">N × N</td><td style="padding: 2px 6px">2N × 2N</td></tr>
<tr><td style="padding: 2px 6px; color: #52697d">negatives</td><td style="padding: 2px 6px">N − 1</td><td style="padding: 2px 6px">2N − 2</td></tr>
<tr><td style="padding: 2px 6px; color: #52697d">keys</td><td style="padding: 2px 6px">any set</td><td style="padding: 2px 6px">own batch</td></tr>
</table>
<div style="margin-top: 8px; font-size: 10.5px"><b>InfoNCE = top-right quarter of NT-Xent.</b><br>NT-Xent adds the same-side views as negatives.<br>Separate keys → MoCo's queue.</div>
</div>
</div>

</div>
<div>

**NT-Xent (SimCLR):** every view is query *and* key

<div class="text-[.7rem] -my-2">

$$
\ell_{i,j} = -\log \frac{\exp(\mathrm{sim}(\mathbf z_i, \mathbf z_j)/\tau)}{\sum_{k \neq i} \exp(\mathrm{sim}(\mathbf z_i, \mathbf z_k)/\tau)}
$$

</div>

<SimclrLossMatrix matrix-only show-info-nce />

</div>
</div>

<div class="mt-1 text-[0.6rem] text-gray-500">van den Oord et al. (2018), Contrastive Predictive Coding, arXiv:1807.03748 · Chen et al. (2020), SimCLR, ICML · numbers illustrative</div>

<!--
Both losses are softmax cross-entropy where the correct class is the positive (another view of the same image). Same three Bonn images (forest, river, city) as on the NT-Xent slide.
InfoNCE (van den Oord, Li & Vinyals, 2018): a query q is compared with a set of keys – one positive key k+ and K negative keys. Queries and keys are separate sets: here 3 queries (first views) × 3 keys (second views), positives on the diagonal.
InfoNCE is exactly the top-right quarter of the NT-Xent matrix (first views vs. second views; the bottom-left quarter is the same in the other direction). NT-Xent (Chen et al., 2020) is InfoNCE inside one batch where every view is both query and key, so the two same-side quarters add extra negatives – the softmax denominators differ, hence the different colours of the same numbers: a 2N × 2N matrix; a view is not compared with itself (grey diagonal), the partner sits on the shifted diagonals. "NT" = normalized (cosine) similarity, temperature-scaled.
Because InfoNCE separates queries from keys, the keys do not have to come from the current batch – that is exactly what MoCo exploits next.
-->

---
section: relate
---

# MoCo and momentum encoders

<div class="grid grid-cols-[1.35fr_1fr] gap-6 -mt-2 items-center">
<MocoDiagram />
<div class="text-[.8rem] leading-snug">

1. **More negatives** give better representations – but the batch matrix grows with $N^2$.
2. **Queue of past batches** as extra negatives, encoded by a slowly changing **momentum encoder** $\theta_k \leftarrow m\,\theta_k + (1-m)\,\theta_q$ – so old keys stay comparable.

<div style="width: 205px" class="mt-1"><MomentumWeights /></div>

</div>
</div>

<MocoQueueMatrix class="mt-1" />

<div class="mt-1 text-[0.6rem] text-gray-500">After He et al. (2020), MoCo, CVPR, Fig. 1 (redrawn)</div>

<!--
Treat MoCo as a historical stepping stone – no need to understand it mathematically in detail.
Reference: He, K. et al. (2020). Momentum contrast for unsupervised visual representation learning. CVPR.
The momentum (EMA) encoder reappears as the teacher in DINO.
Weight-space sketch: the query encoder theta_q takes noisy SGD steps (orange); the key encoder theta_k is an exponential moving average – an exponentially decaying weighting of all past theta_q (dot size = weight (1 − m) m^age) – so it moves slowly and smoothly. Keys in the queue were encoded at different times; because theta_k changes slowly they stay comparable. The queue itself is first-in-first-out: the keys are not weighted, the oldest batch simply leaves. m = 0.999 in MoCo (the sketch uses 0.8 for visibility).
Diagram redrawn after MoCo Fig. 1: the query encoder is trained by backpropagation; the key encoder is a moving average of it (no gradient), which keeps the keys in the queue comparable over many batches.
-->

---
section: relate
---

# Seasonal Contrast (SeCo)

## One encoder, three heads: each subspace is invariant to different changes.

<SecoDiagram class="mt-1" />

<div class="mt-1 text-[0.6rem] text-gray-500">Redrawn after Mañas et al. (2021), Seasonal Contrast: Unsupervised Pre-Training from Uncurated Remote Sensing Data, ICCV, Fig. 2 · images: contains modified Copernicus Sentinel data 2024–2025, Bonn</div>

<!--
Reference: Mañas, O., Lacoste, A., Giró-i-Nieto, X., Vázquez, D. & Rodríguez, P. (2021). Seasonal Contrast: Unsupervised pre-training from uncurated remote sensing data. ICCV, pp. 9394–9403. arXiv:2103.16607.
A geospatial version of SimCLR/MoCo: SeCo uses the MoCo-v2 setup, but the positive pairs come from time. The query is a location at one date; the keys are the same location at other dates (plus the usual artificial augmentations). Negatives are other locations.
Data: ~200 K locations around populated areas worldwide, 5 Sentinel-2 images per location, dates about 3 months apart, 1 M images in total (comparable to ImageNet).
The three heads (idea from LooC, Xiao et al. 2021, "What should not be contrastive in contrastive learning"): one shared encoder f, three projection heads h0, h1, h2, each defining its own embedding subspace with its own positives:
- k0 = T0(x): another date AND artificial augmentation (colour jitter, crop, flip); k1 = T1(x): another date only; k2 = T2(x): the same date with artificial augmentation only.
- Z0 (head h0): invariant to everything – q, k0, k1, k2 are all positives; only other places are negatives (standard MoCo).
- Z1 (head h1): invariant to the seasons, sensitive to artificial augmentation – positives q and k1 (season changed only); k0 and k2 (artificially changed) are negatives.
- Z2 (head h2): invariant to artificial augmentation, sensitive to the seasons – positives q and k2 (augmentation only); k0 and k1 (other season) are negatives.
Downstream, the shared features of f (before the heads) are used, so they keep both the seasonal information (needed e.g. for crop or change detection) and the augmentation information – a single invariant space would throw one of them away.
Images on the slide: Sentinel-2 L2A true colour, 2.8 km × 2.8 km southwest of Bonn (centre 50.664° N, 6.997° E; lakes, forest, fields), tile 32ULB: 20 Jul 2024, 4 Nov 2024, 17 Feb 2025, 28 Apr 2025. The negative is the course's usual Sentinel-2 patch.
-->

---
section: relate
---

# CLIP: Aligning different modalities

## Image–text pairs: maximise the similarity of matching pairs along the diagonal.

<ClipOverview class="mt-2" />

<div class="mt-2 text-[.8rem] text-slate-600">~400 M image–text pairs from the web · the matrix is a symmetric InfoNCE loss between images and texts</div>

<div class="mt-1 text-[0.6rem] text-gray-500">Redrawn after Radford et al. (2021), Learning Transferable Visual Models From Natural Language Supervision, ICML, Fig. 1 · photo: Poppelsdorf Palace, Bonn</div>

<!--
Reference: Radford, A. et al. (2021). Learning transferable visual models from natural language supervision. ICML (arXiv:2103.00020). Figure 1 redrawn from the arXiv source; the paper's dog photos are replaced by a photo of Poppelsdorf Palace and the example texts adapted ("Pepper the aussie pup" → "Poppelsdorf Palace, Bonn", "dog" → "castle").
(1) Contrastive pre-training: an image encoder and a text encoder map N image–text pairs into one shared space; the N × N matrix of dot products I_i · T_j is trained with a symmetric cross-entropy (InfoNCE in both directions, image → text and text → image) – the matching pairs on the diagonal are the positives.
(2) At test time, class names are turned into sentences ("A photo of a {object}.") and embedded with the text encoder – this is a linear classifier built from text, no training.
(3) Zero-shot prediction: embed the image and pick the class whose sentence has the highest similarity.
Brings us back to the central topic of Geospatial Representation Learning: representation spaces in which very different modalities can be compared. Geospatial: RemoteCLIP (image–text), SatCLIP (image–location), next slides. Location encoders: Lecture 7.
-->

---
layout: bonn-two-cols-header
columns: "minmax(0, 1.55fr) minmax(0, 1fr)"
section: relate
---

# SatCLIP: images ↔ locations

## Teaching a neural network to play GeoGuessr: which image belongs to which place on Earth?

::left::

<img src="./assets/ssl/satclip/satclip-training.png" class="w-full mt-2" alt="Satellite image patches and their coordinates are encoded by an image encoder and a location encoder; contrastive learning matches image and location embeddings" />

::right::

<div class="text-[.8rem]">

- **Pairs:** a Sentinel-2 image and its coordinates (lat, lon)
- 100 K images, spread evenly over all land (S2-100K)
- Image encoder: pre-trained on Sentinel-2, kept frozen
- Location encoder: spherical harmonics + a small network
- **Result:** an embedding for any point on Earth (Lecture 7)

</div>

::bottom::

<div class="text-[0.6rem] text-gray-500">Klemmer, Rolf, Robinson, Mackey &amp; Rußwurm (2025), SatCLIP: Global, General-Purpose Location Embeddings with Satellite Imagery, AAAI</div>

<!--
Reference: Klemmer, K., Rolf, E., Robinson, C., Mackey, L. & Rußwurm, M. (2025). SatCLIP: Global, general-purpose location embeddings with satellite imagery. AAAI 39(4), 4347–4355. arXiv:2311.17179.
Pairs: coordinate c_i ↔ Sentinel-2 image I_i at that location; the other pairs in the batch are negatives; symmetric CLIP loss.
Data: S2-100K, 100,000 Sentinel-2 L2A tiles (256 × 256 px, 12 bands), sampled uniformly over land.
Image encoder: ResNet-18, ResNet-50 or ViT-16 pre-trained with MoCo on Sentinel-2 (SSL4EO-S12, Wang et al. 2022), frozen except for the last projection layer.
Location encoder: spherical harmonics positional encoding (L = 10 or 40 Legendre polynomials) followed by a SIREN network.
After training, the image encoder is thrown away: the location encoder alone turns any (lat, lon) into a 256-d embedding that summarises what satellites see there. More in Lecture 7.
Thumbnails: Amazon near Manaus, Nile delta, Namib sand sea, central Tokyo (Sentinel-2 L2A, 2024, 2.56 km wide).
-->

---
section: relate
---

# SatCLIP's mental map of similar places

<SatclipSimilarity />

<div class="absolute left-14 bottom-4 right-40 text-[0.6rem] text-gray-500">Live: SatCLIP location encoder, 0.5° land grid, cosine similarity · Klemmer et al. (2025), SatCLIP: Global, General-Purpose Location Embeddings with Satellite Imagery, AAAI</div>

<!--
Interactive – works offline (all data is in the slide, about 5 MB). Taken from the Dies Academicus 2026 talk.
Before clicking, the colours show the first three principal components of the location embeddings: similar colours = similar places.
Click any place on land (or use the buttons: Bonn, Sahara, Amazon, Himalaya): every other place is coloured by its cosine similarity to the selected place – red = similar, blue = dissimilar. Hover to see the value. Drag the globe to rotate it, or switch to the flat map.
Story: click Bonn – the similar places are not only near Bonn but also in other temperate, densely populated regions (far but similar). The location encoder has learned what makes each place unique from image–location pairs alone, without any labels. Location encoders in detail: Lecture 7.
-->

---
section: relate
---

# GeoCLIP: photos ↔ GPS

## Where on Earth was this photo taken? Retrieve the most similar location from a GPS gallery.

<img src="./assets/ssl/geoclip/geoclip-inference.png" class="w-full mt-2 rounded" alt="GeoCLIP: (A) problem setup – a query image is matched against a gallery of GPS coordinates; (B) approach – a location encoder embeds the GPS gallery, a CLIP image encoder embeds the query image, and the most similar location is retrieved" />

<div class="mt-2 text-[.8rem] text-slate-600">Pairs: a Flickr photo and its GPS tag (4.7 M photos) · image encoder: frozen CLIP + small trainable layers · location encoder: Fourier features at several scales</div>

<div class="mt-1 text-[0.6rem] text-gray-500">Vivanco Cepeda, Nayak &amp; Shah (2023), GeoCLIP: Clip-Inspired Alignment between Locations and Images for Effective Worldwide Geo-localization, NeurIPS · figure: github.com/VicenteVivan/geo-clip (MIT licence)</div>

<!--
Reference: Vivanco Cepeda, V., Nayak, G. K. & Shah, M. (2023). GeoCLIP: Clip-inspired alignment between locations and images for effective worldwide geo-localization. NeurIPS. arXiv:2309.16020.
Pairs: each image ↔ its own GPS coordinate; other GPS coordinates in the batch plus a queue of extra GPS coordinates are negatives (MoCo idea). GPS gets a little Gaussian noise during training.
Data: MP-16 (MediaEval Placing Task 2016), about 4.72 M geotagged Flickr images.
Image encoder: pre-trained CLIP ViT-L/14, frozen, plus two trainable linear layers. Location encoder: Equal Earth projection, then random Fourier features at three scales, one MLP each, outputs summed.
Inference: embed a GPS gallery (e.g. 100 K coordinates from the training set) once, then retrieve the most similar location for a query photo.
Compared with SatCLIP: same loss and the same kind of location encoder, but the other side is a ground-level photo instead of a satellite image.
-->

---
layout: bonn-section
sectionColor: "#2e7d4f"
section: discover
sectionTitle: Discover
navColor: "#2e7d4f"
---

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Part 2 · Self-Supervised Learning</span>Discover

<div class="self-center px-16 text-[1.15rem] leading-snug italic" style="color: #2e7d4f">Bootstrap structure in the representations – DeepCluster, SeLa, SwAV, DINO</div>

---
section: discover
---

# There is structure even before training

## A random, untrained CNN already gives meaningful features.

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
section: discover
---

# Pixel Embedding through Random Convolutional Filters

## No training: three random conv layers already separate river, forest and city.

<RandomCnnFeatures class="mt-3" />

<div class="mt-1 text-[0.6rem] text-gray-500">Sentinel-2 L2A, Bonn, 11 Aug 2025 · contains modified Copernicus Sentinel data (2025)</div>

<!--
The inductive bias of convolutions, made visible: the whole Bonn scene goes through three randomly initialised 5 × 5 conv layers (16 channels, ReLU, no pooling, so every pixel keeps its own 16-D feature). For each layer, the features of all pixels are reduced to their first three principal components and shown as RGB.
Nothing is trained, yet the feature maps already separate the Rhine, the Venusberg forest, the dense city and the fields – and they get smoother and more texture-based with depth (receptive field 5 → 9 → 13 px = 100 → 260 m at the 20 m working resolution).
"new random weights": the colours change (PCA directions are arbitrary), the structure stays. This is the structure DeepCluster amplifies on the next slide.
-->

---
layout: bonn-two-cols-header
columns: "minmax(0, 1.25fr) minmax(0, 1fr)"
section: discover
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

We recover the missing labels – by **generating them ourselves**.

</div>
</div>

<div class="mt-3 text-[0.6rem] text-gray-500">Caron, Bojanowski, Joulin &amp; Douze (2018), Deep Clustering for Unsupervised Learning of Visual Features, ECCV</div>

<!--
DeepCluster alternates between clustering the representations and using the cluster assignments as classification targets.
Pitfalls: empty clusters, one giant cluster absorbing everything (degenerate solutions) – motivates SeLa.
Reference: Caron, M., Bojanowski, P., Joulin, A. & Douze, M. (2018). Deep clustering for unsupervised learning of visual features. ECCV.
-->

---
section: discover
---

# Demo: DeepCluster on Sentinel-2 tiles of Bonn

## Embed → cluster → train on the clusters → repeat.

<DeepClusterDemo class="mt-2" />

<div class="mt-1 text-[0.6rem] text-gray-500">Caron, Bojanowski, Joulin &amp; Douze (2018), Deep Clustering for Unsupervised Learning of Visual Features, ECCV · contains modified Copernicus Sentinel data (2025)</div>

<!--
Live demo (TensorFlow.js): the central 6 × 6 km of the Bonn scene, 8 × 8 tiles of 750 m. A small, randomly initialised CNN (two conv layers, global average pooling, 16-D features) embeds every tile; the plane shows the first two principal components of the features.
Step 1 (start): even the random CNN already separates forest, water and city in the PCA – the inductive bias of convolutions (previous slide: random CNNs are far above chance).
Step 2: k-means on the 16-D features → pseudo-labels (colours in the plane and on the map).
Step 3: a fresh linear classifier on top of the CNN is trained to predict the pseudo-labels; the CNN weights change, the features are recomputed – the clusters become tighter. Then repeat.
"next step" advances one step, "▶ play" runs the loop automatically, "↺ random CNN" starts over, k = 3 … 6 sets the number of clusters.
Talking points: the clusters are not land-cover classes, but they often look like them; empty or giant clusters are the classic failure mode (class-balanced training here, SeLa next).
-->

---
section: discover
---

# Self-Labelling (SeLa) through Optimal Transport

<SinkhornDemo class="-mt-1" />

<div class="mt-1 text-[0.6rem] text-gray-500">Asano, Rupprecht &amp; Vedaldi (2020), Self-labelling via simultaneous clustering and representation learning, ICLR · Cuturi (2013), Sinkhorn Distances, NeurIPS</div>

<!--
Treat SeLa (and SwAV) as historical stepping stones rather than methods students must understand mathematically.
Reference: Asano, Y. M., Rupprecht, C. & Vedaldi, A. (2020). Self-labelling via simultaneous clustering and representation learning. ICLR. Sinkhorn for optimal transport: Cuturi, M. (2013). Sinkhorn distances: lightspeed computation of optimal transport. NeurIPS.
Optimal transport in one sentence: move goods from suppliers to consumers so that every supplier ships what it has, every consumer gets what it needs, and the total cost is minimal. Here: 8 Sentinel-2 tiles (2 forest, 2 Rhine, 2 city, 2 fields) each supply one label; each of the 4 clusters must receive 2 tiles; the cost of sending tile i to cluster k is −log P(k | i).
Step 0: the network's predictions P favour cluster c1 – most of the mass flows into c1, its bin overflows (numbers = expected tiles per cluster, red when over capacity). That is the collapse that DeepCluster suffers from.
Sinkhorn-Knopp: the assignment matrix Q must follow two distributions – its row sums must be 1 (every tile gets one label) and its column sums N/K = 2 (every cluster gets the same number of tiles). Start from the raw P^lambda (lambda = 3): neither the rows nor the columns are on target (all red; c1 has far too much). The button alternates: "rescale columns" divides every column by its sum and multiplies by 2 – now the columns are right but the rows are off; "rescale rows" fixes the rows and disturbs the columns a little less. After a few rounds both marginals hold (all green). Strength of optimal transport: the column distribution does not have to be uniform. With − / + under "column targets" you set how many tiles each cluster should receive (e.g. more city than forest, a prior on the class distribution); the Σ col targets, the bin capacities and the result follow. "uniform" goes back to 2 per cluster. The highlighted box shows which marginal was just enforced; the transport view on the right shows the same matrix as flows into cluster bins.
-->

---
section: discover
---

# Demo: SeLa on Sentinel-2 tiles of Bonn

## Embed → self-labels with fixed cluster sizes (Sinkhorn) → train on them → repeat.

<DeepClusterDemo method="sela" class="mt-2" />

<div class="mt-1 text-[0.6rem] text-gray-500">Asano, Rupprecht &amp; Vedaldi (2020), Self-labelling via simultaneous clustering and representation learning, ICLR · contains modified Copernicus Sentinel data (2025)</div>

<!--
Same tiles, same random CNN and the same three steps as the DeepCluster demo – only step 2 changes.
Step 2 (SeLa): a classifier head on top of the CNN predicts a distribution P over k clusters for every tile. Instead of taking the argmax (which can collapse onto one cluster), Sinkhorn-Knopp rescales P^lambda so that every cluster receives the same number of tiles (64 / k) – the self-labels Q. The bars show the cluster sizes: always equal here, unequal for k-means in the DeepCluster demo.
Step 3: CNN and head are trained with cross-entropy to predict Q; the head is kept between rounds (unlike DeepCluster, where the cluster ids change every round).
The vertical sliders set the target size of each cluster (the column marginal of Sinkhorn); equal by default, "=" resets. New targets apply at the next Sinkhorn step – e.g. make one cluster large if one land-cover type dominates the region.
Talking point: the equal-size constraint prevents degenerate solutions, but it also forces equal clusters where the data are not balanced (e.g. little water in Bonn) – a trade-off.
-->

---
section: discover
---

# SwAV: Swapping Assignments between Views

## Predict the cluster code of one view from the features of the other view.

<div class="grid grid-cols-[1.3fr_1fr] gap-5 items-center -mt-2">
<img src="./assets/ssl/swav/swav-animated.gif" class="w-full" alt="SwAV animation: two augmented views of an image are encoded, their features are assigned to prototypes on the unit sphere, and each view predicts the code of the other view" />
<div class="text-[.74rem] leading-snug">

**Prototypes** $C=[\mathbf c_1,\dots,\mathbf c_K]$: learnable cluster centres (a last linear layer)

**Prediction:** softmax over the $K$ prototypes (InfoNCE against prototypes, not samples):
$\ p_t^{(k)} = \dfrac{\exp(\mathbf z_t^\top \mathbf c_k/\tau)}{\sum_{k'} \exp(\mathbf z_t^\top \mathbf c_{k'}/\tau)}$

**Target code** $\mathbf q_s$: Sinkhorn on the batch scores $C^\top Z$ – every prototype used equally (SeLa, but per batch, soft, no gradient)

**Swapped cross-entropy:**
$\ \mathcal L = \ell(\mathbf z_1, \mathbf q_2) + \ell(\mathbf z_2, \mathbf q_1),\quad \ell(\mathbf z_t, \mathbf q_s) = -\sum_k q_s^{(k)} \log p_t^{(k)}$

</div>
</div>

<div class="mt-1 text-[0.6rem] text-gray-500">Caron, Misra, Mairal, Goyal, Bojanowski &amp; Joulin (2020), Unsupervised Learning of Visual Features by Contrasting Cluster Assignments, NeurIPS · animation: github.com/facebookresearch/swav (CC BY-NC 4.0)</div>

<!--
Reference: Caron, M., Misra, I., Mairal, J., Goyal, P., Bojanowski, P. & Joulin, A. (2020). Unsupervised learning of visual features by contrasting cluster assignments. NeurIPS. arXiv:2006.09882.
SwAV combines the two previous ideas: the views of SimCLR and the balanced cluster assignments of SeLa.
Animation: two augmentations of one image are encoded by the same network; the features lie on the unit sphere together with K prototypes (cluster centres). Each view gets a code q – its soft assignment to the prototypes, computed with a few Sinkhorn iterations so that the batch is split equally over the prototypes (avoids collapse). The loss swaps the codes: the features of view 1 must predict the code of view 2 (softmax over prototype similarities, cross-entropy) and vice versa.
Instead of comparing every pair of views (SimCLR needs many negatives), each view is compared with K prototypes – cheaper, works with smaller batches. Multi-crop adds small low-resolution crops at low cost.
Details (Caron et al. 2020): z and prototypes are L2-normalised; tau = 0.1; codes from 3 Sinkhorn iterations on exp(C^T Z / epsilon), epsilon = 0.05; K = 3000 prototypes on ImageNet; soft codes work better than rounded hard codes. With multi-crop, codes are computed only for the two large crops; all crops predict them.
Numeric example (K = 4): q2 = (0.7, 0.1, 0.1, 0.1), p1 = (0.5, 0.2, 0.2, 0.1) → l = −(0.7 ln 0.5 + 0.1 ln 0.2 + 0.1 ln 0.2 + 0.1 ln 0.1) ≈ 1.04.
Bridge to the next slide: from hard cluster labels to soft targets predicted by the network itself (self-distillation, DINO).
-->

---
section: discover
---

# DINO: Self-Distillation with No Labels

<div class="grid grid-cols-[1.3fr_1fr] gap-5 items-center mt-2">
<img src="./assets/ssl/dino/dino-animated.webp" class="w-full" alt="DINO animation: two views of an image go through a student and a teacher network; the teacher output is centred and sharpened, the student is trained with cross-entropy to match it, and the teacher is an exponential moving average of the student" />
<div class="text-[.76rem] leading-snug">

$$\theta_t \leftarrow \lambda\,\theta_t + (1-\lambda)\,\theta_s$$

- **Student** and **teacher**: same network, different crops; teacher = EMA of the student (as in MoCo), no gradients
- Outputs: $P_s = \mathrm{softmax}(g_{\theta_s}(x)/\tau_s)$, $P_t = \mathrm{softmax}((g_{\theta_t}(x)-\mathbf c)/\tau_t)$
- Loss: cross-entropy $-\sum_k P_t^{(k)} \log P_s^{(k)}$ – the teacher output is the target
- **No negative examples**; centring ($-\mathbf c$) and sharpening (small $\tau_t$) prevent collapse

</div>
</div>

<div class="mt-1 text-[0.6rem] text-gray-500">Caron, Touvron, Misra, Jégou, Mairal, Bojanowski &amp; Joulin (2021), Emerging Properties in Self-Supervised Vision Transformers, ICCV · animation: github.com/facebookresearch/dino (Apache 2.0)</div>

<!--
Reference: Caron, M., Touvron, H., Misra, I., Jégou, H., Mairal, J., Bojanowski, P. & Joulin, A. (2021). Emerging properties in self-supervised vision transformers. ICCV. arXiv:2104.14294.
DINO = self-DIstillation with NO labels. Knowledge distillation: a student mimics the output distribution of a teacher; here the teacher is built from the student itself.
Walk through the animation: an image gives several crops; global crops go to the teacher, all crops to the student. Both produce a K-dimensional output (K = 65536); the teacher output is centred (subtract a running mean c over the batch) and sharpened (temperature tau_t ≈ 0.04 vs. tau_s = 0.1), then both go through a softmax. The loss is the cross-entropy −P_t log P_s between teacher and student for all pairs of different crops. Only the student gets an SGD update; the teacher follows as an exponential moving average (lambda from 0.996 to 1), like MoCo's momentum encoder.
Multi-crop: the teacher sees only global crops, the student sees global and local crops → local-to-global correspondence.
Compared with SwAV: the target is not computed with Sinkhorn but simply the (centred, sharpened) teacher output. Centring alone would push towards a uniform output, sharpening alone towards one dominating dimension – together they avoid collapse.
-->

---
section: discover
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
section: discover
---

# DINOv3: dense features at scale

<div class="text-[.8rem] text-slate-600 -mt-1 mb-1">Four years after DINO – PCA of the patch features (RGB), no labels: photos (left) and aerial images (right)</div>

<div class="grid grid-cols-4 gap-2">
<img src="./assets/ssl/dinov3/pca-cat-1.jpg" class="w-full h-[150px] object-cover rounded" alt="PCA of DINOv3 patch features of a high-resolution photo of a cat" />
<img src="./assets/ssl/dinov3/pca-cat-2.jpg" class="w-full h-[150px] object-cover rounded" alt="PCA of DINOv3 patch features of a second cat photo" />
<img src="./assets/ssl/dinov3/pca-aerial-1.jpg" class="w-full h-[150px] object-cover rounded" alt="PCA of DINOv3 satellite-model patch features of an aerial image of a town" />
<img src="./assets/ssl/dinov3/pca-aerial-2.jpg" class="w-full h-[150px] object-cover rounded" alt="PCA of DINOv3 satellite-model patch features of an aerial image of fields" />
</div>

<div class="grid grid-cols-2 gap-6 mt-2 text-[.72rem] leading-tight">
<div>

**Same as DINO:** student–teacher self-distillation, EMA teacher, multi-crop

**Added on the way (DINOv2):** masked patch prediction (iBOT), KoLeo spreading, Sinkhorn-Knopp centring (from SwAV)

**New in DINOv3:** *Gram anchoring* keeps the patch features sharp in long training

</div>
<div>

**Model:** ViT-S/B (≤ 86 M parameters) → ViT-**7B** teacher, distilled into smaller ViTs and ConvNeXts

**Data:** ImageNet (1.3 M) → **1.7 B** curated web images; satellite model on **493 M** Maxar images at 0.6 m

**Resolution:** RoPE positions + high-resolution adaptation

</div>
</div>

<div class="mt-1 text-[0.6rem] text-gray-500">Siméoni et al. (2025), DINOv3, arXiv:2508.10104, Fig. 1</div>

<!--
Jump from DINO (2021) to DINOv3 (Meta AI, August 2025). Images: Fig. 1 (c) and (d) of the DINOv3 paper – the first three principal components of the patch features shown as RGB, for high-resolution natural photos (left, DINOv3 7B) and aerial images (right, DINOv3 7B satellite model trained on SAT-493M, Maxar RGB at 0.6 m). Same visualisation as our random-CNN and DeepCluster demos – but now with sharp, semantic parts: cat body parts, roofs, roads, trees, field types.
What changed from DINO to DINOv3? Not "the same architecture with more data": the training idea (self-distillation from an EMA teacher, multi-crop augmentation) is the same, but
- objectives: DINOv2 added a patch-level masked-image-modelling loss (iBOT), a KoLeo regulariser that spreads the features, and Sinkhorn-Knopp centring of the teacher (SwAV's balanced assignment); DINOv3 adds Gram anchoring – a loss that keeps the similarity structure (Gram matrix) of the patch features close to that of an earlier checkpoint, because dense features degraded during long training of large models;
- scale: a 7-billion-parameter ViT teacher, distilled into a family of smaller models (ViT-S to ViT-H+, ConvNeXt);
- data: LVD-1689M, 1.7 billion images curated from 17 B web images (clustering + retrieval); a separate satellite model on SAT-493M;
- architecture details: rotary position embeddings (RoPE), register tokens, a high-resolution adaptation phase; augmentations stay essentially multi-crop.
Image licence: arXiv non-exclusive licence – used here as a quotation for teaching with full citation.
-->

---
section: discover
---

# DINOv3: which patches are similar?

## Pick a patch – all patches are coloured by their cosine similarity in DINOv3's feature space.

<div class="mt-2 flex justify-center">
<img src="./assets/ssl/dinov3/dinov3-patch-similarity.webp" class="h-[300px] w-[372px] object-cover rounded-xl" alt="DINOv3 interactive patch cosine similarity: selecting a patch on one cat highlights the patches of both cats" />
</div>

<div class="mt-1 text-[0.6rem] text-gray-500">Demo: github.com/devMuniz02/DINOv3-Interactive-Patch-Cosine-Similarity (same clip as Lecture 1) · Siméoni et al. (2025), DINOv3, arXiv:2508.10104</div>

<!--
Same clip as in Lecture 1 – now students know where the features come from: a ViT trained with self-distillation on 1.7 B unlabelled images.
Selecting a patch on one cat lights up both cats (and the matching body parts), the blanket and the remote controls stay dark – semantic correspondence without a single label. Compare with our random CNN: there the similarity was colour and texture; here it is "cat".
-->

---
section: closing
sectionTitle: Closing
---

# Why does the representation not collapse?

## A constant output minimises many SSL losses – every method needs a safeguard.

<div class="mt-4 text-[.92rem]">

If two views must match, the trivial solution maps **everything to one vector**.

| Family | Safeguard |
|---|---|
| Reconstruction | Bottleneck, corruption and the reconstruction requirement |
| Contrastive learning | Negative samples |
| Clustering | Non-degenerate (balanced) cluster assignments |
| Self-distillation | Teacher dynamics (EMA, stop-gradient), centering and sharpening |

<div class="mt-4 text-[1.05rem] italic text-[#00457c]">The goal: informative, not trivial, structure.</div>

</div>

<!--
Unifying slide for the three families.
Related: VICReg (Bardes, Ponce & LeCun, 2022) – explicit variance and covariance regularisation.
-->

---
section: closing
---

# Pre-trained models: download, don't annotate

## The models of this lecture are free to download – start from their features.

<div class="grid grid-cols-[1fr_1.15fr] gap-6 mt-1">
<div>
<table style="border-collapse: collapse; width: 100%; font-size: 11.5px; line-height: 1.3; margin: 0">
<tr style="color: #123b65; font-weight: 700"><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed">Model</td><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed">Pre-training</td></tr>
<tr><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed; font-weight: 700; white-space: nowrap">DINOv2 / DINOv3</td><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed">self-distillation</td></tr>
<tr><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed; font-weight: 700; white-space: nowrap">CLIP / OpenCLIP</td><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed">image–text contrastive</td></tr>
<tr><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed; font-weight: 700; white-space: nowrap">MAE</td><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed">masked autoencoder</td></tr>
<tr><td colspan="2" style="padding: 5px 8px 1px; font-size: 10px; font-weight: 700; color: #52697d">Earth observation</td></tr>
<tr><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed; font-weight: 700; white-space: nowrap">SeCo</td><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed">seasonal contrast (S2)</td></tr>
<tr><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed; font-weight: 700; white-space: nowrap">SSL4EO-S12</td><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed">MoCo / DINO / MAE on S1 + S2</td></tr>
<tr><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed; font-weight: 700; white-space: nowrap">SatCLIP</td><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed">image–location contrastive</td></tr>
<tr><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed; font-weight: 700; white-space: nowrap">DINOv3 satellite</td><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed">self-distillation (Maxar)</td></tr>
<tr><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed; font-weight: 700; white-space: nowrap">Prithvi-EO</td><td style="padding: 3px 8px; border-bottom: 1px solid #e3e8ed">masked autoencoder (HLS)</td></tr>
</table>
<div style="font-size: 10px; color: #52697d; margin-top: 6px">All on Hugging Face, torch.hub, GitHub or TorchGeo</div>
</div>
<div>

```python
import torch
# general-purpose vision features
dino = torch.hub.load("facebookresearch/dinov2",
                      "dinov2_vits14")

# Sentinel-2 features (TorchGeo)
from torchgeo.models import resnet18, ResNet18_Weights
seco = resnet18(ResNet18_Weights.SENTINEL2_RGB_SECO)
```

<div class="mt-3 p-3 rounded-lg bg-slate-50 border border-slate-200 text-[.8rem]">

**Labels: orders of magnitude fewer.** Others pre-train once on millions of unlabelled images; a frozen encoder + linear head needs hundreds, not millions, of labels.

</div>
</div>
</div>

<!--
Practical message of the section: nobody has to repeat the expensive pre-training. The weights of all major self-supervised models are public; typical use is to download an encoder, freeze it and train a small head (linear probing) or fine-tune it with a few labelled examples.
Sources: DINOv2 / DINOv3 – Meta (github.com/facebookresearch/dinov2, /dinov3; DINOv3 weights require accepting a licence on Hugging Face); CLIP – OpenAI, OpenCLIP – LAION; MAE – Meta; SeCo – ServiceNow (github.com/ServiceNow/seasonal-contrast), also in TorchGeo; SSL4EO-S12 – Wang et al. (2023), MoCo/DINO/MAE weights for Sentinel-1/2 in TorchGeo; SatCLIP – Microsoft (github.com/microsoft/satclip); DINOv3 satellite – trained on SAT-493M (Maxar, 0.6 m); Prithvi-EO-2.0 – NASA/IBM, pre-trained on Harmonized Landsat Sentinel-2 data.
"Orders of magnitude": ImageNet supervision needs 1.28 M labelled images; with self-supervised pre-training, 1 % of the labels (≈13 k) already gives competitive accuracy (SimCLR: 1 % labels → 48–63 % top-1 vs. 25 % supervised; CPC v2, Hénaff et al. 2020), and in practice EO tasks are often solved with a few hundred labelled samples on top of frozen features.
-->

---
section: closing
---

# From representations to foundation models

## Large-scale pre-training yields models that serve many tasks.

<div class="grid grid-cols-[1fr_1.15fr] gap-6 mt-2 text-[.86rem] items-center">
<div>

- **Foundation model:** trained on broad data, adaptable to a wide range of downstream tasks
- Ingredients: architecture (Part 1) + self-supervised objective (Part 2) + large, diverse data
- Examples: BERT / GPT (language), CLIP, MAE, DINOv3 (vision)

<div class="mt-3 p-3 rounded-lg bg-slate-50 border border-slate-200 text-[.78rem]">

**SAM 2** (right): click once, the object is tracked. Trained on over a billion masks (not purely self-supervised), with an MAE-pre-trained encoder – and it generalises without task-specific training.

</div>
</div>
<img src="./assets/ssl/sam2/sam2-football.webp" class="w-full rounded-xl" alt="SAM 2: a click selects a person juggling a football and the ball; both are outlined and tracked through the video" />
</div>

<div class="mt-1 text-[0.6rem] text-gray-500">Kirillov et al. (2023), Segment Anything, ICCV · Ravi et al. (2024), SAM 2: Segment Anything in Images and Videos · clip: sam2.metademolab.com (same as Lecture 1)</div>

<!--
References: Bommasani, R. et al. (2021). On the opportunities and risks of foundation models. arXiv:2108.07258. · Kirillov, A. et al. (2023). Segment Anything. ICCV.
Geospatial foundation models and their Earth embeddings follow in Lecture 7.
-->

---
section: closing
---

# From text to segmentation: SAM 3

## Type a phrase – get the masks of every matching instance.

<div class="grid grid-cols-2 gap-3 mt-1">
<img src="./assets/ssl/sam3/sam3-dog.webp" class="w-full h-[168px] object-contain rounded-lg" alt="SAM 3 video demo: all dogs matching a text prompt are segmented and tracked" />
<img src="./assets/ssl/sam3/sam3-player.webp" class="w-full h-[168px] object-contain rounded-lg" alt="SAM 3 video demo: football players matching a text prompt are segmented and tracked" />
</div>

<div class="grid grid-cols-[1.5fr_1fr] gap-5 mt-2 items-center">
<img src="./assets/ssl/sam3/sam3-model.png" class="w-full" alt="SAM 3 architecture: text and image encoders from the Perception Encoder, a detector, and the SAM 2 tracker with a memory bank" />
<div class="text-[.72rem] leading-snug">

- **Text + image encoder**: CLIP-style (Perception Encoder)
- **Detector** finds all instances of the phrase, the **SAM 2 tracker** follows them through the video
- Open vocabulary: "a player in white" vs. "a player in red"

</div>
</div>

<div class="mt-1 text-[0.6rem] text-gray-500">Carion et al. (2025), SAM 3: Segment Anything with Concepts, arXiv:2511.16719 · media: facebookresearch/sam3</div>

<!--
SAM 3 (Meta, November 2025) adds text prompts to Segment Anything: given a short noun phrase ("dog", "a player in white") or an image exemplar, it detects, segments and tracks ALL matching instances in images and videos ("promptable concept segmentation").
How it fits the lecture: the text and image encoders come from Meta's Perception Encoder, a CLIP-style model trained contrastively on image–text pairs (Relate family) – the shared embedding space makes text and image regions comparable. A DETR-style detector (new in SAM 3) uses this to find every instance; the SAM 2 tracker with its memory bank propagates the masks through the video. A "presence token" decides whether the concept is in the image at all, which helps to tell close prompts apart.
Training data: a data engine with humans and AI annotators produced over 4 M unique concepts (SA-Co); SAM 3 reaches 75–80 % of human performance on the SA-Co benchmark (270 K concepts).
Videos: the two clips from the official repository (dogs, football players). Licence: SAM License (Meta) – used here as a cited quotation for teaching.
-->

---
section: closing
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
layout: learning-outcomes
mode: after
meeting: lecture-06
section: closing
---

# Revisit the learning outcomes
