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
<div class="text-sm mt-3 leading-relaxed">Autoencoders · masked language modeling · masked autoencoders · contrastive and multimodal contrastive learning</div>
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
---

# Recap: Multilayer Perceptrons

<!--
1.1 placeholder. Intended content: Fully connected networks · intermediate representations · limits for structured data · architectural inductive biases.
Insert content slides after this one with `section: architectures`.
-->

---
section: architectures
routeAlias: s1-2
---

# Convolutional Neural Networks (CNNs)

<CnnIntro />

---
section: architectures
---

# Multi-layer Perceptrons can’t process spatial context

<CnnMlpLimits />

---
section: architectures
---

# Convolutions integrate data from neighboring pixels

<CnnConvolution />

---
section: architectures
---

# Pooling aggregate features from neighboring pixels

<CnnPooling />

---
section: architectures
---

# Convolutional Neural Network (CNNs) – 1990s to 2000s

<CnnArchitecture />

---
section: architectures
---

# Calculation Example: Convolution and Max Pooling

<CnnExercise />

<!--
Solution: convolution: 5
Solution: pooling: 5-8-6-9
-->

---
section: architectures
---

# Calculation solution: Convolution and Max Pooling

<CnnSolution />

<!--
Solution: convolution: 5
Solution: pooling: 5-8-6-9
convolution 39/9
-->

---
section: architectures
---

# Batch Normalization and Residual Skip Connections

<CnnBatchNormSkip />

---
section: architectures
---

# Residual Convolutional Neural Networks (ResNets) - 2015

<CnnResNet />

---
section: architectures
routeAlias: s1-3
---

# Recurrent Neural Networks (RNNs)

<!--
1.3 placeholder. Intended content: Sequential data · recurrence and hidden states · temporal representations · satellite image time series · limits of recurrent processing.
Insert content slides after this one with `section: architectures`.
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
Block II: learning objectives, separate from architecture. A CNN or transformer can be trained supervised, by reconstruction, or contrastively.
Two families: reconstruction-based (predict / reconstruct information) and contrastive (similarities and differences).
Takeaway: the learning signal can be constructed from the data itself. Multimodal learning leads into Block III.
-->

---
section: self-supervised-learning
routeAlias: s2-1
---

# Recap: Supervised Representation Learning

<!--
2.1 placeholder. Intended content: Inputs and external labels · prediction and loss · intermediate representations · task-specific representations · cost of annotation.
Insert content slides after this one with `section: self-supervised-learning`.
-->

---
section: self-supervised-learning
routeAlias: s2-2
---

# Autoencoders: Learning through Reconstruction

<!--
2.2 placeholder. Intended content: Encoder-decoder · latent representations · reconstruction objectives · link to PCA · learning without external labels.
Insert content slides after this one with `section: self-supervised-learning`.
-->

---
section: self-supervised-learning
routeAlias: s2-3
---

# Masked Language Modeling

<!--
2.3 placeholder. Intended content: Learning from incomplete observations · masking tokens · predicting from context · BERT · (briefly) next-token prediction.
Insert content slides after this one with `section: self-supervised-learning`.
-->

---
section: self-supervised-learning
routeAlias: s2-4
---

# Masked Autoencoding in Vision

<!--
2.4 placeholder. Intended content: Masking image patches · reconstructing missing information · MAE · relation to autoencoders and masked language modeling.
Insert content slides after this one with `section: self-supervised-learning`.
-->

---
section: self-supervised-learning
routeAlias: s2-5
---

# Contrastive Learning

<!--
2.5 placeholder. Intended content: Similarity and dissimilarity · positive and negative pairs · augmentation · embedding similarity · contrastive objectives · SimCLR.
Insert content slides after this one with `section: self-supervised-learning`.
-->

---
section: self-supervised-learning
routeAlias: s2-6
---

# Multimodal Contrastive Learning

<!--
2.6 placeholder. Intended content: Relationships across modalities · modality-specific encoders · shared embedding space · CLIP · transition to multimodal geospatial learning.
Insert content slides after this one with `section: self-supervised-learning`.
-->

---
section: self-supervised-learning
routeAlias: takeaway-2
---

# Takeaway: Self-Supervised Learning

<!--
Block 2 takeaway placeholder.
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
