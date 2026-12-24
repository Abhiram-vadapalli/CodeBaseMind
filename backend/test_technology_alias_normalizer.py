
from backend.analysis.technology_alias_normalizer import (
    normalize_technology,
    normalize_technology_list,
    technologies_match,
    TECHNOLOGY_ALIAS_LOOKUP
)


# ==========================================
# Test Technology Aliases
# ==========================================

def test_technology_aliases():

    test_cases = [

        ("python3", "Python"),

        ("sklearn", "Scikit-learn"),

        ("postgres", "PostgreSQL"),

        ("reactjs", "React"),

        ("np", "NumPy"),

        ("chromadb", "ChromaDB"),

        (
            "sentence_transformers",
            "Sentence Transformers"
        ),

        ("fast api", "FastAPI"),

        ("tree_sitter", "Tree-sitter"),

        ("rank_bm25", "BM25"),

        ("nx", "NetworkX")
    ]

    for original, expected in test_cases:

        result = normalize_technology(
            original
        )

        assert result[
            "canonical_name"
        ] == expected

        assert result["recognized"]

        print(
            f"[PASS] {original} -> {expected}"
        )


# ==========================================
# Test Duplicate Removal
# ==========================================

def test_duplicate_removal():

    technologies = [

        "Python",

        "python3",

        "PYTHON",

        "sklearn",

        "Scikit-learn",

        "postgres",

        "PostgreSQL"
    ]

    result = normalize_technology_list(
        technologies
    )

    assert result[
        "total_input_technologies"
    ] == 7

    assert result[
        "total_unique_technologies"
    ] == 3

    assert result[
        "total_duplicates_removed"
    ] == 4

    assert result[
        "canonical_technologies"
    ] == [

        "Python",

        "Scikit-learn",

        "PostgreSQL"
    ]

    print("[PASS] Technology duplicate removal")


# ==========================================
# Test Unknown Technologies
# ==========================================

def test_unknown_technologies():

    result = normalize_technology(
        "CustomAnalyticsEngine"
    )

    assert not result["recognized"]

    assert result[
        "canonical_name"
    ] == "CustomAnalyticsEngine"

    assert technologies_match(
        "CustomAnalyticsEngine",
        "customanalyticsengine"
    )

    print("[PASS] Unknown technology preservation")


# ==========================================
# Test Technology Comparison
# ==========================================

def test_technology_comparison():

    assert technologies_match(
        "sklearn",
        "Scikit-learn"
    )

    assert technologies_match(
        "  FAST API  ",
        "FastAPI"
    )

    assert technologies_match(
        "postgres",
        "PostgreSQL"
    )

    assert not technologies_match(
        "Java",
        "JavaScript"
    )

    assert not technologies_match(
        "C",
        "C++"
    )

    assert not technologies_match(
        "C++",
        "C#"
    )

    assert not technologies_match(
        "SQL",
        "PostgreSQL"
    )

    assert not technologies_match(
        "Git",
        "GitPython"
    )

    assert not technologies_match(
        "PostgreSQL",
        "psycopg"
    )

    print("[PASS] Technology comparison")


# ==========================================
# Test Empty Input
# ==========================================

def test_empty_input():

    result = normalize_technology_list([])

    assert result[
        "total_unique_technologies"
    ] == 0

    assert result[
        "canonical_technologies"
    ] == []

    print("[PASS] Empty technology list")

    try:

        normalize_technology("   ")

    except ValueError:

        print("[PASS] Blank technology rejection")

    else:

        raise AssertionError(
            "Blank technology was accepted."
        )


# ==========================================
# Execute Tests
# ==========================================

if __name__ == "__main__":

    print("=" * 60)

    print("TECHNOLOGY ALIAS NORMALIZATION TEST")

    print("=" * 60)

    print(
        "Registered alias keys:",
        len(TECHNOLOGY_ALIAS_LOOKUP)
    )

    test_technology_aliases()

    test_duplicate_removal()

    test_unknown_technologies()

    test_technology_comparison()

    test_empty_input()

    print("\n" + "=" * 60)

    print(
        "ALL TECHNOLOGY ALIAS NORMALIZATION TESTS PASSED"
    )

    print("=" * 60)
