import re
from collections import Counter
KEYWORD_MAPPING = {
    "Programming": [
        "code", "software", "developer", "algorithm", "data structure", "web", "app", ".net", 
        "cyber", "security", "cloud", "ios", "android", "game", "full stack", "script"
    ],
    "Technology": [
        "tech", "it", "information systems", "network", "iot", "hardware", "robotics", "automation"
    ],
    "Data Science": [
        "data", "machine learning", "ai", "neural network", "statistics", "analytics", "visualization", "big data", "mining", "gpt", "llm"
    ],
    "Physics": [
        "physics", "mechanics", "electronics", "thermodynamics", "astrophysics", "optics", "aerospace", "civil", 
        "engineering", "quantum", "relativity", "gravity", "nuclear"
    ],
    "Math": [
        "math", "calculus", "algebra", "geometry", "topology", "logic", "numerical", "discrete"
    ],
    "Chemistry": [
        "chemistry", "material", "polymer", "organic", "inorganic", "reaction"
    ],
    "Biology": [
        "biology", "genetics", "cell", "ecology", "medical", "pharma", "zoology", "botany", "neuroscience"
    ],
    "English Literature": [
        "literature", "english", "writing", "poetry", "author", "journalism", "humanities", "art history", "language"
    ],
    "History": [
        "history", "archaeology", "ancient", "modern history", "civilization", "war", "politics"
    ],
    "Philosophy": [
        "philosophy", "ethics", "metaphysics", "epistemology", "existentialism"
    ],
    "Economics": [
        "economics", "finance", "business", "market", "accounting", "commerce", "trade", "banking", "corporate"
    ]
}

