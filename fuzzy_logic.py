# fuzzy_logic.py
# FUZZY LOGIC: turn "how sure is the model" + "how many warning signs" into a
# risk level. In normal logic a link is 100% safe or 100% unsafe.
# In fuzzy logic it can be, for example, 0.7 "high risk" and 0.3 "medium risk".
# AI syllabus: Unit 4 - Fuzzy logic, Statistical reasoning.
#
# Steps: 1) fuzzification (numbers -> membership 0..1)
#        2) fuzzy rules (AND = min, OR = max)
#        3) defuzzification (back to one number 0..100)
#
# Run: python fuzzy_logic.py


def triangle(x, left, peak, right):
    """Membership of x in a triangle shape: 0 outside, 1 at the peak."""
    if x <= left or x >= right:
        return 1.0 if x == peak else 0.0
    if x <= peak:
        return (x - left) / (peak - left)
    return (right - x) / (right - peak)


def fuzzy_risk(phishing_chance, warning_signs):
    """phishing_chance: 0..1 from the model.  warning_signs: 0..7.
    Returns a risk score (0..100), a label, and the membership values."""
    # 1. Fuzzification
    chance = {
        "low": triangle(phishing_chance, -0.01, 0.0, 0.5),
        "medium": triangle(phishing_chance, 0.2, 0.5, 0.8),
        "high": triangle(phishing_chance, 0.5, 1.0, 1.01),
    }
    signs = {
        "few": triangle(warning_signs, -1, 0, 2),
        "some": triangle(warning_signs, 1, 2.5, 4),
        "many": triangle(warning_signs, 3, 7, 8),
    }

    # 2. Fuzzy rules (AND = min, OR = max)
    #    LOW    if chance is low AND signs are few or some
    #    MEDIUM if chance is medium, OR chance is low but there are many signs
    #    HIGH   if chance is high, OR chance is medium AND there are many signs
    risk = {
        "LOW": min(chance["low"], max(signs["few"], signs["some"])),
        "MEDIUM": max(chance["medium"], min(chance["low"], signs["many"])),
        "HIGH": max(chance["high"], min(chance["medium"], signs["many"])),
    }

    # 3. Defuzzification: weighted average of the centre of each risk level
    centres = {"LOW": 10, "MEDIUM": 50, "HIGH": 90}
    total = sum(risk.values())
    score = sum(risk[level] * centres[level] for level in risk) / total if total else 50
    label = max(risk, key=risk.get)
    return {"score": round(score, 1), "label": label,
            "chance_membership": {k: round(v, 2) for k, v in chance.items()},
            "signs_membership": {k: round(v, 2) for k, v in signs.items()},
            "risk_membership": {k: round(v, 2) for k, v in risk.items()}}


if __name__ == "__main__":
    for chance_value, sign_count in [(0.01, 0), (0.35, 1), (0.55, 2), (0.97, 4), (1.0, 1)]:
        result = fuzzy_risk(chance_value, sign_count)
        print(f"chance={chance_value:.2f}, signs={sign_count} -> risk {result['score']:5.1f} {result['label']:6}"
              f"  memberships {result['risk_membership']}")
