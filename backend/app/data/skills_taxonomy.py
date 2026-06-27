"""
skills_taxonomy.py
-------------------
A curated, categorized list of technical & professional skills used for:
  1. Detecting skills present in a resume
  2. Detecting required/preferred skills in a job description
  3. Matching the two for explainable scoring

This is intentionally a flat, lowercase lookup set (with a few common
aliases) rather than an ML-based skill extractor — it keeps results
deterministic and explainable, which matters for evaluation transparency.

Feel free to extend SKILLS_DB with more domain skills as needed.
"""

SKILLS_DB = {
    # Programming Languages
    "python", "java", "c++", "c", "c#", "javascript", "typescript", "go", "golang",
    "rust", "kotlin", "swift", "php", "ruby", "r", "scala", "matlab", "perl", "dart",

    # Web / Frontend
    "html", "css", "react", "react.js", "angular", "vue", "vue.js", "next.js", "nextjs",
    "redux", "tailwind", "tailwind css", "bootstrap", "jquery", "sass", "webpack",

    # Backend / Frameworks
    "flask", "django", "fastapi", "node.js", "nodejs", "express", "express.js",
    "spring", "spring boot", ".net", "asp.net", "laravel", "ruby on rails",

    # Databases
    "sql", "mysql", "postgresql", "postgres", "mongodb", "sqlite", "oracle",
    "redis", "firebase", "supabase", "dynamodb", "cassandra", "mariadb",

    # Data Science / AI / ML
    "machine learning", "deep learning", "artificial intelligence", "data science",
    "nlp", "natural language processing", "computer vision", "tensorflow", "pytorch",
    "keras", "scikit-learn", "sklearn", "pandas", "numpy", "matplotlib", "seaborn",
    "opencv", "huggingface", "hugging face", "transformers", "langchain", "llamaindex",
    "spacy", "nltk", "xgboost", "lightgbm", "reinforcement learning", "gan",
    "neural networks", "cnn", "rnn", "lstm", "bert", "gpt", "llm", "rag",
    "vector database", "faiss", "pinecone", "chromadb", "data analysis",
    "data visualization", "statistics", "predictive modeling", "feature engineering",
    "model deployment", "mlops",

    # Cloud / DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s",
    "ci/cd", "jenkins", "terraform", "ansible", "linux", "git", "github",
    "gitlab", "devops", "nginx", "microservices", "serverless", "lambda",

    # Mobile
    "android", "ios", "flutter", "react native", "xamarin", "swiftui",

    # Tools / Other Technical
    "rest api", "restful api", "graphql", "api development", "json", "xml",
    "agile", "scrum", "jira", "postman", "selenium", "testing", "unit testing",
    "automation", "etl", "power bi", "tableau", "excel", "vba",

    # UI/UX & Design
    "ui/ux", "ui design", "ux design", "figma", "adobe xd", "photoshop",
    "illustrator", "wireframing", "prototyping",

    # Soft / Professional Skills
    "communication", "leadership", "teamwork", "problem solving", "project management",
    "time management", "critical thinking", "collaboration", "presentation skills",
    "analytical skills", "adaptability", "creativity",
}

# A few common aliases mapping to a canonical form (used to normalize matches)
SKILL_ALIASES = {
    "js": "javascript",
    "ts": "typescript",
    "py": "python",
    "ml": "machine learning",
    "dl": "deep learning",
    "ai": "artificial intelligence",
    "cv": "computer vision",
    "k8s": "kubernetes",
    "node": "node.js",
    "express js": "express.js",
    "react js": "react.js",
    "vue js": "vue.js",
    "next js": "next.js",
    "postgres": "postgresql",
    "sklearn": "scikit-learn",
    "hugging face": "huggingface",
}


def normalize_skill(skill: str) -> str:
    """Lowercase + alias-resolve a skill string for consistent comparison."""
    s = skill.strip().lower()
    return SKILL_ALIASES.get(s, s)
