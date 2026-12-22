"""
CareerPath AI - recommendation engine (Level 2 Cosine Similarity code, moved out of the notebook).

The logic is the same as in CareerPath_AI_Level2_Cosine.ipynb. The only changes:
  * print() calls were replaced by return values, so the web app can show them;
  * everything is loaded once when this file is imported;
  * get_recommendations() was added as the single entry point for app.py.
"""
import os
import difflib

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "career_dataset.csv")

# ----------------------------------------------------------------------------
# 1. Load, clean and validate the O*NET dataset (Level 1, cells 4-6)
# ----------------------------------------------------------------------------
SKILL_GROUPS = ["Essential Skill", "Transferable Skill", "Knowledge", "Software Skill"]
SHORT_GROUP = {"Essential Skill": "Essential", "Transferable Skill": "Transferable",
               "Knowledge": "Knowledge", "Software Skill": "Software"}

raw = pd.read_csv(DATA_PATH)
df = raw.copy()
for col in ["onet_code", "career", "skill_name", "skill_type", "skill_group", "onet_name"]:
    df[col] = df[col].astype(str).str.strip()
df = df.drop_duplicates().dropna(subset=["skill_name", "required_level", "weight"])
assert set(df["skill_group"]) == set(SKILL_GROUPS), "Unexpected skill groups in the dataset"

# ----------------------------------------------------------------------------
# 2. Lookup tables (Level 1, cell 7 and 9)
# ----------------------------------------------------------------------------
interest_cols = [c for c in df.columns if c.startswith("interest_")]
career_table = (df[["onet_code", "career"]].drop_duplicates()
                .rename(columns={"career": "title"}).sort_values("onet_code").reset_index(drop=True))
interest_table = (df.drop_duplicates("onet_code").set_index("onet_code")[interest_cols]
                  .rename(columns=lambda c: c.replace("interest_", "").capitalize()))
typical_education = (df.drop_duplicates("onet_code").set_index("onet_code")["typical_education_category"]
                     .dropna().astype(int).to_dict())
career_skills = df.reset_index(drop=True)
reqs_by_career = {code: grp for code, grp in career_skills.groupby("onet_code")}
skill_catalog = (career_skills[["skill_name", "skill_type", "skill_group", "onet_name"]]
                 .drop_duplicates().sort_values(["skill_group", "skill_name"]).reset_index(drop=True))

# ----------------------------------------------------------------------------
# 3. Student profile (Level 1, cell 10 - the input widgets now live in app.py)
# ----------------------------------------------------------------------------
EDUCATION_MENU = {   # menu number -> (label, O*NET education category 1-12)
    "1": ("High school diploma", 2),
    "2": ("Some college / currently studying", 4),
    "3": ("Associate degree", 5),
    "4": ("Bachelor's degree", 6),
    "5": ("Master's degree", 8),
    "6": ("Doctoral degree", 11),
}
INTEREST_MENU = {
    "1": ("Realistic",     "hands-on work with tools, machines, hardware"),
    "2": ("Investigative", "research, analysis, solving hard problems"),
    "3": ("Artistic",      "design, creativity, original ideas"),
    "4": ("Social",        "helping, teaching, working with people"),
    "5": ("Enterprising",  "leading, persuading, business decisions"),
    "6": ("Conventional",  "organised data, detail, clear procedures"),
}

lower_to_name = {n.lower(): n for n in skill_catalog["skill_name"]}
onet_to_names = skill_catalog.groupby(skill_catalog["onet_name"].str.lower())["skill_name"].apply(list).to_dict()


def find_skill(text):
    key = text.strip().lower()
    if key in lower_to_name:
        return [lower_to_name[key]], None
    if key in onet_to_names:
        names = onet_to_names[key]
        note = f"'{text}' is both a skill and a knowledge area - rating applied to both" if len(names) > 1 else None
        return names, note
    close = difflib.get_close_matches(key, list(lower_to_name), n=3, cutoff=0.6)
    hint = " - did you mean: " + ", ".join(lower_to_name[c] for c in close) + "?" if close else ""
    return [], f"'{text}' is not in the skill catalog{hint}"


