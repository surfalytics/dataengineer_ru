"""Entity resolution: связываем один и тот же пациент в трёх системах."""
from difflib import SequenceMatcher

EHR = [("12345", "Jane Smith", "1987-03-14", "4821"),
       ("12400", "Maria Lopez", "1975-05-05", "1111"),
       ("12501", "John Doe", "1990-01-02", "")]
OTHERS = [("claims", "XYZ-789", "Jane Smith", "1987-03-14", "4821"),
          ("pacs", "JSMITH_1987", "Smith, Jane", "1987-03-14", ""),
          ("claims", "XYZ-555", "Maria Lopes", "1975-05-05", ""),
          ("pacs", "DOE_J", "J. Doe", "1990-01-02", ""),
          ("claims", "XYZ-901", "Peter Kim", "1982-11-30", "")]


def norm(name):
    """'Smith, Jane' и 'Jane Smith' дают одну строку."""
    return " ".join(sorted(name.lower().replace(",", "").replace(".", "").split()))


def match(other):
    _, _, name, dob, ssn = other
    for ehr_id, e_name, e_dob, e_ssn in EHR:               # 1. точные правила
        if ssn and ssn == e_ssn and dob == e_dob:
            return ehr_id, "rule", 1.0
    scored = [(SequenceMatcher(None, norm(name), norm(e[1])).ratio(), e[0], e[2]) for e in EHR]
    score, ehr_id, e_dob = max(scored)                       # 2. похожесть имени
    if score >= 0.85 and dob == e_dob:
        return ehr_id, "fuzzy", round(score, 2)
    if score >= 0.6:
        return ehr_id, "human queue", round(score, 2)        # 3. спорный случай человеку
    return None, "new person", round(score, 2)


for other in OTHERS:
    ehr_id, how, score = match(other)
    print(f"{other[0]:<7}{other[1]:<13}-> {ehr_id or '-':<6} {how:<12} {score}")
