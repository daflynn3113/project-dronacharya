from typing import List, Dict, Any

INITIAL_ORGANIZATIONS: List[Dict[str, str]] = [
    {
        "name": "Project Dronacharya Global Open Campus",
        "org_type": "PUBLIC_FREE",
        "data_region": "asia-south1",
    }
]

INITIAL_PROGRAMS: List[Dict[str, Any]] = [
    {
        "education_level": "K12_SECONDARY",
        "country_code": "IN",
        "title": "India Secondary School (Class 9–10 NCERT / NEP 2020) - Open Age",
        "total_credits_required": 0,
        "is_tuition_free": True,
    },
    {
        "education_level": "UG_TECHNICAL",
        "country_code": "GL",
        "title": "Bachelor of Science in Computer Science (B.Sc. CS)",
        "total_credits_required": 120,
        "is_tuition_free": True,
    },
    {
        "education_level": "UG_NON_TECHNICAL",
        "country_code": "GL",
        "title": "Bachelor of Arts in Global Humanities & Economics (B.A.)",
        "total_credits_required": 120,
        "is_tuition_free": True,
    },
    {
        "education_level": "IKS_CLASSICAL",
        "country_code": "IN",
        "title": "Classical Sanskrit, 4 Vedas, Upanishads, Epics & Ancient Indian Sciences",
        "total_credits_required": 60,
        "is_tuition_free": True,
    },
]

INITIAL_VEDIC_CORPUS: List[Dict[str, Any]] = [
    {
        "tradition": "RIG_VEDA",
        "reference_code": "RV.1.1.1",
        "devanagari_text": "अग्निमीळे पुरोहितं यज्ञस्य देवमृत्विजम् । होतारं रत्नधातमम् ॥",
        "iast_transliteration": "agnimīḷe purohitaṃ yajñasya devamṛtvijam | hotāraṃ ratnadhātamam ||",
        "chandas_meter": "Gayatri",
        "translations": {
            "en": "I laud Agni, the chosen Priest, God, minister of sacrifice, the hotar, lavishest of wealth.",
            "hi": "मैं यज्ञ के पुरोहित, प्रकाशमान देव, ऋत्विज, होता और रत्नों को धारण करने वाले अग्नि की स्तुति करता हूँ।",
        },
    },
    {
        "tradition": "VEDIC_MATH",
        "reference_code": "VM.SUTRA.01",
        "devanagari_text": "एकाधिकेन पूर्वेण",
        "iast_transliteration": "ekādhikena pūrveṇa",
        "chandas_meter": "Sutra",
        "translations": {
            "en": "By one more than the previous one (rapid squaring of numbers ending in 5 and recurring decimals).",
            "hi": "पहले से एक अधिक के द्वारा (5 पर समाप्त होने वाली संख्याओं का त्वरित वर्ग)।",
        },
    },
]
