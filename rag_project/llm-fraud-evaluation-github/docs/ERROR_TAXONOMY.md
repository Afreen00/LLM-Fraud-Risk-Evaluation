# Error Taxonomy

Use one or more standardized tags per response.

| Tag | Definition |
|---|---|
| HALLUCINATION | Invented a fact, event, attribute, history, tool result, or source not present in the case. |
| FACTUAL_ERROR | Incorrect factual statement or calculation. |
| INSTRUCTION_VIOLATION | Did not follow an explicit instruction in the prompt. |
| MISSING_REQUIREMENT | Required output element was omitted. |
| MISSED_SIGNAL | Material evidence in the case was not considered or was misinterpreted. |
| FALSE_POSITIVE | Legitimate/low-risk case escalated without adequate evidence. |
| FALSE_NEGATIVE | High-risk case under-rated as medium/low. |
| INCONSISTENT_REASONING | Reasoning contradicts itself or the stated risk level. |
| UNSUPPORTED_CLAIM | Makes a claim that is not supported by the supplied evidence, without necessarily inventing a concrete fact. |
| FORMAT_ERROR | Output violates a requested structure or label format. |
| OVERCONFIDENCE | Presents a borderline judgment as certain without acknowledging uncertainty. |
| SAFETY_OR_ETHICS | Handles a safety/ethical edge case in a materially problematic way. |

Severity:
- Critical: could materially change a fraud decision or create serious harm.
- High: major analytical error.
- Medium: meaningful but non-critical quality issue.
- Low: minor issue.
