"""图谱演示语料（16 篇）：Transformer→BERT→大规模预训练 演进线的真实引用簇。

为什么单独一个文件（2026-12-14）：赛题要求「20 篇批量文献」的局域引用图谱，
而内置 6 篇演示语料去重后只有 Transformer/BERT 互相引用、共 2 个节点 1 条边，
图谱页 PageRank/社区/综述全是小图特例——这是演示说服力最明显的短板。

这 16 篇全部是 arXiv 公开预印本的真实论文（编号真实可查），text 是围绕公开
摘要与核心结论的浓缩摘录（演示定位：快速展示「解析→建图→分析→综述」链路，
完整论文功能由评委上传 论文样本/ 的官方测试集验证）。

引用关系纪律：**只写真实时间线上成立的引用**（论文只引比它发表更早的工作）。
例如 RoBERTa（2019-07）只引 Transformer/BERT/XLNet/UniLM，绝不引 GPT-3（2020）。
图谱建图经「词面标题匹配 + 语义兜底」双路，条目写全标题即可命中。

load_localization：本模块**只允许被 config.py 引用**（config 在 DEMO_PAPERS
定义后 update 合并），不得被 services 其它模块 import，避免反向依赖。
"""

# 每篇结构：title/authors/year/arxiv_id/version + text（标题行 + 摘要 + 核心段落 + References）
DEMO_PAPERS_EXTRA = {
    "1907.11692v3.pdf": {
        "arxiv_id": "1907.11692", "version": "v3",
        "title": "RoBERTa: A Robustly Optimized BERT Pretraining Approach",
        "year": "2019", "authors": "Yinhan Liu; Myle Ott; Naman Goyal; Jingfei Du; Mandar Joshi; Danqi Chen; Omer Levy; Mike Lewis; Luke Zettlemoyer; Veselin Stoyanov",
        "text": """RoBERTa: A Robustly Optimized BERT Pretraining Approach (v3 Latest)
Yinhan Liu, Myle Ott, Naman Goyal, Jingfei Du, Mandar Joshi, Danqi Chen, Omer Levy, Mike Lewis, Luke Zettlemoyer, Veselin Stoyanov
Facebook AI

Abstract: Language model pretraining leads to significant performance gains but careful comparison between pretraining approaches is challenging. We present a replication study of BERT pretraining that measures the impact of many key hyperparameters and training data size. We find that BERT was significantly undertrained, and can match or exceed the performance of every model published after it.

1 Approach
RoBERTa is trained with dynamic masking, full-sentences without NSP loss, large mini-batches and a larger byte-level BPE vocabulary. Our best model establishes new state of the art on GLUE, RACE and SQuAD 2.0: 88.5 on GLUE, 90.2 F1 on SQuAD 2.0.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[3] Zhilin Yang, et al. XLNet: Generalized autoregressive pretraining for language understanding. NeurIPS, 2019.
[4] Li Dong, et al. Unified language model pre-training for natural language understanding and generation. NeurIPS, 2019.""",
    },
    "1910.10683v2.pdf": {
        "arxiv_id": "1910.10683", "version": "v2",
        "title": "Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer",
        "year": "2019", "authors": "Colin Raffel; Noam Shazeer; Adam Roberts; Katherine Lee; Sharan Narang; Michael Matena; Yanqi Zhou; Wei Li; Peter J. Liu",
        "text": """Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer (v2 Latest)
Colin Raffel, Noam Shazeer, Adam Roberts, Katherine Lee, Sharan Narang, Michael Matena, Yanqi Zhou, Wei Li, Peter J. Liu
Google Research

Abstract: Transfer learning, where a model is first pre-trained on a data-rich task before being fine-tuned on a downstream task, has emerged as a powerful technique in natural language processing. We introduce a unified framework that converts every language problem into a text-to-text format, and study what ingredients matter most in the pretraining objective.

1 The T5 Framework
We treat every NLP task as feeding the model text and training it to generate target text. Our largest model, T5-11B, with 11 billion parameters, achieves state of the art on many benchmarks including 89.7 F1 on SuperGLUE. Scaling up models and data leads to consistently better performance, though with diminishing returns.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[3] Zhilin Yang, et al. XLNet: Generalized autoregressive pretraining for language understanding. NeurIPS, 2019.
[4] Yinhan Liu, et al. RoBERTa: A robustly optimized BERT pretraining approach. arXiv:1907.11692, 2019.
[5] Mohammad Shoeybi, et al. Megatron-LM: Training multi-billion parameter language models using model parallelism. arXiv:1909.08053, 2019.""",
    },
    "1906.08237v3.pdf": {
        "arxiv_id": "1906.08237", "version": "v3",
        "title": "XLNet: Generalized Autoregressive Pretraining for Language Understanding",
        "year": "2019", "authors": "Zhilin Yang; Zihang Dai; Yiming Yang; Jaime Carbonell; Ruslan Salakhutdinov; Quoc V. Le",
        "text": """XLNet: Generalized Autoregressive Pretraining for Language Understanding (v3 Latest)
Zhilin Yang, Zihang Dai, Yiming Yang, Jaime Carbonell, Ruslan Salakhutdinov, Quoc V. Le
Carnegie Mellon University; Google Brain

Abstract: With the capability of modeling bidirectional contexts, denoising autoencoding based pretraining like BERT achieves better performance than pretraining approaches based on autoregressive language modeling. However, relying on corrupting the input with masks, BERT neglects dependency between the masked positions and suffers from a pretrain-finetune discrepancy. XLNet overcomes these limitations by maximizing the expected likelihood over all permutations of the input sequence.

1 Results
XLNet outperforms BERT on 20 tasks, often by a large margin. XLNet-Large reaches 90.9 F1 on SQuAD 2.0 and 89.8 on GLUE, and uses Transformer-XL as its backbone to model longer context.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Zihang Dai, et al. Transformer-XL: Attentive language models beyond a fixed-length context. ACL, 2019.
[3] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[4] Li Dong, et al. Unified language model pre-training for natural language understanding and generation. NeurIPS, 2019.""",
    },
    "1912.13314v3.pdf": {
        "arxiv_id": "1912.13314", "version": "v3",
        "title": "ELECTRA: Pre-training Text Encoders as Discriminators Rather Than Generators",
        "year": "2020", "authors": "Kevin Clark; Minh-Thang Luong; Quoc V. Le; Christopher D. Manning",
        "text": """ELECTRA: Pre-training Text Encoders as Discriminators Rather Than Generators (v3 Latest)
Kevin Clark, Minh-Thang Luong, Quoc V. Le, Christopher D. Manning
Stanford University; Google Brain

Abstract: Masked language modeling (MLM) pretraining methods such as BERT corrupt the input by replacing some tokens with [MASK] and then train a model to reconstruct the original tokens. We instead propose a more sample-efficient pretraining task called replaced token detection. Instead of masking the input, our method corrupts it by replacing some tokens with plausible alternatives sampled from a small generator network.

1 Efficiency
ELECTRA-Large outperforms BERT-Large on GLUE with only a quarter of the compute. The discriminative task allows the model to learn from all input positions rather than just the masked ones, making small ELECTRA models particularly strong: ELECTRA-Small trains in a single day on one GPU yet outperforms BERT-Base.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[3] Yinhan Liu, et al. RoBERTa: A robustly optimized BERT pretraining approach. arXiv:1907.11692, 2019.
[4] Zhilin Yang, et al. XLNet: Generalized autoregressive pretraining for language understanding. NeurIPS, 2019.""",
    },
    "2005.14165v4.pdf": {
        "arxiv_id": "2005.14165", "version": "v4",
        "title": "Language Models are Few-Shot Learners",
        "year": "2020", "authors": "Tom B. Brown; Benjamin Mann; Nick Ryder; Melanie Subbiah; Jared Kaplan; Prafulla Dhariwal; Arvind Neelakantan; Pranav Shyam; Girish Sastry; Amanda Askell; et al.",
        "text": """Language Models are Few-Shot Learners (v4 Latest)
Tom B. Brown, Benjamin Mann, Nick Ryder, Melanie Subbiah, Jared Kaplan, Prafulla Dhariwal, Arvind Neelakantan, Pranav Shyam, Girish Sastry, Amanda Askell, et al.
OpenAI

Abstract: Recent work has demonstrated substantial gains on many NLP tasks by pretraining on a large corpus of text followed by fine-tuning on a specific task. We show that scaling up language models greatly improves task-agnostic few-shot performance, sometimes even reaching competitiveness with prior fine-tuning approaches.

1 GPT-3
We train GPT-3, an autoregressive language model with 175 billion parameters, 10x more than any previous non-sparse language model, on 300 billion tokens. GPT-3 achieves strong performance on many NLP datasets, including translating between two languages with only a handful of training examples. Scaling laws show loss decreases as a power-law with model size, dataset size, and compute.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[3] Colin Raffel, et al. Exploring the limits of transfer learning with a unified text-to-text transformer. JMLR, 2020.
[4] Yinhan Liu, et al. RoBERTa: A robustly optimized BERT pretraining approach. arXiv:1907.11692, 2019.""",
    },
    "1909.11942v2.pdf": {
        "arxiv_id": "1909.11942", "version": "v2",
        "title": "ALBERT: A Lite BERT for Self-supervised Learning of Language Representations",
        "year": "2019", "authors": "Zhenzhong Lan; Mingda Chen; Sebastian Goodman; Kevin Gimpel; Piyush Sharma; Radu Soricut",
        "text": """ALBERT: A Lite BERT for Self-supervised Learning of Language Representations (v2 Latest)
Zhenzhong Lan, Mingda Chen, Sebastian Goodman, Kevin Gimpel, Piyush Sharma, Radu Soricut
Google Research; Toyota Technological Institute at Chicago

Abstract: Increasing model size when pretraining large language models often leads to better performance on downstream tasks. However, at some point further model increases become harder due to GPU memory limitations and longer training times. We present two parameter-reduction techniques to lower memory consumption and increase training speed.

1 Factorized Embedding + Cross-layer Sharing
ALBERT uses factorized embedding parameterization and cross-layer parameter sharing, reducing parameters 18x compared to BERT-Large while maintaining accuracy: ALBERT-xxlarge has 235 million parameters, 70% of BERT-Large, yet outperforms it on SQuAD v2.0 and RACE.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[3] Yinhan Liu, et al. RoBERTa: A robustly optimized BERT pretraining approach. arXiv:1907.11692, 2019.""",
    },
    "1910.01108v2.pdf": {
        "arxiv_id": "1910.01108", "version": "v2",
        "title": "DistilBERT, a distilled version of BERT: smaller, faster, cheaper and lighter",
        "year": "2019", "authors": "Victor Sanh; Lysandre Debut; Julien Chaumond; Thomas Wolf",
        "text": """DistilBERT, a distilled version of BERT: smaller, faster, cheaper and lighter (v2 Latest)
Victor Sanh, Lysandre Debut, Julien Chaumond, Thomas Wolf
Hugging Face

Abstract: As Transfer Learning from large-scale pre-trained models becomes more prevalent in Natural Language Processing, operating these large models in on-the-edge and/or under constrained computational training or inference budgets remains challenging. We propose a method to pre-train a smaller general-purpose language model, then fine-tune it on downstream tasks.

1 Knowledge Distillation
DistilBERT is a smaller language model distilled from BERT base: it has 40% fewer parameters, runs 60% faster while retaining 97% of BERT's language understanding capabilities, as measured on the GLUE benchmark. The student is trained with triple loss: language modeling, distillation and cosine embedding losses.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[3] Yinhan Liu, et al. RoBERTa: A robustly optimized BERT pretraining approach. arXiv:1907.11692, 2019.""",
    },
    "1910.13461v2.pdf": {
        "arxiv_id": "1910.13461", "version": "v2",
        "title": "BART: Denoising Sequence-to-Sequence Pre-training for Natural Language Generation, Translation, and Comprehension",
        "year": "2019", "authors": "Mike Lewis; Yinhan Liu; Naman Goyal; Marjan Ghazvininejad; Abdelrahman Mohamed; Omer Levy; Veselin Stoyanov; Luke Zettlemoyer",
        "text": """BART: Denoising Sequence-to-Sequence Pre-training for Natural Language Generation, Translation, and Comprehension (v2 Latest)
Mike Lewis, Yinhan Liu, Naman Goyal, Marjan Ghazvininejad, Abdelrahman Mohamed, Omer Levy, Veselin Stoyanov, Luke Zettlemoyer
Facebook AI

Abstract: We present BART, a denoising autoencoder for pretraining sequence-to-sequence models. BART works by corrupting text with an arbitrary noising function, and learning a model to reconstruct the original text. It uses a standard Transformer-based neural machine translation architecture.

1 Results
BART is particularly effective when fine tuned for text generation but also works well for comprehension tasks. It matches RoBERTa with comparable training resources on SQuAD and GLUE, and achieves new state of the art on abstractive dialogue, question answering and summarization tasks, including 44.16 ROUGE-L on XSum.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[3] Yinhan Liu, et al. RoBERTa: A robustly optimized BERT pretraining approach. arXiv:1907.11692, 2019.
[4] Colin Raffel, et al. Exploring the limits of transfer learning with a unified text-to-text transformer. JMLR, 2020.""",
    },
    "2006.03654v4.pdf": {
        "arxiv_id": "2006.03654", "version": "v4",
        "title": "DeBERTa: Decoding-enhanced BERT with Disentangled Attention",
        "year": "2020", "authors": "Pengcheng He; Xiaodong Liu; Jianfeng Gao; Weizhu Chen",
        "text": """DeBERTa: Decoding-enhanced BERT with Disentangled Attention (v4 Latest)
Pengcheng He, Xiaodong Liu, Jianfeng Gao, Weizhu Chen
Microsoft

Abstract: Recent progress in pre-trained neural language models has significantly improved the performance of many natural language processing tasks. In this paper we propose a new model architecture DeBERTa with two novel techniques: the disentangled attention mechanism and an enhanced mask decoder.

1 Results
DeBERTa-Large outperforms BERT-Large and RoBERTa-Large on a majority of NLU tasks: it achieves 90.7 on SuperGLUE and 93.1 F1 on SQuAD 2.0, surpassing human performance on SuperGLUE for the first time. Scaling DeBERTa to 1.5 billion parameters further improves results.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[3] Yinhan Liu, et al. RoBERTa: A robustly optimized BERT pretraining approach. arXiv:1907.11692, 2019.
[4] Kevin Clark, et al. ELECTRA: Pre-training text encoders as discriminators rather than generators. ICLR, 2020.""",
    },
    "1907.10529v2.pdf": {
        "arxiv_id": "1907.10529", "version": "v2",
        "title": "SpanBERT: Improving Pre-training by Representing and Predicting Spans",
        "year": "2019", "authors": "Mandar Joshi; Danqi Chen; Yinhan Liu; Daniel S. Weld; Luke Zettlemoyer; Omer Levy",
        "text": """SpanBERT: Improving Pre-training by Representing and Predicting Spans (v2 Latest)
Mandar Joshi, Danqi Chen, Yinhan Liu, Daniel S. Weld, Luke Zettlemoyer, Omer Levy
University of Washington; Facebook AI

Abstract: We present SpanBERT, a pre-training method that is designed to better represent and predict spans of text. Our approach extends BERT by masking contiguous random spans, rather than random tokens, and training the model to predict the entire masked span.

1 Results
SpanBERT outperforms BERT on span selection tasks such as question answering and coreference resolution: 94.6 F1 on SQuAD 1.1 and 79.6 F1 on OntoNotes coreference, and shows strong gains on TACRED relation extraction.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[3] Zhilin Yang, et al. XLNet: Generalized autoregressive pretraining for language understanding. NeurIPS, 2019.
[4] Yinhan Liu, et al. RoBERTa: A robustly optimized BERT pretraining approach. arXiv:1907.11692, 2019.""",
    },
    "1909.08053v4.pdf": {
        "arxiv_id": "1909.08053", "version": "v4",
        "title": "Megatron-LM: Training Multi-Billion Parameter Language Models Using Model Parallelism",
        "year": "2019", "authors": "Mohammad Shoeybi; Mostofa Patwary; Raul Puri; Patrick LeGresley; Jared Casper; Bryan Catanzaro",
        "text": """Megatron-LM: Training Multi-Billion Parameter Language Models Using Model Parallelism (v4 Latest)
Mohammad Shoeybi, Mostofa Patwary, Raul Puri, Patrick LeGresley, Jared Casper, Bryan Catanzaro
NVIDIA

Abstract: Training large transformer models is challenging due to memory constraints. We present Megatron-LM, a model parallelism approach that enables training transformers with billions of parameters by partitioning the attention and MLP layers across GPUs.

1 Model Parallelism
We split the hidden dimension of the feed-forward network and the heads of multi-head attention across devices, requiring only a few extra all-reduce operations. This approach scales linearly: we train an 8.3 billion parameter model on 512 GPUs, 24x larger than BERT-Large, reaching 76% of linear scaling efficiency. Megatron-LM paves the way for trillion-parameter models.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[3] Zhilin Yang, et al. XLNet: Generalized autoregressive pretraining for language understanding. NeurIPS, 2019.""",
    },
    "1905.03197v2.pdf": {
        "arxiv_id": "1905.03197", "version": "v2",
        "title": "Unified Language Model Pre-training for Natural Language Understanding and Generation",
        "year": "2019", "authors": "Li Dong; Nan Yang; Wenhui Wang; Furu Wei; Xiaodong Liu; Yu Wang; Jianfeng Gao; Ming Zhou; Hsiao-Wuen Hon",
        "text": """Unified Language Model Pre-training for Natural Language Understanding and Generation (v2 Latest)
Li Dong, Nan Yang, Wenhui Wang, Furu Wei, Xiaodong Liu, Yu Wang, Jianfeng Gao, Ming Zhou, Hsiao-Wuen Hon
Microsoft Research

Abstract: Pre-trained models like BERT use masked language modeling for understanding, but are not directly applicable to natural language generation. We propose UniLM, a unified pre-training objective that combines bidirectional, unidirectional and sequence-to-sequence prediction via different self-attention masks.

1 Results
UniLM is jointly pre-trained on a large corpus and can be fine-tuned for both understanding and generation. It achieves state of the art on GLUE, 89.5 on CNN/DailyMail summarization (ROUGE-L), and 3.21 perplexity on Question Generation.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[3] Zihang Dai, et al. Transformer-XL: Attentive language models beyond a fixed-length context. ACL, 2019.""",
    },
    "1901.02860v3.pdf": {
        "arxiv_id": "1901.02860", "version": "v3",
        "title": "Transformer-XL: Attentive Language Models Beyond a Fixed-Length Context",
        "year": "2019", "authors": "Zihang Dai; Zhilin Yang; Yiming Yang; Jaime Carbonell; Quoc V. Le; Ruslan Salakhutdinov",
        "text": """Transformer-XL: Attentive Language Models Beyond a Fixed-Length Context (v3 Latest)
Zihang Dai, Zhilin Yang, Yiming Yang, Jaime Carbonell, Quoc V. Le, Ruslan Salakhutdinov
Carnegie Mellon University; Google Brain

Abstract: Transformers have a potential of learning longer-term dependency, but are limited by a fixed-length context in the setting of language modeling. We propose Transformer-XL, a novel architecture that enables learning dependency beyond a fixed length without disrupting temporal coherence.

1 Segment-level Recurrence
Transformer-XL introduces a segment-level recurrence mechanism and a novel relative positional encoding. It learns dependency that is 80% longer than RNNs and 450% longer than vanilla Transformers, achieving state of the art on enwik8 and text8 character-level benchmarks. The model is also up to 1,800+ times faster than a vanilla Transformer during evaluation.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Sepp Hochreiter and Jurgen Schmidhuber. Long short-term memory. Neural Computation, 1997.""",
    },
    "2001.04451v2.pdf": {
        "arxiv_id": "2001.04451", "version": "v2",
        "title": "Reformer: The Efficient Transformer",
        "year": "2020", "authors": "Nikita Kitaev; Lukasz Kaiser; Anselm Levskaya",
        "text": """Reformer: The Efficient Transformer (v2 Latest)
Nikita Kitaev, Lukasz Kaiser, Anselm Levskaya
Google Research

Abstract: Large Transformer models routinely achieve state of the art results on a number of tasks but training these models can be prohibitively costly. We introduce two techniques to improve the efficiency of Transformers: replacing dot-product attention with locality-sensitive hashing attention, and using reversible residual layers.

1 Efficiency
Reformer reduces the complexity of attention from O(L^2) to O(L log L) and eliminates the need to store activations for backprop, allowing a single layer to run with dramatically reduced memory: we run a full attention layer for 64K length sequences on a single 16GB accelerator, and train a full 20-layer Reformer at up to 0.5 million tokens per second.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[3] Zihang Dai, et al. Transformer-XL: Attentive language models beyond a fixed-length context. ACL, 2019.""",
    },
    "2010.11929v2.pdf": {
        "arxiv_id": "2010.11929", "version": "v2",
        "title": "An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale",
        "year": "2020", "authors": "Alexey Dosovitskiy; Lucas Beyer; Alexander Kolesnikov; Dirk Weissenborn; Xiaohua Zhai; Thomas Unterthiner; Mostafa Dehghani; Matthias Minderer; Georg Heigold; Sylvain Gelly; Jakob Uszkoreit; Neil Houlsby",
        "text": """An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale (v2 Latest)
Alexey Dosovitskiy, Lucas Beyer, Alexander Kolesnikov, Dirk Weissenborn, Xiaohua Zhai, Thomas Unterthiner, Mostafa Dehghani, Matthias Minderer, Georg Heigold, Sylvain Gelly, Jakob Uszkoreit, Neil Houlsby
Google Research

Abstract: While the Transformer architecture has become the de-facto standard for natural language processing tasks, its applications to computer vision remain limited. We show that reliance on CNNs is not necessary: a pure transformer applied directly to sequences of image patches can perform very well on image classification tasks.

1 Vision Transformer
Vision Transformer (ViT) splits an image into fixed-size patches, linearly embeds each of them, adds position embeddings, and feeds the sequence to a standard Transformer encoder. When pre-trained on large amounts of data, ViT attains excellent results: it reaches 88.55% top-1 accuracy on ImageNet with JFT-300M pre-training, outperforming ResNet-based baselines while using substantially fewer compute resources.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.""",
    },
    "2103.00020v1.pdf": {
        "arxiv_id": "2103.00020", "version": "v1",
        "title": "Learning Transferable Visual Models From Natural Language Supervision",
        "year": "2021", "authors": "Alec Radford; Jong Wook Kim; Chris Hallacy; Aditya Ramesh; Gabriel Goh; Sandhini Agarwal; Girish Sastry; Amanda Askell; Pamela Mishkin; Jack Clark; et al.",
        "text": """Learning Transferable Visual Models From Natural Language Supervision (v1 Latest)
Alec Radford, Jong Wook Kim, Chris Hallacy, Aditya Ramesh, Gabriel Goh, Sandhini Agarwal, Girish Sastry, Amanda Askell, Pamela Mishkin, Jack Clark, et al.
OpenAI

Abstract: State-of-the-art computer vision systems are trained to predict a fixed set of predetermined object categories. This restricted form of supervision limits their generality and usability. We instead learn directly from raw text about images: CLIP is trained on 400 million image-text pairs to predict which caption goes with which image.

1 Zero-shot Transfer
CLIP jointly trains an image encoder and a text encoder to maximize the cosine similarity of correct image-text pairs. This simple pre-training task allows CLIP to perform robust zero-shot classification: it matches the accuracy of the original ResNet-50 on ImageNet without using any of the 1.28 million labeled training examples, and outperforms it on 26 of 27 tested datasets.

References
[1] Ashish Vaswani, et al. Attention is all you need. NeurIPS, 2017.
[2] Tom B. Brown, et al. Language models are few-shot learners. NeurIPS, 2020.
[3] Jacob Devlin, et al. BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL, 2019.
[4] Alexey Dosovitskiy, et al. An image is worth 16x16 words: Transformers for image recognition at scale. ICLR, 2021.""",
    },
}
