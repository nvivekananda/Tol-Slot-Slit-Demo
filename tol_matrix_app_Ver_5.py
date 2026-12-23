### tol_matrix_app_Ver_5.py    23rd dec 2026   5-20 pm
import streamlit as st
import pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo

st.set_page_config(page_title="Tolkāppiyam Slot Matrix Engine v5.0", layout="wide")

_SCRIPT_OFFSETS = {"tamil": 0x0B80, "telugu": 0x0C00, "kannada": 0x0C80, "malayalam": 0x0D00}
_IND_VOWELS = {
    0x05: "a", 0x06: "ā", 0x07: "i", 0x08: "ī", 0x09: "u", 0x0A: "ū",
    0x0B: "ṛ", 0x0C: "ḷ", 0x0E: "e", 0x0F: "ē", 0x10: "ai", 0x12: "o", 0x13: "ō", 0x14: "au",
}
_DEP_VOWELS = {
    0x3E: "ā", 0x3F: "i", 0x40: "ī", 0x41: "u", 0x42: "ū",
    0x43: "ṛ", 0x44: "ṝ", 0x46: "e", 0x47: "ē", 0x48: "ai", 0x4A: "o", 0x4B: "ō", 0x4C: "au", 0x57: "au",
}
_CONSONANTS = {
    0x15: "k", 0x16: "kh", 0x17: "g", 0x18: "gh", 0x19: "ṅ",
    0x1A: "c", 0x1B: "ch", 0x1C: "j", 0x1D: "jh", 0x1E: "ñ",
    0x1F: "ṭ", 0x20: "ṭh", 0x21: "ḍ", 0x22: "ḍh", 0x23: "ṇ",
    0x24: "t", 0x25: "th", 0x26: "d", 0x27: "dh", 0x28: "n", 0x29: "ṉ",
    0x2A: "p", 0x2B: "ph", 0x2C: "b", 0x2D: "bh", 0x2E: "m",
    0x2F: "y", 0x30: "r", 0x31: "ṟ", 0x32: "l", 0x33: "ḷ", 0x34: "ḻ",
    0x35: "v", 0x36: "ś", 0x37: "ṣ", 0x38: "s", 0x39: "h",
}
_SIGNS = {0x02: "ṃ", 0x03: "ḥ", 0x3C: ""}

def get_iso_transliteration(text: str, script_name: str) -> str:
    """Lossless, zero-dependency Dravidian Unicode -> ISO 15919 transliterator."""
    base = _SCRIPT_OFFSETS.get(script_name.strip().lower())
    if not base or not text:
        return text
    out, i, n = [], 0, len(text)
    while i < n:
        off = ord(text[i]) - base
        if off in _CONSONANTS:
            cons = _CONSONANTS[off]
            nxt = ord(text[i + 1]) - base if i + 1 < n else -1
            if nxt == 0x4D:
                out.append(cons + ("ŭ" if base == 0x0D00 and (i + 2 == n or text[i + 2] in " .,") else ""))
                i += 2
            elif nxt in _DEP_VOWELS:
                out.append(cons + _DEP_VOWELS[nxt])
                i += 2
            else:
                out.append(cons + "a")
                i += 1
        elif off in _IND_VOWELS:
            out.append(_IND_VOWELS[off])
            i += 1
        elif off in _SIGNS:
            out.append(_SIGNS[off])
            i += 1
        elif off == 0x4E and base == 0x0D00:
            out.append("r")
            i += 1
        else:
            out.append(text[i])
            i += 1
    return "".join(out)
### step 1B

