"""Generate pages for the `charz_input` API reference."""
# This script is indended for libraries that define a public API

import ast
from pathlib import Path
from typing import cast

from docspec import Class, Function, Indirection, Module, Variable
from pydoc_markdown.contrib.loaders.python import PythonLoader
from pydoc_markdown.interfaces import Context
from pydoc_markdown_havsalt import RuffMarkdownRenderer

type Ident = str
type MemberType = Module | Variable | Function | Class | Indirection


PROJECT_TITLE = "Charz Input"
ROOT = Path.cwd()  # Run this script when in project folder
DOCS = ROOT / "docs"
SOURCE_DIR = ROOT / "src"
OUTPUT_DIR = DOCS / "API"
INDEX_MD = DOCS / "index.md"

HEADER_LEVELS = {
    "Module": 1,
    "Function": 2,
    "Class": 2,
    "Variable": 3,
    "Method": 3,
}


def get_dunder_all(module: Module) -> Variable | None:
    # Try find `Variable(name="__all__", ...)`
    for member in module.members:
        if member.name == "__all__":
            return cast("Variable", member)
    return None


def to_title_case(name: str) -> str:
    return name.replace("_", " ").replace("-", " ").title()


def is_dunder(ident: Ident) -> bool:
    return (
        ident.startswith("__")  #:
        and ident.endswith("__")
        and len(ident) > 4  # ruff: ignore[magic-value-comparison]
    )


def get_public_members(
    module: Module,
    public_idents: list[Ident],
) -> dict[Ident, MemberType]:
    public_members: dict[Ident, MemberType] = {}
    for member in module.members:
        member_ident = member.name.rsplit(".", maxsplit=1)[-1]
        if member_ident in public_idents:
            # TODO: Don't just ban `Indirection`, but make it match worse than direct
            if isinstance(member, Indirection):
                continue
            public_members[member_ident] = member
    return public_members


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)

    context = Context(directory=".")

    loader = PythonLoader(search_path=[str(SOURCE_DIR)])
    loader.init(context)

    renderer = RuffMarkdownRenderer(
        insert_header_anchors=True,
        render_page_title=True,
        code_headers=True,
        render_module_header=False,
        header_level_by_type=HEADER_LEVELS,
        descriptive_class_title=False,
        add_member_class_prefix=True,
    )
    renderer.init(context)

    loaded_modules = list(loader.load())

    top_module = loaded_modules.pop(0)
    if (static_var := get_dunder_all(top_module)) is not None:
        assert static_var.value is not None
        public_idents: list[str] = ast.literal_eval(static_var.value)
    else:
        print("Did not find `__all__`")
        INDEX_MD.write_text(f"# {PROJECT_TITLE}")
        return

    # Create a page for each module that exposes some of the public API
    public_idents_to_md_path: dict[Ident, Path] = {}
    for module in loaded_modules:
        if (public_members := get_public_members(module, public_idents)) is None:
            continue
        module.members = list(public_members.values())
        module_name = module.name.rsplit(".", maxsplit=1)[-1]

        # If marked as local, but contains public API
        if module_name.startswith("_") and not is_dunder(module_name):
            module_name = module_name[1:]

        filename = f"{module_name}.md"
        filepath = OUTPUT_DIR / filename

        renderer.filename = str(filepath)
        for ident in public_members:
            public_idents_to_md_path[ident] = filepath.relative_to(str(DOCS))
        renderer.page_title = to_title_case(module_name)
        renderer.render([module])

        print(f"Generated: {filepath}")

    print("Ident to Markdown:")
    for ident, path in public_idents_to_md_path.items():
        print(" ", ident, "->", path)

    # Create `index.md`
    template = [
        f"# {to_title_case(top_module.name)}",
        "",
        "## Public API",
        "",
        *(
            f"- [{ident}]({md_path})"
            for ident, md_path in public_idents_to_md_path.items()
        ),
        "",
    ]

    rendered_index = "\n".join(template)
    INDEX_MD.write_text(rendered_index)


if __name__ == "__main__":
    main()
