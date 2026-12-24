
import re
import unicodedata


# ==========================================
# Technology Alias Registry
# ==========================================

TECHNOLOGY_ALIASES = {

    # Programming languages

    "Python": [
        "python",
        "python3",
        "python 3",
        "py"
    ],

    "JavaScript": [
        "javascript",
        "java script",
        "js",
        "ecmascript"
    ],

    "TypeScript": [
        "typescript",
        "type script",
        "ts"
    ],

    "Java": ["java"],

    "C": ["c"],

    "C++": ["c++", "cpp", "cplusplus"],

    "C#": ["c#", "csharp", "c sharp"],

    "SQL": ["sql"],

    "HTML": ["html", "html5"],

    "CSS": ["css", "css3"],

    # Backend frameworks

    "FastAPI": [
        "fastapi",
        "fast api"
    ],

    "Flask": ["flask"],

    "Django": ["django"],

    "Express": [
        "express",
        "expressjs",
        "express.js"
    ],

    "Node.js": [
        "node",
        "nodejs",
        "node.js",
        "node js"
    ],

    # Frontend technologies

    "React": [
        "react",
        "reactjs",
        "react.js",
        "react js"
    ],

    "Angular": [
        "angular"
    ],

    "Vue.js": [
        "vue",
        "vuejs",
        "vue.js"
    ],

    "Tailwind CSS": [
        "tailwind",
        "tailwindcss",
        "tailwind css"
    ],

    "Vite": ["vite"],

    # Data science and machine learning

    "Pandas": [
        "pandas",
        "pd"
    ],

    "NumPy": [
        "numpy",
        "np"
    ],

    "Matplotlib": [
        "matplotlib",
        "pyplot",
        "matplotlib.pyplot",
        "plt"
    ],

    "Seaborn": [
        "seaborn",
        "sns"
    ],

    "Scikit-learn": [
        "scikit-learn",
        "scikit learn",
        "scikit_learn",
        "sklearn"
    ],

    "TensorFlow": [
        "tensorflow",
        "tensor flow",
        "tf"
    ],

    "PyTorch": [
        "pytorch",
        "torch"
    ],

    "Keras": ["keras"],

    "SciPy": ["scipy"],

    "XGBoost": ["xgboost"],

    # Generative AI and RAG

    "Groq": [
        "groq",
        "groq api",
        "groq sdk"
    ],

    "OpenAI API": [
        "openai api",
        "openai sdk",
        "openai"
    ],

    "Sentence Transformers": [
        "sentence transformers",
        "sentence-transformers",
        "sentence_transformers",
        "sentence transformer"
    ],

    "ChromaDB": [
        "chromadb",
        "chroma db",
        "chroma"
    ],

    "BM25": [
        "bm25",
        "rank-bm25",
        "rank_bm25"
    ],

    "LangChain": [
        "langchain",
        "lang chain"
    ],

    "LlamaIndex": [
        "llamaindex",
        "llama index",
        "llama-index"
    ],

    "FAISS": [
        "faiss",
        "faiss-cpu",
        "faiss-gpu"
    ],

    # Code analysis and graph processing

    "Tree-sitter": [
        "tree-sitter",
        "tree sitter",
        "tree_sitter",
        "tree-sitter-language-pack",
        "tree_sitter_language_pack"
    ],

    "Python AST": [
        "python ast",
        "ast",
        "abstract syntax tree"
    ],

    "NetworkX": [
        "networkx",
        "network x",
        "nx"
    ],

    # Databases and ORM

    "PostgreSQL": [
        "postgresql",
        "postgres",
        "postgre sql",
        "psql"
    ],

    "MySQL": [
        "mysql",
        "my sql"
    ],

    "SQLite": [
        "sqlite",
        "sqlite3"
    ],

    "MongoDB": [
        "mongodb",
        "mongo db",
        "mongo"
    ],

    "Redis": ["redis"],

    "SQLAlchemy": [
        "sqlalchemy",
        "sql alchemy"
    ],

    "PostgreSQL Driver (Psycopg)": [
        "psycopg",
        "psycopg2",
        "psycopg3",
        "psycopg-binary",
        "postgresql driver (psycopg)"
    ],

    # Development tools

    "Git": ["git"],

    "GitHub": ["github"],

    "GitPython": [
        "gitpython",
        "git python"
    ],

    "Docker": ["docker"],

    "Kubernetes": [
        "kubernetes",
        "k8s"
    ],

    "Uvicorn": ["uvicorn"],

    "Pydantic": ["pydantic"],

    "Pytest": ["pytest", "py.test"],

    "Jupyter Notebook": [
        "jupyter",
        "jupyter notebook",
        "ipynb"
    ],

    # Analytics tools

    "Power BI": [
        "power bi",
        "powerbi",
        "microsoft power bi"
    ],

    "Microsoft Excel": [
        "excel",
        "ms excel",
        "microsoft excel"
    ],

    "Tableau": ["tableau"]
}


