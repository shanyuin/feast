import ast
import tomllib
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def get_pyproject_dependencies():
    pyproject_path = PROJECT_ROOT / "feast/pyproject.toml"

    with open(pyproject_path, "rb") as f:
        data = tomllib.load(f)

    # Navigate to [project] -> dependencies
    project_section = data.get("project", {})
    dependencies = project_section.get("dependencies", [])

    return sorted(dependencies)


def get_setup_dependencies():
    setup_path = PROJECT_ROOT / "feast/setup.py"

    with open(setup_path, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read(), filename="setup.py")

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "setup":
            for keyword in node.keywords:
                if keyword.arg == "install_requires":
                    if isinstance(keyword.value, ast.List):
                        return sorted(
                            elt.value
                            for elt in keyword.value.elts
                            if isinstance(elt, ast.Constant)
                        )

    return []


def test_dependencies_are_in_sync():
    pyproject_deps = get_pyproject_dependencies()
    setup_deps = get_setup_dependencies()

    assert pyproject_deps == setup_deps, (
        "Dependencies are not in sync!\n\n"
        f"pyproject.toml: {pyproject_deps}\n"
        f"setup.py: {setup_deps}\n"
    )