TOL_SLOT_DICTIONARY = {
    "subject_adjectives": {
        "Experienced / Skilled": {
            "tamil": {"native": "அனுபவம் வாய்ந்த", "gloss": "experience-ACC possess-PAST.RP"},
            "kannada": {"native": "ಅನುಭವಿ", "gloss": "experience-ADJ"},
            "telugu": {"native": "అనుభవజ్ఞురాలైన", "gloss": "experience-possessor.FEM-ADJ"},
            "malayalam": {"native": "പരിചയസമ്പന്നയായ", "gloss": "experience-wealthy-FEM.ADJ"},
            "english": "An experienced"
        },
        "Good / Virtuous": {
            "tamil": {"native": "ஒரு சிறந்த", "gloss": "one eminent-RP"},
            "kannada": {"native": "ಒಬ್ಬ ಉತ್ತಮ", "gloss": "one.HUM virtuous-ADJ"},
            "telugu": {"native": "ఒక మంచి", "gloss": "one good-ADJ"},
            "malayalam": {"native": "ഒരു മികച്ച", "gloss": "one excellent-ADJ"},
            "english": "A good"
        },
        "Young / Energetic": {
            "tamil": {"native": "இளமையான", "gloss": "youth-ADJ"},
            "kannada": {"native": "ಯುವ", "gloss": "youth-ADJ"},
            "telugu": {"native": "యువ", "gloss": "youth-ADJ"},
            "malayalam": {"native": "യുവ", "gloss": "youth-ADJ"},
            "english": "A young"
        }
    },
    "subjects": {
        "Danseuse (Female)": {
            "tamil": {"native": "பெண் நடனக் கலைஞர்", "gloss": "female dance-GEN artist.NOM"},
            "kannada": {"native": "ನೃತ್ಯಗಾರ್ತಿಯೊಬ್ಬರು", "gloss": "dancer-FEM-INDEF.NOM"},
            "telugu": {"native": "నర్తకి", "gloss": "danseuse.FEM.NOM"},
            "malayalam": {"native": "നർത്തകി", "gloss": "danseuse.FEM.NOM"},
            "english": "danseuse"
        },
        "Teacher": {
            "tamil": {"native": "ஆசிரியர்", "gloss": "teacher.HON.NOM"},
            "kannada": {"native": "ಶಿಕ್ಷಕರೊಬ್ಬರು", "gloss": "teacher-HON-INDEF.NOM"},
            "telugu": {"native": "ఉపాధ్యాయుడు", "gloss": "teacher-MASC.NOM"},
            "malayalam": {"native": "അധ്യാപകൻ", "gloss": "teacher-MASC.NOM"},
            "english": "teacher"
        },
        "Scholar": {
            "tamil": {"native": "அறிஞர்", "gloss": "scholar.HON.NOM"},
            "kannada": {"native": "ವಿದ್ವಾಂಸರೊಬ್ಬರು", "gloss": "scholar-HON-INDEF.NOM"},
            "telugu": {"native": "పండితుడు", "gloss": "scholar-MASC.NOM"},
            "malayalam": {"native": "പണ്ഡിതൻ", "gloss": "scholar-MASC.NOM"},
            "english": "scholar"
        }
    },
    "indirect_objects": {
        "Girls / Young Women": {
            "tamil": {"native": "பெண்களுக்குப்", "gloss": "woman-PL-DAT"},
            "kannada": {"native": "ಬಾಲಕಿಯರಿಗೆ", "gloss": "girl-PL-DAT"},
            "telugu": {"native": "అమ్మాయిలకు", "gloss": "girl-PL-DAT"},
            "malayalam": {"native": "പെൺകുട്ടികളെ", "gloss": "girl-PL-ACC/DAT"},
            "english": "to the girls"
        },
        "Boys / Students": {
            "tamil": {"native": "மாணவர்களுக்குப்", "gloss": "student-PL-DAT"},
            "kannada": {"native": "ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ", "gloss": "student-PL-DAT"},
            "telugu": {"native": "విద్యార్థులకు", "gloss": "student-PL-DAT"},
            "malayalam": {"native": "വിദ്യാർത്ഥികളെ", "gloss": "student-PL-ACC/DAT"},
            "english": "to the boys"
        },
        "Children": {
            "tamil": {"native": "குழந்தைகளுக்குப்", "gloss": "child-PL-DAT"},
            "kannada": {"native": "ಮಕ್ಕಳಿಗೆ", "gloss": "child-PL-DAT"},
            "telugu": {"native": "పిల్లలకు", "gloss": "child-PL-DAT"},
            "malayalam": {"native": "കുട്ടികളെ", "gloss": "child-PL-ACC/DAT"},
            "english": "to the children"
        }
    },
#### srep 1 c
    "object_adjectives": {
        "New": {
            "tamil": {"native": "புதிய", "gloss": "new-ADJ"},
            "kannada": {"native": "ಹೊಸ", "gloss": "new-ADJ"},
            "telugu": {"native": "కొత్త", "gloss": "new-ADJ"},
            "malayalam": {"native": "പുതിയ", "gloss": "new-ADJ"},
            "english": "new"
        },
        "Complex / Advanced": {
            "tamil": {"native": "சிக்கலான", "gloss": "complex-ADJ"},
            "kannada": {"native": "ಸಂಕೀರ್ಣ", "gloss": "complex-ADJ"},
            "telugu": {"native": "క్లిష్టమైన", "gloss": "complex-ADJ"},
            "malayalam": {"native": "സങ്കീർണ്ണമായ", "gloss": "complex-ADJ"},
            "english": "complex"
        },
        "Ancient / Classical": {
            "tamil": {"native": "பண்டைய", "gloss": "ancient-ADJ"},
            "kannada": {"native": "ಪ್ರಾಚೀನ", "gloss": "ancient-ADJ"},
            "telugu": {"native": "పురాతన", "gloss": "ancient-ADJ"},
            "malayalam": {"native": "പുരാതനമായ", "gloss": "ancient-ADJ"},
            "english": "ancient"
        }
    },
    "direct_objects": {
        "Dances": {
            "tamil": {"native": "நடனங்களைக்", "gloss": "dance-PL-ACC"},
            "kannada": {"native": "ನೃತ್ಯಗಳನ್ನು", "gloss": "dance-PL-ACC"},
            "telugu": {"native": "నృత్యాలను", "gloss": "dance-PL-ACC"},
            "malayalam": {"native": "നൃത്തങ്ങൾ", "gloss": "dance-PL.ACC"},
            "english": "dances"
        },
        "Tricks / Techniques": {
            "tamil": {"native": "உத்திகளைக்", "gloss": "technique-PL-ACC"},
            "kannada": {"native": "ಯುಕ್ತಿಗಳನ್ನು", "gloss": "technique-PL-ACC"},
            "telugu": {"native": "చిట్కాలను", "gloss": "trick-PL-ACC"},
            "malayalam": {"native": "തന്ത്രങ്ങൾ", "gloss": "technique-PL.ACC"},
            "english": "tricks"
        },
        "Lessons / Verses": {
            "tamil": {"native": "பாடங்களைக்", "gloss": "lesson-PL-ACC"},
            "kannada": {"native": "ಪಾಠಗಳನ್ನು", "gloss": "lesson-PL-ACC"},
            "telugu": {"native": "పాఠాలను", "gloss": "lesson-PL-ACC"},
            "malayalam": {"native": "പാഠങ്ങൾ", "gloss": "lesson-PL.ACC"},
            "english": "lessons"
        }
    },
    "purposive_clauses": {
        "To rehearse what was practised": {
            "tamil": {
                "native": "ஏற்கனவே பயிற்சி செய்யப்பட்டவற்றை ஒத்திகை பார்ப்பதற்காகப்",
                "gloss": "already practice do-PASS-RP-PRO.N.PL.ACC rehearsal see-INF-PURP"
            },
            "kannada": {
                "native": "ಹಿಂದೆ ಅಭ್ಯಾಸ ಮಾಡಿದ್ದನ್ನು ಪುನರಭ್ಯಾಸ ಮಾಡಲು",
                "gloss": "previously practice do-PAST-RP.PRO.ACC rehearsal do-INF"
            },
            "telugu": {
                "native": "సాధన చేసిన వాటిని పునశ్చరణ చేయడానికి",
                "gloss": "practice do-PAST.RP DEM.PL.ACC revision do-INF-PURP"
            },
            "malayalam": {
                "native": "നേരത്തെ പരിശീലിച്ച കാര്യങ്ങൾ റിഹേഴ്സൽ ചെയ്യുന്നതിനായി",
                "gloss": "earlier practice-PAST.RP matter.PL rehearsal do-PRES-VN-PURP"
            },
            "english": "to rehearse what was practised"
        },
        "To retain what is learnt": {
            "tamil": {
                "native": "தாங்கள் கற்றவற்றை நினைவில் வைத்துக்கொள்ளும் வகையில்",
                "gloss": "themselves learn-PAST-RP-PRO.N.PL.ACC memory-LOC keep-REFL-RP manner-LOC"
            },
            "kannada": {
                "native": "ಕಲಿತದ್ದನ್ನು ನೆನಪಿನಲ್ಲಿಟ್ಟುಕೊಳ್ಳಲು",
                "gloss": "learn-PAST-RP.PRO.ACC memory-LOC-keep-REFL-INF"
            },
            "telugu": {
                "native": "నేర్చుకున్న వాటిని గుర్తుంచుకోవడానికి",
                "gloss": "learn-PAST.RP DEM.PL.ACC memory-keep-INF-PURP"
            },
            "malayalam": {
                "native": "പഠിച്ച കാര്യങ്ങൾ ഓർമ്മയിൽ സൂക്ഷിക്കാൻ",
                "gloss": "learn-PAST.RP matter.PL memory-LOC keep-INF"
            },
            "english": "to retain what is learnt"
        }
    },
    "verbs": {
        "teach": {
            "tamil": {"native": "கற்றுக்கொடுக்கிறார்", "gloss": "learn-VR-give-PRES-3.HON.SG"},
            "kannada": {"native": "ಕಲಿಸುತ್ತಾರೆ", "gloss": "teach-PRES-3.HON.PL"},
            "telugu": {
                "female": {"native": "నేర్పిస్తుంది", "gloss": "teach-PRES-3.FEM.SG"},
                "male": {"native": "నేర్పిస్తాడు", "gloss": "teach-PRES-3.MASC.SG"}
            },
            "malayalam": {"native": "പഠിപ്പിക്കുന്നു", "gloss": "teach-PRES"}
        }
    }
}
---

