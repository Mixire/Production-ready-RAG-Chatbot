GOLDEN_DATASET = [
    {
        "question": "What is the flash point of acetone?",
        "ground_truth": "The flash point of acetone is -18°C (0°F).",
        "source_doc": "SDS_Acetone.pdf",
        "page": 4,
        "category": "factual"
    },
    {
        "question": "What PPE is required when handling sulfuric acid?",
        "ground_truth": "Chemical-resistant gloves, face shield, lab coat, and chemical splash goggles are required.",
        "source_doc": "SDS_SulfuricAcid.pdf",
        "page": 6,
        "category": "factual"
    },
    {
        "question": "Is acetone more or less flammable than ethanol based on their flash points?",
        "ground_truth": "Acetone (-18°C) has a lower flash point than ethanol (13°C), making acetone more flammable.",
        "source_doc": "multiple",
        "page": None,
        "category": "multi-hop"
    },
    {
        "question": "What is the melting point of tungsten carbide?",
        "ground_truth": "NOT_IN_DOCUMENTS",
        "source_doc": None,
        "page": None,
        "category": "edge_case"
    }
]
