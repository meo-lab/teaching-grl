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
subhead: Lecture 7
home: ../
---

# Self-Supervised Learning

## Learning Representations from the Data Itself

<!--
Guiding question: how do we learn general-purpose representations from geospatial data without labels?
This lecture was Part 2 of Lecture 6 (Learning from Structured Data). Lecture 6 covered the architectures
(convolutions, recurrence, attention): how a network can process structured data. Today keeps the architecture
fixed and changes the learning objective: which learning signal do we use if there are no labels?
Three families: Reconstruct, Relate, Discover. Together with large data they give foundation models.
-->

---
layout: learning-outcomes
mode: before
meeting: lecture-07
section: opening
---

# Learning outcomes

<LearningOutcome id="reconstruction-masked-prediction">
<strong>Explain</strong> how autoencoders and masked models learn by reconstructing missing data.
</LearningOutcome>

<LearningOutcome id="contrastive-learning">
<strong>Explain</strong> how contrastive learning builds embeddings from positive and negative pairs.
</LearningOutcome>

<LearningOutcome id="clustering-self-distillation">
<strong>Explain</strong> how clustering and self-distillation discover structure without labels.
</LearningOutcome>

<!--
One outcome per family: Reconstruct, Relate, Discover.
Students rate their understanding now and again at the end of the lecture.
-->

---
section: opening
---

# Recap: Architectures

<div class="border-l-4 border-[#f2c300] pl-4 text-[1.15rem] leading-snug font-semibold text-[#00457c]">
Architectures encode assumptions about the structure of data.
</div>

<div class="mt-2 grid grid-cols-2 gap-4 text-[.78rem] text-[#263c4f] leading-snug">
<div><strong class="text-[#00457c]">Images:</strong> grids with correlated neighbours; patterns appear anywhere.</div>
<div><strong class="text-[#00457c]">Sequences:</strong> ordered, mostly smooth, with events far apart.</div>
</div>

<div class="arch-table mt-3">
  <div class="th"></div><div class="th">Assumption (inductive bias)</div><div class="th">Gives</div><div class="th">Limit</div>
  <div class="arch cnn">CNN</div><div>locality and weight sharing</div><div>translation equivariance, hierarchical features</div><div>context grows slowly with depth</div>
  <div class="arch rnn">RNN</div><div>the past fits into a state, updated step by step</div><div>order, memory, causality</div><div>state bottleneck, sequential processing</div>
  <div class="arch vit">Transformer</div><div>any token can relate to any other token</div><div>global context, any modality via tokens</div><div>needs much data; order only via positional encoding</div>
</div>

<div class="mt-2 flex items-center gap-5">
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
The table:
CNN: locality (small kernels) and weight sharing (the same filter everywhere) give translation equivariance (pooling adds approximate invariance) and a hierarchy of features; but context only grows slowly with depth (receptive field slide).
RNN: the past is summarized in a fixed-size state that is updated step by step, which builds in order, memory and causality; but the state is a bottleneck and processing is sequential (BLEU plot).
Transformer: any token may relate to any other, and which relations matter is learned from data; this gives global context and works for any modality that can be tokenized (words, patches, dates); but it needs much data, and order has to be added with positional encodings.
The trade-off: An inductive bias is a prior: it helps when data is scarce and limits when data is plentiful. Dosovitskiy et al. (2020): pre-trained on ImageNet (1.3M images), ResNets outperform Vision Transformers; with ImageNet-21k (14M) they are on par; with JFT-300M (300M) the ViT is better. The plot is schematic. Link to Lecture 5: inductive biases select among interpolating solutions; scaling laws.
-->

---
layout: bonn-section
sectionColor: "#2e7d4f"
section: ssl-motivation
sectionTitle: Why Self-Supervision?
navColor: "#2e7d4f"
---

# Supervised and Self-Supervised Learning

<div class="self-center px-16 text-[1.15rem] leading-snug italic text-[#2e7d4f]">How can we learn from the data itself?</div>

<!--
Learning objectives, separate from architecture. A CNN or transformer can be trained supervised, by reconstruction, contrastively or by self-distillation.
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
Bridge from Lecture 6: there we changed the architecture while keeping the learning objective fixed. Today we change the learning objective, while potentially keeping the architecture fixed.
Lecture 6: exploit structure in the architecture (inductive biases). Lecture 7: exploit structure in the objective (supervision signals).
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
Central idea of this lecture. Recurring theme: exploiting structure in data – the same theme as the inductive biases in Lecture 6, now on the level of the learning objective.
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
Roadmap of the lecture: three intuitive verbs – Reconstruct, Relate, Discover – are more memorable than a succession of paper names; each is a fundamentally different way of obtaining supervision from data.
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

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Self-Supervised Learning</span>Reconstruct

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

- Transformer encoder (Lecture 6)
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

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Self-Supervised Learning</span>Relate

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

# <span class="block text-[1.05rem] font-semibold opacity-75 mb-3">Self-Supervised Learning</span>Discover

<div class="self-center px-16 text-[1.15rem] leading-snug italic" style="color: #2e7d4f">Bootstrap structure in the representations – DeepCluster, SeLa, SwAV, DINO</div>

---
section: discover
---

# There is structure even before training

## A random, untrained CNN already gives meaningful features.

<div class="grid grid-cols-[1.2fr_1fr] gap-6 mt-4 text-[.95rem] items-center">
<div>

- The architecture encodes assumptions: **locality, hierarchy, shared patterns** (Lecture 6)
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
Climax of the Discover family. Ties back to the ViT attention slides of Lecture 6.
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
- Ingredients: architecture (Lecture 6) + self-supervised objective (today) + large, diverse data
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
Brings Lectures 6 and 7 together and reinforces the central message of the course: we do not always need to teach a model how to solve a specific problem. We can first teach it how to represent the world, and then use that representation to solve many problems.
-->

---
layout: learning-outcomes
mode: after
meeting: lecture-07
section: closing
---

# Revisit the learning outcomes