### Step 2: Interactive Slot Matrix UI, Cloud-Safe IST Timestamp & 3-Tier Interlinear Matrix Renderer
*(Append Step 2 directly below Step 1 in `tol_matrix_app_Ver_5.py`.)*

```python
# ==============================================================================
# 2. STREAMLIT APPLICATION UI
# ==============================================================================
st.title("🌐 Tolkāppiyam Slot Matrix Machine Translation Studio (v5.0)")
st.markdown("##### *Dynamic Generative Agglutinative Blueprint for Dravidian Syntactic Systems*")
st.caption("Morphosyntactic engine tracking 3-tier representations: Native Orthography, ISO 15919 Transliteration, and Leipzig Interlinear Glossing.")
st.markdown("---")

st.markdown("### 🛠️ Configure Syntactic Morphological Matrix Slots:")
col1, col2, col3 = st.columns(3)
col4, col5, col6 = st.columns(3)

with col1:
    s_adj = st.selectbox("1. Subject Adjective", list(TOL_SLOT_DICTIONARY["subject_adjectives"].keys()), index=0)
with col2:
    sub = st.selectbox("2. Actor Subject (Noun)", list(TOL_SLOT_DICTIONARY["subjects"].keys()), index=0)
with col3:
    i_obj = st.selectbox("3. Recipient Indirect Object", list(TOL_SLOT_DICTIONARY["indirect_objects"].keys()), index=0)
with col4:
    o_adj = st.selectbox("4. Object Attribute (Adjective)", list(TOL_SLOT_DICTIONARY["object_adjectives"].keys()), index=0)
with col5:
    d_obj = st.selectbox("5. Goal Direct Object", list(TOL_SLOT_DICTIONARY["direct_objects"].keys()), index=0)
with col6:
    purp = st.selectbox("6. Purposive Action Particle/Clause", list(TOL_SLOT_DICTIONARY["purposive_clauses"].keys()), index=0)

eng_sentence = (
    f"{TOL_SLOT_DICTIONARY['subject_adjectives'][s_adj]['english']} "
    f"{TOL_SLOT_DICTIONARY['subjects'][sub]['english']} teaches "
    f"{TOL_SLOT_DICTIONARY['object_adjectives'][o_adj]['english']} "
    f"{TOL_SLOT_DICTIONARY['direct_objects'][d_obj]['english']} "
    f"{TOL_SLOT_DICTIONARY['indirect_objects'][i_obj]['english']} "
    f"{TOL_SLOT_DICTIONARY['purposive_clauses'][purp]['english']}."
)

ist_timestamp = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d-%b-%Y %I:%M:%S %p IST")
st.markdown(f"**VIRTUAL LIVE INPUT BASE SENTENCE :** `{eng_sentence}`")
st.markdown(f"**MATRIX RE-COMPILATION TIME :** `{ist_timestamp}`")
st.markdown("---")

# ==============================================================================
# 3. SYNTACTIC ASSEMBLY & 3-TIER INTERLINEAR GLOSS ENGINE
# ==============================================================================
languages = [
    ("Tamil (Dravidian Head-Final Matrix)", "tamil", "Tamil"),
    ("Kannada (Dravidian Head-Final Matrix)", "kannada", "Kannada"),
    ("Telugu (Dravidian Head-Final Matrix)", "telugu", "Telugu"),
    ("Malayalam (Dravidian Matrix - No PNG Suffix)", "malayalam", "Malayalam")
]

compiled_output = []

for label, lang_key, script_title in languages:
    sa = TOL_SLOT_DICTIONARY["subject_adjectives"][s_adj][lang_key]
    sb = TOL_SLOT_DICTIONARY["subjects"][sub][lang_key]
    io = TOL_SLOT_DICTIONARY["indirect_objects"][i_obj][lang_key]
    oa = TOL_SLOT_DICTIONARY["object_adjectives"][o_adj][lang_key]
    do = TOL_SLOT_DICTIONARY["direct_objects"][d_obj][lang_key]
    pc = TOL_SLOT_DICTIONARY["purposive_clauses"][purp][lang_key]

    if lang_key == "telugu":
        v_data = TOL_SLOT_DICTIONARY["verbs"]["teach"][lang_key]["female" if "Danseuse" in sub else "male"]
    else:
        v_data = TOL_SLOT_DICTIONARY["verbs"]["teach"][lang_key]

    if lang_key == "malayalam":
        native_sentence = f"{pc['native']} {sa['native']} {sb['native']} {io['native']} {oa['native']} {do['native']} {v_data['native']}."
        gloss_sentence = f"[{pc['gloss']}] [{sa['gloss']}] [{sb['gloss']}] [{io['gloss']}] [{oa['gloss']}] [{do['gloss']}] [{v_data['gloss']}]"
    else:
        native_sentence = f"{sa['native']} {sb['native']}, {pc['native']} {io['native']} {oa['native']} {do['native']} {v_data['native']}."
        gloss_sentence = f"[{sa['gloss']}] [{sb['gloss']}], [{pc['gloss']}] [{io['gloss']}] [{oa['gloss']}] [{do['gloss']}] [{v_data['gloss']}]"

    roman_sentence = get_iso_transliteration(native_sentence, script_title)

    compiled_output.append({
        "Language Workspace": label,
        "Structural Layer": "1. Native Script",
        "Syntactic & Morphological Representation": native_sentence
    })
    compiled_output.append({
        "Language Workspace": f"↳ {label.split(' ')[0]} (Roman ISO 15919)",
        "Structural Layer": "2. Phonetic Romanization",
        "Syntactic & Morphological Representation": roman_sentence
    })
    compiled_output.append({
        "Language Workspace": f"↳ {label.split(' ')[0]} (Morpheme Gloss)",
        "Structural Layer": "3. Interlinear Morphemic Gloss",
        "Syntactic & Morphological Representation": gloss_sentence
    })

df_matrix = pd.DataFrame(compiled_output)

st.markdown(
    """
    <style>
    .interlinear-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 18px;
        line-height: 1.6;
        margin-top: 10px;
        margin-bottom: 16px;
    }
    .interlinear-table th, .interlinear-table td {
        border: 1px solid #d3d3d3;
        padding: 12px 15px;
        text-align: left;
        white-space: normal !important;
        word-wrap: break-word;
    }
    .interlinear-table th {
        background-color: #f0f2f6;
        font-weight: bold;
    }
    @media print {
        .interlinear-table {
            font-size: 16px;
            page-break-inside: auto;
        }
        .interlinear-table tr {
            page-break-inside: avoid;
            page-break-after: auto;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

html_table = df_matrix.to_html(index=False, classes="interlinear-table")
st.markdown(html_table, unsafe_allow_html=True)

st.download_button(
    label="📥 Download Full Translations (CSV)",
    data=df_matrix.to_csv(index=False).encode("utf-8-sig"),
    file_name=f"dravidian_interlinear_translations_{datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y%m%d_%H%M%S')}_IST.csv",
    mime="text/csv",
)
### step 3
# ==============================================================================
# 4. LEIPZIG GLOSSING ABBREVIATIONS LEGEND
# ==============================================================================
with st.expander("📖 Leipzig Glossing Abbreviations Reference"):
    st.markdown("""
    * **NOM / ACC / DAT / GEN / LOC**: Nominative, Accusative, Dative, Genitive, Locative case markers
    * **PL / SG**: Plural / Singular
    * **HUM / FEM / MASC / HON / INDEF**: Human, Feminine, Masculine, Honorific, Indefinite markers
    * **PRES / PAST**: Present / Past tense inflections
    * **RP / VR**: Relative Participle / Verbal Reflexive
    * **PASS / REFL**: Passive voice / Reflexive auxiliary (*koḷ*)
    * **PRO / DEM**: Pronominalizer (*-avai*) / Demonstrative pronoun
    * **INF / PURP / VN**: Infinitive, Purposive clause clitic, Verbal Noun
    * **3.HON.SG / 3.FEM.SG**: Third person singular agreement suffixes (absent in Malayalam)
    """)