# ==========================================
# Normalize Technology Text
# ==========================================

def normalize_technology_key(
    technology_name: str
) -> str:

    if not isinstance(technology_name, str):

        raise TypeError(
            "Technology name must be a string."
        )

    value = unicodedata.normalize(
        "NFKC",
        technology_name
    ).strip().casefold()

    if not value:

        raise ValueError(
            "Technology name cannot be empty."
        )

    # Normalize common separators.
    # Preserve symbols such as + and #
    # to distinguish C, C++ and C#.

    value = re.sub(
        r"[\s_.-]+",
        "",
        value
    )

    if not value:

        raise ValueError(
            "Technology name must contain "
            "a meaningful identifier."
        )

    return value


# ==========================================
# Build Alias Lookup
# ==========================================

def build_technology_alias_lookup() -> dict:

    lookup = {}

    for canonical_name, aliases in (
        TECHNOLOGY_ALIASES.items()
    ):

        all_names = [
            canonical_name,
            *aliases
        ]

        for alias in all_names:

            normalized_key = (
                normalize_technology_key(alias)
            )

            existing_name = lookup.get(
                normalized_key
            )

            if (
                existing_name is not None
                and existing_name != canonical_name
            ):

                raise ValueError(
                    f"Technology alias conflict: "
                    f"{alias} maps to both "
                    f"{existing_name} and "
                    f"{canonical_name}."
                )

            lookup[normalized_key] = (
                canonical_name
            )

    return lookup


TECHNOLOGY_ALIAS_LOOKUP = (
    build_technology_alias_lookup()
)


# ==========================================
# Normalize Individual Technology
# ==========================================

def normalize_technology(
    technology_name: str
) -> dict:

    normalized_key = (
        normalize_technology_key(
            technology_name
        )
    )

    canonical_name = (
        TECHNOLOGY_ALIAS_LOOKUP.get(
            normalized_key
        )
    )

    recognized = canonical_name is not None

    if not recognized:

        canonical_name = technology_name.strip()

    return {

        "original_name": technology_name,

        "canonical_name": canonical_name,

        "normalized_key": (
            normalize_technology_key(
                canonical_name
            )
        ),

        "recognized": recognized,

        "normalization_method": (
            "alias_registry"
            if recognized
            else "normalized_text"
        )
    }


# ==========================================
# Normalize Technology List
# ==========================================

def normalize_technology_list(
    technologies: list[str]
) -> dict:

    normalized_technologies = {}

    for technology in technologies:

        result = normalize_technology(
            technology
        )

        key = result["normalized_key"]

        if key not in normalized_technologies:

            normalized_technologies[key] = {

                "canonical_name": result[
                    "canonical_name"
                ],

                "normalized_key": key,

                "recognized": result[
                    "recognized"
                ],

                "original_names": []
            }

        original_names = (
            normalized_technologies[key][
                "original_names"
            ]
        )

        if technology not in original_names:

            original_names.append(
                technology
            )

    results = list(
        normalized_technologies.values()
    )

    recognized_count = sum(
        1
        for technology in results
        if technology["recognized"]
    )

    return {

        "total_input_technologies": len(
            technologies
        ),

        "total_unique_technologies": len(
            results
        ),

        "total_recognized_technologies": (
            recognized_count
        ),

        "total_unrecognized_technologies": (
            len(results) - recognized_count
        ),

        "total_duplicates_removed": (
            len(technologies) - len(results)
        ),

        "canonical_technologies": [
            technology["canonical_name"]
            for technology in results
        ],

        "normalized_keys": [
            technology["normalized_key"]
            for technology in results
        ],

        "technologies": results
    }


# ==========================================
# Compare Technology Names
# ==========================================

def technologies_match(
    first_technology: str,
    second_technology: str
) -> bool:

    first = normalize_technology(
        first_technology
    )

    second = normalize_technology(
        second_technology
    )

    return (
        first["normalized_key"]
        == second["normalized_key"]
    )
