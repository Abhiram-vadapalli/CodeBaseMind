
import re


# ==========================================
# Programming Language Registry
# ==========================================

LANGUAGE_EXTENSIONS = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".java": "Java",
    ".c": "C",
    ".cpp": "C++",
    ".cs": "C#",
    ".go": "Go",
    ".rs": "Rust",
    ".php": "PHP",
    ".rb": "Ruby",
    ".swift": "Swift",
    ".kt": "Kotlin",
    ".sql": "SQL",
    ".r": "R",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sh": "Shell",
    ".ps1": "PowerShell"
}


# ==========================================
# Technology Knowledge Registry
# ==========================================

TECHNOLOGY_REGISTRY = {

    "Backend Framework": {
        "FastAPI": ["fastapi"],
        "Django": ["django"],
        "Flask": ["flask"],
        "Express": ["express"],
        "NestJS": ["@nestjs/core"],
        "Spring Boot": ["spring-boot"],
        "Streamlit": ["streamlit"],
        "Gradio": ["gradio"]
    },

    "Frontend Framework": {
        "React": ["react", "react-dom"],
        "Next.js": ["next"],
        "Angular": ["@angular/core"],
        "Vue.js": ["vue"],
        "Nuxt": ["nuxt"],
        "Svelte": ["svelte"]
    },

    "Frontend Styling": {
        "Tailwind CSS": ["tailwindcss"],
        "Bootstrap": ["bootstrap"],
        "Material UI": ["@mui/material"],
        "Styled Components": ["styled-components"]
    },

    "State Management": {
        "Redux": ["redux", "@reduxjs/toolkit"],
        "Zustand": ["zustand"],
        "MobX": ["mobx"]
    },

    "Database Driver": {
        "PostgreSQL Driver (Psycopg)": [
            "psycopg",
            "psycopg2",
            "psycopg2-binary"
        ],
        "MySQL Connector": [
            "mysql-connector-python",
            "pymysql",
            "mysqlclient"
        ],
        "PyMongo": ["pymongo"],
        "Redis Client": ["redis", "ioredis"]
    },

    "Database": {
        "SQLite": ["sqlite3"]
    },

    "ORM": {
        "SQLAlchemy": ["sqlalchemy"],
        "Prisma": ["prisma", "@prisma/client"],
        "Mongoose": ["mongoose"],
        "Sequelize": ["sequelize"],
        "Tortoise ORM": ["tortoise-orm", "tortoise"]
    },

    "Data Analytics": {
        "Pandas": ["pandas"],
        "NumPy": ["numpy"],
        "Polars": ["polars"],
        "SciPy": ["scipy"],
        "OpenPyXL": ["openpyxl"]
    },

    "Data Visualization": {
        "Matplotlib": ["matplotlib"],
        "Seaborn": ["seaborn"],
        "Plotly": ["plotly"],
        "Bokeh": ["bokeh"],
        "Chart.js": ["chart.js"],
        "Recharts": ["recharts"]
    },

    "Machine Learning": {
        "Scikit-learn": [
            "scikit-learn",
            "sklearn"
        ],
        "XGBoost": ["xgboost"],
        "LightGBM": ["lightgbm"],
        "CatBoost": ["catboost"]
    },

    "Deep Learning": {
        "TensorFlow": ["tensorflow"],
        "PyTorch": ["torch", "pytorch"],
        "Keras": ["keras"],
        "TorchVision": ["torchvision"]
    },

    "Natural Language Processing": {
        "NLTK": ["nltk"],
        "spaCy": ["spacy"],
        "Gensim": ["gensim"]
    },

    "Computer Vision": {
        "OpenCV": [
            "opencv-python",
            "opencv-python-headless",
            "cv2"
        ],
        "Pillow": ["pillow", "pil"],
        "Ultralytics": ["ultralytics"]
    },

    "Generative AI": {
        "LangChain": [
            "langchain",
            "langchain-core",
            "langchain-community"
        ],
        "LlamaIndex": ["llama-index", "llama_index"],
        "Groq": ["groq"],
        "OpenAI SDK": ["openai"],
        "Anthropic SDK": ["anthropic"],
        "Hugging Face Transformers": ["transformers"],
        "Sentence Transformers": [
            "sentence-transformers",
            "sentence_transformers"
        ],
        "Ollama": ["ollama"]
    },

    "Vector Database and Search": {
        "ChromaDB": ["chromadb"],
        "FAISS": ["faiss", "faiss-cpu", "faiss-gpu"],
        "Pinecone": ["pinecone", "pinecone-client"],
        "Qdrant": ["qdrant-client", "qdrant_client"],
        "Weaviate": ["weaviate", "weaviate-client"],
        "BM25": ["rank-bm25", "rank_bm25"],
        "Elasticsearch": ["elasticsearch"]
    },

    "Code Analysis": {
        "Tree-sitter": [
            "tree-sitter",
            "tree-sitter-language-pack",
            "tree_sitter",
            "tree_sitter_language_pack"
        ],
        "Python AST": ["ast"]
    },

    "Graph Analysis": {
        "NetworkX": ["networkx"],
        "Neo4j Driver": ["neo4j"]
    },

    "Version Control": {
        "GitPython": ["gitpython", "git"]
    },

    "API and Networking": {
        "Requests": ["requests"],
        "HTTPX": ["httpx"],
        "Axios": ["axios"],
        "aiohttp": ["aiohttp"],
        "Uvicorn": ["uvicorn"]
    },

    "Validation and Configuration": {
        "Pydantic": ["pydantic"],
        "Python Dotenv": ["python-dotenv", "dotenv"]
    },

    "Testing": {
        "Pytest": ["pytest"],
        "Unittest": ["unittest"],
        "Jest": ["jest"],
        "Vitest": ["vitest"],
        "Playwright": ["playwright", "@playwright/test"],
        "Selenium": ["selenium"]
    },

    "Build Tools": {
        "Vite": ["vite"],
        "Webpack": ["webpack"],
        "Babel": ["@babel/core"],
        "ESLint": ["eslint"],
        "Prettier": ["prettier"]
    },

    "Notebook and Interactive Computing": {
        "Jupyter": ["jupyter", "jupyterlab", "notebook"],
        "IPython": ["ipython"]
    }
}


