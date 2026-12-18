# AI and LLMs
## What is an LLM
A large language model is a neural network trained on huge text corpora to predict the next token. Transformer architecture with self-attention lets it model long-range context. Examples of tasks: chat, summarisation, code generation.
## What is RAG
Retrieval augmented generation retrieves relevant documents first, then grounds the model answer in them with citations. RAG reduces hallucination and lets the system use private or fresh data without retraining.
## What is an AI agent
An AI agent plans steps, calls tools such as search, calculators or APIs, observes results, and loops until the task is done. The ReAct pattern interleaves reasoning traces with actions and observations.
## Prompt engineering
Clear instructions, examples (few-shot), role setting, output format constraints and step-by-step reasoning requests improve LLM output quality. Evaluate prompts with test cases, not vibes.
## Embeddings and vector search
Embeddings map text to vectors where similar meanings are close. Vector search finds nearest neighbours by cosine similarity, powering semantic search and RAG retrieval.
## Hallucination
Hallucination is when a model states false things confidently. Mitigations: retrieval grounding, citations, abstention when evidence is weak, evaluation harnesses and human review for high-stakes use.
## Fine tuning vs prompting
Prompting changes behaviour at inference time with no training. Fine-tuning updates model weights on examples. Start with prompting and RAG; fine-tune when behaviour must be baked in and data is ready.
