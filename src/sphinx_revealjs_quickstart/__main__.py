import argparse
import importlib.resources
from pathlib import Path

from sphinx.cmd.quickstart import generate
from sphinx.cmd.quickstart import get_parser as sphinx_get_parser
from sphinx.cmd.quickstart import valid_dir
from sphinx.util.console import bold
from sphinx.util.template import SphinxRenderer


def render_package_template(template_name: str, context: dict[str, object]) -> str:
    template_path = importlib.resources.files("sphinx_revealjs_quickstart").joinpath(
        "templates", template_name
    )
    return SphinxRenderer.render_from_file(template_path, context)


def main():
    parser = argparse.ArgumentParser(
        parents=[sphinx_get_parser()],
        conflict_handler="resolve",
    )
    parser.add_argument("--github-pages", action="store_true", default=False)
    args = parser.parse_args()
    separate_source_dir = args.sep if args.sep is not None else True
    project_dir = Path(args.path)
    source_dir_name = "source" if separate_source_dir else "."
    build_dir_name = "build" if separate_source_dir else f"{args.dot}build"
    source_dir = project_dir / source_dir_name

    files_to_write = (source_dir / "conf.py", project_dir / "Makefile")
    if any(path.exists() for path in files_to_write) or not valid_dir(
        {
            "path": args.path,
            "sep": separate_source_dir,
            "dot": args.dot,
            "master": args.master,
            "suffix": args.suffix,
        }
    ):
        print()
        print(
            bold(
                "Error: specified path is not a directory, or sphinx files already exist."
            )
        )
        print(
            "sphinx-revealjs-quickstart only generates into an empty directory. "
            "Please specify a new root path."
        )
        return 1

    generate(
        {
            "quiet": True,
            "project": args.project,
            "author": args.author,
            "version": args.version,
            "release": args.release,
            "language": args.language,
            "sep": separate_source_dir,
            "makefile": False,
            "batchfile": False,
            "extensions": [
                "sphinx.ext.githubpages",
                "sphinx_revealjs",
                "sphinx_revealjs.ext.footnotes",
                "sphinx_design",
                "sphinx_new_tab_link",
                "sphinxcontrib.budoux",
                "sphinx_revealjs.ext.footnotes",
                "sphinx_revealjs_copycode",
                "sphinx_revealjs_ext_codeblock",
            ],
            "master": args.master,
            "path": args.path,
            "dot": args.dot,
            "suffix": args.suffix,
        },
        overwrite=False,
    )

    context: dict[str, object] = {
        "github_pages": args.github_pages,
        "source_dir": source_dir_name,
        "build_dir": build_dir_name,
    }

    common_css_file = source_dir / "_static" / "css" / "common.css.jinja"
    common_css_file.parent.mkdir(parents=True, exist_ok=True)
    common_css_file.write_text(
        render_package_template("common.css.jinja", context) + "\n",
        encoding="utf-8",
    )

    with (source_dir / "conf.py").open("a", encoding="utf-8") as confpy:
        confpy.write(render_package_template("conf_append.py.jinja", context) + "\n")

    makefile = project_dir / "Makefile"
    makefile.write_text(
        render_package_template("Makefile.jinja", context) + "\n",
        encoding="utf-8",
    )

    if args.github_pages:
        actions_file = project_dir / ".github" / "workflows" / "publish-pages.yml"
        actions_file.parent.mkdir(parents=True, exist_ok=True)
        actions_file.write_text(
            render_package_template("publish-pages.yml.jinja", context) + "\n",
            encoding="utf-8",
        )

        page_html_file = source_dir / "_templates" / "page.html"
        page_html_file.parent.mkdir(parents=True, exist_ok=True)
        page_html_file.write_text(
            render_package_template("page.html.jinja", context) + "\n",
            encoding="utf-8",
        )

        print(bold("Configure html_context in source/conf.py"))
