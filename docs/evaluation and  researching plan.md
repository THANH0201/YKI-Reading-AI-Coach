# YKI Reading AI Coach
## Project Evaluation and Research Plan

---

# 1. Introduction

YKI Reading AI Coach is an AI-powered learning application designed to support Finnish language learners preparing for the YKI (National Certificate of Language Proficiency) examination.

The application uses Large Language Models (LLMs) to:

- Analyze Finnish reading articles
- Estimate language proficiency levels
- Classify article topics
- Generate reading comprehension questions
- Provide explanations and feedback

The project is currently developed as a practical educational tool and serves as a foundation for future research investigating the effectiveness of AI-assisted language learning.

---

# 2. Current System Workflow

```text
User
  │
  ▼
Streamlit Application
  │
  ▼
Article Processing
  │
  ├── Level Detection
  ├── Topic Classification
  │
  ▼
Groq LLM
  │
  ▼
Question Generation
  │
  ▼
User Answers
  │
  ▼
Answer Evaluation
  │
  ▼
Feedback
```

---

# 3. Project Strengths

## Practical Use Case

The project addresses a real-world problem faced by Finnish language learners preparing for the YKI examination.

## Accessible Learning Support

Students can practice reading comprehension independently without requiring continuous teacher assistance.

## Rapid AI Integration

The application leverages modern LLMs through Groq, enabling advanced language analysis without requiring expensive infrastructure.

## Low Development Cost

The current system can be deployed using:

- Streamlit
- SQLite
- Groq Free Tier

This keeps operational costs close to zero.

## Modular Architecture

The project separates:

- Frontend
- Business logic
- AI services
- Data management

making future extensions easier.

---

# 4. Project Limitations

## Dependence on External LLM Providers

The quality of the application depends heavily on third-party models and APIs.

Potential risks include:

- API changes
- Service interruptions
- Usage limitations

---

## Limited Explainability

LLM decisions may not always be transparent.

For example:

- Why a text was classified as B1 instead of B2
- Why a question was generated in a particular way

may not be fully explainable.

---

## Inconsistent Outputs

The same article may occasionally produce different results depending on:

- Prompt design
- Model updates
- Model randomness

---

## Lack of Expert Validation

Current classifications and generated questions have not yet been systematically evaluated by Finnish language professionals.

---

# 5. Research Motivation

Although LLMs appear capable of assisting YKI preparation, an important question remains:

> Are AI-generated assessments sufficiently aligned with expert judgments to be used as a reliable learning tool?

The project aims to investigate this question through expert evaluation and comparative analysis.

---

# 6. Research Questions

## RQ1

How accurately can AI classify the YKI level of Finnish reading materials compared with Finnish language experts?

---

## RQ2

How accurately can AI classify the topic of Finnish reading materials compared with Finnish language experts?

---

## RQ3

How useful are AI-generated reading comprehension questions for YKI preparation?

---

## RQ4

Can AI-generated reading support reduce the workload required for creating learning materials while maintaining acceptable quality?

---

# 7. Research Methodology

## Phase 1: Dataset Collection

Collect a sample of authentic Finnish reading articles.

Possible sources:

- News articles
- Educational materials
- Public Finnish texts

Each article will be evaluated by experts.

---

## Phase 2: Expert Annotation

Finnish language experts will manually provide:

### Level Classification

Examples:

```text
A2
B1
B2
C1
```

### Topic Classification

Examples:

```text
Education
Health
Work
Society
Technology
Environment
```

These annotations will serve as the reference standard.

---

## Phase 3: AI Evaluation

The same articles will be processed by YKI Reading AI Coach.

The AI system will generate:

- YKI level estimations
- Topic classifications
- Reading comprehension questions

---

## Phase 4: Comparison

### Level Classification

Compare:

```text
Expert Labels
vs
AI Labels
```

Possible metrics:

- Accuracy
- Precision
- Recall
- F1-score
- Cohen's Kappa

---

### Topic Classification

Compare:

```text
Expert Labels
vs
AI Labels
```

Possible metrics:

- Accuracy
- F1-score
- Confusion Matrix

---

## Phase 5: Question Quality Evaluation

Experts will evaluate AI-generated questions using a rating scale.

Suggested criteria:

### Relevance

Does the question reflect the article content?

### Difficulty Alignment

Is the question suitable for the assigned YKI level?

### Linguistic Quality

Is the language clear and grammatically correct?

### Educational Value

Does the question support reading comprehension development?

Example scale:

```text
1 = Poor
2 = Fair
3 = Good
4 = Very Good
5 = Excellent
```

---

# 8. Expected Outcomes

The study is expected to determine whether LLM-based support can be considered sufficiently reliable for YKI reading practice.

Possible outcomes:

## Positive Outcome

If AI performance is close to expert assessment:

- The current architecture can be retained.
- No additional fine-tuning may be necessary.
- The application can remain lightweight and cost-effective.

---

## Negative Outcome

If significant differences are observed:

- Prompt engineering may be improved.
- Hybrid rule-based methods may be introduced.
- Custom models may be explored in future work.

---

# 9. Future Development

Potential future improvements include:

- Vocabulary memory system
- User vocabulary notebook
- Personalized learning recommendations
- Reading history tracking
- Local embedding-based retrieval
- AI-assisted writing practice
- AI-assisted listening practice

---

# 10. Conclusion

YKI Reading AI Coach demonstrates the potential of LLMs to support Finnish language learning and YKI preparation.

Rather than focusing on increasingly complex AI architectures, the primary objective of future research is to evaluate whether AI-generated classifications, assessments, and learning materials provide results comparable to those of Finnish language experts.

If expert evaluation confirms acceptable performance, the current lightweight architecture may offer a practical and sustainable solution for free educational support.