def parse_skill_lines(lines):
    skills, warnings = {}, []
    for line in lines:
        if ":" not in line:
            warnings.append(f"'{line}' ignored - use the format  Skill: level")
            continue
        name_text, level_text = line.rsplit(":", 1)
        try:
            level = float(level_text.strip())
        except ValueError:
            warnings.append(f"'{line}' ignored - proficiency must be a number from 1 to 5")
            continue
        if not 1 <= level <= 5:
            warnings.append(f"'{line}' ignored - proficiency must be between 1 and 5")
            continue
        names, warn = find_skill(name_text)
        if warn:
            warnings.append(warn)
        for n in names:
            skills[n] = level
    return skills, warnings


def build_student_profile(education_key=None, skill_lines=None, interest_keys=None):
    skills, warnings = parse_skill_lines(skill_lines or [])
    edu_label, edu_cat = EDUCATION_MENU.get(str(education_key), (None, None))
    if education_key not in (None, "") and edu_cat is None:
        warnings.append(f"Education choice '{education_key}' is not in the menu - education ignored")
    interests = []
    for k in (interest_keys or []):
        if str(k) in INTEREST_MENU:
            interests.append(INTEREST_MENU[str(k)][0])
        else:
            warnings.append(f"Interest choice '{k}' is not in the menu - ignored")
    return {"education": edu_label, "education_category": edu_cat, "skills": skills,
            "interests": interests, "warnings": warnings}


# ----------------------------------------------------------------------------
# 4. Feature vectors (Level 2, cell 11)
# ----------------------------------------------------------------------------
BLOCKS = SKILL_GROUPS + ["Interests"]
block_features = {g: sorted(skill_catalog.loc[skill_catalog["skill_group"] == g, "skill_name"]) for g in SKILL_GROUPS}
block_features["Interests"] = list(interest_table.columns)

codes = list(career_table["onet_code"])
career_matrix = {}
for g in SKILL_GROUPS:
    sub = career_skills[career_skills["skill_group"] == g]
    career_matrix[g] = (sub.pivot_table(index="onet_code", columns="skill_name", values="required_level")
                        .reindex(index=codes, columns=block_features[g]).fillna(0.0))     # 0 = not required
career_matrix["Interests"] = interest_table.reindex(index=codes, columns=block_features["Interests"])


def student_vectors(student):
    vecs = {g: np.array([student["skills"].get(f, 0.0) for f in block_features[g]]) for g in SKILL_GROUPS}
    vecs["Interests"] = np.array([1.0 if f in student["interests"] else 0.0 for f in block_features["Interests"]])
    return vecs


# ----------------------------------------------------------------------------
# 5. Cosine Similarity scoring (Level 2, cell 12)
# ----------------------------------------------------------------------------
BLOCK_WEIGHTS = {"Essential Skill": 0.15, "Transferable Skill": 0.15, "Knowledge": 0.20,
                 "Software Skill": 0.20, "Interests": 0.15}
W_EDUCATION = 0.15
MATCH_CUTOFF = 0.6      # credit at or above this = "matching skill"


def block_similarities(student):
    """Cosine similarity student-vs-every-career for each block. NaN = undefined."""
    vecs, table = student_vectors(student), {}
    for b in BLOCKS:
        s, M = vecs[b].reshape(1, -1), career_matrix[b]
        if not s.any():                                    # student gave nothing in this block
            table[b] = pd.Series(np.nan, index=M.index)
            continue
        sim = cosine_similarity(s, M.values)[0]            # <-- the Cosine Similarity step
        sim = np.where(M.values.any(axis=1), sim, np.nan)  # career has nothing in this block
        table[b] = pd.Series(sim, index=M.index)
    return pd.DataFrame(table)


def skill_gaps(reqs, student_skills):
    matched, missing = [], []
    for r in reqs.itertuples():
        level = student_skills.get(r.skill_name, 0)
        credit = min(level / r.required_level, 1.0)
        item = {"skill_name": r.skill_name, "skill_group": r.skill_group, "weight": r.weight,
                "student_level": level, "required_level": r.required_level, "credit": credit}
        (matched if credit >= MATCH_CUTOFF else missing).append(item)
    matched.sort(key=lambda x: -x["weight"])
    missing.sort(key=lambda x: -(x["weight"] * (1 - x["credit"])))      # biggest gap first
    return matched, missing