SYLLABUS = {
    "Physics": {
        "Foundations": [
            "Explain Newton's Second Law conceptually (F=ma is not enough)", 
            "Conservation of Energy vs Conservation of Momentum", 
            "The difference between Speed and Velocity"
        ],
        "Advanced": [
            "Derive the Lagrangian for a simple pendulum", 
            "Explain the concept of a Potential Well", 
            "Heisenberg Uncertainty Principle"
        ],
        "Blind_Spots": ["Rotational Inertia", "Wave-Particle Duality"]
    },
    "Data Science": {
        "Foundations": ["Explain P-Value", "Bias vs Variance", "Overfitting"],
        "Advanced": ["Backpropagation mechanics", "Attention Mechanism", "Gradient Descent"],
        "Blind_Spots": ["Correlation vs Causation", "Data Leakage"]
    },
    "Programming": {
        "Foundations": ["Explain the difference between a Stack and a Queue", "What is Object-Oriented Programming?", "Explain recursion"],
        "Advanced": ["How does Garbage Collection work?", "Explain CAP Theorem", "Process vs Thread"],
        "Blind_Spots": ["Memory Leaks", "Race Conditions"]
    },
    "Math": {
        "Foundations": ["Explain a Derivative conceptually", "What is a Matrix?", "Probability vs Odds"],
        "Advanced": ["Explain Eigenvalues and Eigenvectors", "Fourier Transform intuition", "Topology basics"],
        "Blind_Spots": ["Correlation implies Causation fallacy", "Infinity paradoxes"]
    },
    "History": {
        "Foundations": ["Cause of WWI", "Significance of the Industrial Revolution", "Feudalism structure"],
        "Advanced": ["Impact of the Printing Press on Reformation", "Geopolitics of the Cold War", "Fall of Rome analysis"],
        "Blind_Spots": ["Historiography (History is written by victors)", "Bias in primary sources"]
    },
    "Technology": {
        "Foundations": [
            "Explain how the Internet works (DNS, IP, Packets) to a non-tech person",
            "What is the difference between TCP and UDP?",
            "Explain the concept of Latency vs Bandwidth"
        ],
        "Advanced": [
            "How does SSL/TLS encryption handshake work?",
            "Explain the architecture of a Microservices system vs Monolithic",
            "How does a CPU actually execute code (Fetch-Decode-Execute cycle)?"
        ],
        "Blind_Spots": [
            "Security by Obscurity (Why it fails)",
            "The Scalability Trilemma (Decentralization, Security, Scalability)"
        ]
    },

    "Chemistry": {
        "Foundations": [
            "Why do atoms bond? Explain Ionic vs Covalent bonding.",
            "Explain the concept of pH and why it matters in reactions.",
            "What is a Mole? (Conceptually, not just the number)"
        ],
        "Advanced": [
            "Explain the mechanism of an SN2 reaction.",
            "How does Entropy drive chemical reactions (Gibbs Free Energy)?",
            "Explain Orbital Hybridization (sp3, sp2, sp)"
        ],
        "Blind_Spots": [
            "Equilibrium is dynamic, not static",
            "Catalysts change rate, not yield"
        ]
    },

    "Biology": {
        "Foundations": [
            "Explain Natural Selection (It's not just 'survival of the fittest').",
            "How does DNA actually replicate? (The central dogma)",
            "Difference between Mitosis and Meiosis conceptually."
        ],
        "Advanced": [
            "Explain the mechanism of Action Potentials in neurons.",
            "How does the CRISPR-Cas9 system work?",
            "Explain the Krebs Cycle's role in energy production."
        ],
        "Blind_Spots": [
            "Correlation between Genetics and Environment (Epigenetics)",
            "Evolution has no 'goal' or direction"
        ]
    },

    "English Literature": {
        "Foundations": [
            "Explain the difference between Metaphor and Simile with original examples.",
            "What is the function of the 'Unreliable Narrator'?",
            "Analyze the theme of 'Tragedy' in classical literature."
        ],
        "Advanced": [
            "Deconstruct the use of Iambic Pentameter—why use it?",
            "Compare Modernism vs Post-Modernism literary devices.",
            "Analyze the role of 'The Other' in post-colonial literature."
        ],
        "Blind_Spots": [
            "Authorial Intent vs Death of the Author",
            "Context (Historical/Social) implies meaning"
        ]
    },

    "Philosophy": {
        "Foundations": [
            "Explain the 'Trolley Problem' and what it tests (Utilitarianism vs Deontology).",
            "What is Plato's Allegory of the Cave attempting to show?",
            "Explain 'I think, therefore I am' (Cogito, ergo sum)."
        ],
        "Advanced": [
            "Explain Kant's Categorical Imperative.",
            "What is the problem of Induction (Hume)?",
            "Explain Sartre's concept of 'Bad Faith' (Existentialism)."
        ],
        "Blind_Spots": [
            "Logical Fallacies (Ad Hominem, Strawman)",
            "Relativism vs Objectivism"
        ]
    },

    "Economics": {
        "Foundations": [
            "Explain Supply and Demand curves—why do they shift?",
            "What is Opportunity Cost? Give a real-life example.",
            "Explain Inflation vs Deflation and their impacts."
        ],
        "Advanced": [
            "Explain the Nash Equilibrium in Game Theory.",
            "How do Central Banks control the money supply?",
            "Keynesian vs Austrian economic schools—core differences."
        ],
        "Blind_Spots": [
            "Sunk Cost Fallacy",
            "Correlation is not Causation in econometrics"
        ]
    },
    "General": {
        "Foundations": ["What is your process for solving a complex problem?", "Explain a project you failed at."],
        "Advanced": ["How do you handle ambiguous requirements?", "Teach me something you learned recently."],
        "Blind_Spots": ["Self-awareness", "Communication clarity"]
    }
}
def identify_track(resume_text: str) -> str:
    resume_text = resume_text.lower()
    scores = Counter()

    for subject, keywords in KEYWORD_MAPPING.items():
        for kw in keywords:
            if re.search(r'\b' + re.escape(kw) + r'\b', resume_text):
                scores[subject] += 1
    
    if not scores:
        return "General"

    best_track, count = scores.most_common(1)[0]
    print(f"DEBUG: Track Scores: {scores}")
    
    return best_track

def get_syllabus(track: str):
    return SYLLABUS.get(track, SYLLABUS["General"])