# ==========================================
# Configuration File Registry
# ==========================================

CONFIGURATION_FILES = {
    "dockerfile": {
        "name": "Docker",
        "category": "Containerization"
    },

    "docker-compose.yml": {
        "name": "Docker Compose",
        "category": "Container Orchestration"
    },

    "docker-compose.yaml": {
        "name": "Docker Compose",
        "category": "Container Orchestration"
    },

    "compose.yml": {
        "name": "Docker Compose",
        "category": "Container Orchestration"
    },

    "compose.yaml": {
        "name": "Docker Compose",
        "category": "Container Orchestration"
    },

    "jenkinsfile": {
        "name": "Jenkins",
        "category": "CI/CD"
    },

    ".gitlab-ci.yml": {
        "name": "GitLab CI/CD",
        "category": "CI/CD"
    },

    "terraform.tf": {
        "name": "Terraform",
        "category": "Infrastructure as Code"
    },

    "pytest.ini": {
        "name": "Pytest",
        "category": "Testing"
    },

    "vite.config.js": {
        "name": "Vite",
        "category": "Build Tools"
    },

    "vite.config.ts": {
        "name": "Vite",
        "category": "Build Tools"
    },

    "tailwind.config.js": {
        "name": "Tailwind CSS",
        "category": "Frontend Styling"
    },

    "tailwind.config.ts": {
        "name": "Tailwind CSS",
        "category": "Frontend Styling"
    }
}


# ==========================================
# Normalize Package Names
# ==========================================

def normalize_package_name(package_name: str) -> str:

    return re.sub(
        r"[-_.]+",
        "-",
        package_name.strip().casefold()
    )


# ==========================================
# Build Technology Lookup
# ==========================================

def build_technology_lookup() -> dict:

    lookup = {}

    for category, technologies in (
        TECHNOLOGY_REGISTRY.items()
    ):

        for technology_name, aliases in (
            technologies.items()
        ):

            for alias in aliases:

                normalized = normalize_package_name(
                    alias
                )

                lookup[normalized] = {
                    "name": technology_name,
                    "category": category
                }

    return lookup


TECHNOLOGY_LOOKUP = build_technology_lookup()


# ==========================================
# Find Technology by Package Name
# ==========================================

def identify_technology(
    package_name: str
) -> dict | None:

    if not package_name:
        return None

    normalized = normalize_package_name(
        package_name
    )

    technology = TECHNOLOGY_LOOKUP.get(
        normalized
    )

    if technology is None:
        return None

    return technology.copy()


# ==========================================
# Identify Programming Language
# ==========================================

def identify_language(
    extension: str
) -> str | None:

    extension = extension.strip().lower()

    if not extension.startswith("."):

        extension = "." + extension

    return LANGUAGE_EXTENSIONS.get(extension)
