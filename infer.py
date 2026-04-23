import pandas as pd
import medspacy
from pathlib import Path

# =======================
# CONFIG
# =======================
RULES_FILE = Path("stroke_rules.xlsx")
STROKE_LABEL = "STROKE"
LOCATION_LABEL = "LOCATION"

# =======================
# LOAD EXCEL RULES (ONCE)
# =======================
df = pd.read_excel(RULES_FILE).fillna("")
df.columns = [c.strip().upper() for c in df.columns]

for col in df.columns:
    df[col] = df[col].astype(str).str.lower().str.strip()

# =======================
# LOAD MEDSPACY PIPELINE
# =======================
nlp = medspacy.load(enable=["sentencizer"])

# =======================
# ENTITY RULER (CRITICAL FIXES)
# =======================
if "stroke_ruler" not in nlp.pipe_names:
    ruler = nlp.add_pipe(
        "entity_ruler",
        name="stroke_ruler",
        before="medspacy_context",   # IMPORTANT
        config={"overwrite_ents": True}
    )

    patterns = []

    for col in df.columns:
        label = col.strip().upper()

        for term in df[col].unique():
            term = term.strip().lower()
            if not term:
                continue

            tokens = term.split()

            # Base pattern
            patterns.append({
                "label": label,
                "pattern": [{"LOWER": t} for t in tokens]
            })

            # Simple plural handling: infarct -> infarcts
            last = tokens[-1]
            if last.endswith("t"):
                plural_tokens = tokens[:-1] + [last + "s"]
                patterns.append({
                    "label": label,
                    "pattern": [{"LOWER": t} for t in plural_tokens]
                })

    ruler.add_patterns(patterns)

# =======================
# INFERENCE FUNCTION
# =======================
def detect_stroke_and_evidence(text, max_evidence=5):
    if not isinstance(text, str) or not text.strip():
        return {
            "stroke": False,
            "evidence_count": 0,
            "evidence": [],
            "location": [],
            "method": "Rule based-driven"
        }

    doc = nlp(text)

    stroke_positive = False
    evidence = set()          # ✅ deduplicate
    locations = set()

    for ent in doc.ents:
        negated = getattr(ent._, "is_negated", False)
        sent = ent.sent.text.strip()

        if ent.label_ == STROKE_LABEL and not negated:
            stroke_positive = True
            evidence.add(sent)

        if ent.label_ == LOCATION_LABEL and not negated:
            locations.add(ent.text)

        # Optional fallback
        if "distribution" in sent.lower():
            locations.add("vascular distribution")

    evidence_list = list(evidence)

    return {
        "stroke": stroke_positive,
        "evidence_count": min(len(evidence_list), max_evidence),
        "evidence": evidence_list[:max_evidence],
        "location": sorted(locations),
        "method": "Rule based-driven"
    }