def education_component(code, student_category):
    career_cat = typical_education.get(code)
    if student_category is None or career_cat is None:
        return None
    return min(student_category / career_cat, 1.0)


def score_all_careers(student):
    sims = block_similarities(student)
    results = []
    for r in career_table.itertuples():
        row = sims.loc[r.onet_code]
        parts = [(BLOCK_WEIGHTS[b], row[b]) for b in BLOCKS]
        edu = education_component(r.onet_code, student["education_category"])
        parts.append((W_EDUCATION, edu if edu is not None else np.nan))
        has_skill_block = any(not pd.isna(row[g]) for g in SKILL_GROUPS)
        usable = [(w, v) for w, v in parts if not pd.isna(v)]
        reqs = reqs_by_career.get(r.onet_code)
        res = {"onet_code": r.onet_code, "title": r.title, "score": None, "blocks": row.to_dict(),
               "education_score": edu, "matched": [], "missing": [], "n_required": 0, "note": ""}
        if reqs is None or len(reqs) == 0 or not has_skill_block:
            res["note"] = "No usable skill information - career not scored"
        else:
            res["score"] = sum(w * v for w, v in usable) / sum(w for w, _ in usable)   # 0-1
            res["matched"], res["missing"] = skill_gaps(reqs, student["skills"])
            res["n_required"] = len(res["matched"]) + len(res["missing"])
        results.append(res)
    return results


# ----------------------------------------------------------------------------
# 6. Ranking and explanations (Level 2, cells 13-14)
# ----------------------------------------------------------------------------
def rank_careers(student):
    """Returns scored careers, best first. Empty list if the student has no valid skills."""
    if not student["skills"]:
        return []
    results = score_all_careers(student)
    scored = sorted([r for r in results if r["score"] is not None], key=lambda r: -r["score"])
    unscored = [r for r in results if r["score"] is None]
    return scored + unscored


def top_n(results, n=5):
    return [r for r in results if r["score"] is not None][:n]


def tag(item):
    return f"{item['skill_name']} [{SHORT_GROUP.get(item['skill_group'], item['skill_group'])}]"


def explain(r, student):
    plain = lambda n: n.replace(" (skill)", "").replace(" (knowledge)", "")
    parts = []
    top_match = list(dict.fromkeys(plain(m["skill_name"]) for m in r["matched"] if m["student_level"] > 0))[:3]
    parts.append(f"Your {', '.join(top_match)} overlap with what this career needs." if top_match
                 else "You do not yet cover many of this career's key requirements.")
    skill_blocks = {b: v for b, v in r["blocks"].items() if b in SKILL_GROUPS and not pd.isna(v)}
    if skill_blocks:
        best = max(skill_blocks, key=skill_blocks.get)
        parts.append(f"Closest group: {best} (cosine {skill_blocks[best]:.2f}).")
    parts.append(f"You reach the required level in {len(r['matched'])} of {r['n_required']} items.")
    if r["missing"]:
        parts.append(f"Biggest gaps: {', '.join(m['skill_name'] for m in r['missing'][:2])}.")
    iv = r["blocks"].get("Interests")
    if iv is not None and not pd.isna(iv):
        parts.append(f"Your interests ({', '.join(student['interests'])}) have interest similarity {iv:.2f} with this career.")
    if r["education_score"] is not None:
        parts.append("Your education level meets the usual requirement." if r["education_score"] >= 1
                     else "This career usually needs a higher education level than yours.")
    return " ".join(parts)


# ----------------------------------------------------------------------------
# 7. Single entry point used by the web app (NEW)
# ----------------------------------------------------------------------------
def get_recommendations(education_key, skill_levels, interest_keys, n=5):
    """
    education_key : "1".."6" or None (keys of EDUCATION_MENU)
    skill_levels  : {"Python": 4, ...}  (catalog skill name -> proficiency 1-5)
    interest_keys : ["2", "6"]          (keys of INTEREST_MENU)
    Returns (student_profile, top_n_results). The list is empty if no valid skills were given.
    """
    lines = [f"{name}: {level}" for name, level in skill_levels.items()]
    student = build_student_profile(education_key, lines, interest_keys)
    return student, top_n(rank_careers(student), n)
