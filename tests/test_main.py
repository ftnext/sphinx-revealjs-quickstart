import sys
from pathlib import Path

import pytest
import sphinx.cmd.quickstart as sphinx_quickstart

from sphinx_revealjs_quickstart.__main__ import main


def test_main_without_language(tmp_path, monkeypatch):
    monkeypatch.setattr(sphinx_quickstart.time, "strftime", lambda _fmt: "2099")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        ["sphinx-revealjs-quickstart", "-p", "Demo", "-a", "Alice"],
    )

    main()

    conf_text = (tmp_path / "source" / "conf.py").read_text()
    assert "language" not in conf_text


def test_main_generates_project_files(tmp_path, monkeypatch):
    monkeypatch.setattr(sphinx_quickstart.time, "strftime", lambda _fmt: "2099")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        ["sphinx-revealjs-quickstart", "-p", "Demo", "-a", "Alice", "-l", "ja"],
    )

    main()

    conf_path = tmp_path / "source" / "conf.py"
    css_path = tmp_path / "source" / "_static" / "css" / "common.css.jinja"
    index_path = tmp_path / "source" / "index.rst"
    makefile_path = tmp_path / "Makefile"
    actions_path = tmp_path / ".github" / "workflows" / "publish-pages.yml"
    page_html_path = tmp_path / "source" / "_templates" / "page.html"

    assert conf_path.exists()
    assert css_path.exists()
    assert index_path.exists()
    assert makefile_path.exists()
    assert not actions_path.exists()
    assert not page_html_path.exists()

    expected_dir = Path(__file__).parent / "expected"
    expected_conf = (expected_dir / "conf.py").read_text()
    expected_css = (expected_dir / "common.css.jinja").read_text()
    expected_makefile = (expected_dir / "Makefile").read_text()

    assert conf_path.read_text() == expected_conf
    assert css_path.read_text() == expected_css
    assert makefile_path.read_text() == expected_makefile


def test_main_with_github_pages(tmp_path, monkeypatch):
    monkeypatch.setattr(sphinx_quickstart.time, "strftime", lambda _fmt: "2099")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "sphinx-revealjs-quickstart",
            "-p",
            "Demo",
            "-a",
            "Alice",
            "-l",
            "ja",
            "--github-pages",
        ],
    )

    main()

    actions_path = tmp_path / ".github" / "workflows" / "publish-pages.yml"
    page_html_path = tmp_path / "source" / "_templates" / "page.html"

    assert actions_path.exists()
    assert page_html_path.exists()

    conf_text = (tmp_path / "source" / "conf.py").read_text()
    assert '"twitter_site"' in conf_text
    assert '"site_base_url"' in conf_text
    assert '"highlight_color"' in conf_text


@pytest.mark.parametrize(
    ("dot_args", "build_dir"),
    [([], "_build"), (["--dot", "generated-"], "generated-build")],
)
def test_main_with_no_sep(tmp_path, monkeypatch, dot_args, build_dir):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "sphinx-revealjs-quickstart",
            "-p",
            "Demo",
            "-a",
            "Alice",
            "--no-sep",
            "--github-pages",
            *dot_args,
        ],
    )

    main()

    assert (tmp_path / "conf.py").is_file()
    assert (tmp_path / build_dir).is_dir()
    makefile = (tmp_path / "Makefile").read_text()
    assert f"sphinx-build -M revealjs . {build_dir}\n" in makefile
    assert f"sphinx-build -M clean . {build_dir}\n" in makefile
    workflow = (tmp_path / ".github" / "workflows" / "publish-pages.yml").read_text()
    assert f"rm -r {build_dir}/revealjs/_sources\n" in workflow
    assert f"build_dir: {build_dir}/revealjs\n" in workflow


def test_main_with_language_arg(tmp_path, monkeypatch):
    monkeypatch.setattr(sphinx_quickstart.time, "strftime", lambda _fmt: "2099")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        ["sphinx-revealjs-quickstart", "-p", "Demo", "-a", "Alice", "-l", "ja"],
    )

    main()

    conf_text = (tmp_path / "source" / "conf.py").read_text()
    assert "language = 'ja'" in conf_text


def test_main_generates_all_files_under_project_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(sphinx_quickstart.time, "strftime", lambda _fmt: "2099")
    monkeypatch.chdir(tmp_path)
    project_dir = tmp_path / "demo"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "sphinx-revealjs-quickstart",
            "-p",
            "Demo",
            "-a",
            "Alice",
            "-l",
            "ja",
            str(project_dir),
        ],
    )

    main()

    assert (project_dir / "source" / "conf.py").exists()
    assert (project_dir / "source" / "_static" / "css" / "common.css.jinja").exists()
    assert (project_dir / "source" / "index.rst").exists()
    assert (project_dir / "Makefile").exists()


def test_main_does_not_modify_existing_project(tmp_path, monkeypatch):
    monkeypatch.setattr(sphinx_quickstart.time, "strftime", lambda _fmt: "2099")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        ["sphinx-revealjs-quickstart", "-p", "Demo", "-a", "Alice"],
    )
    main()
    conf_path = tmp_path / "source" / "conf.py"
    makefile_path = tmp_path / "Makefile"
    makefile_path.write_text("# customized Makefile\n")
    conf_text = conf_path.read_text()

    exit_code = main()

    assert exit_code == 1
    assert conf_path.read_text() == conf_text
    assert makefile_path.read_text() == "# customized Makefile\n"


def test_main_does_not_modify_existing_conf_in_project_dir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    project_dir = tmp_path / "demo"
    conf_path = project_dir / "source" / "conf.py"
    conf_path.parent.mkdir(parents=True)
    conf_path.write_text("project = 'Existing'\n")
    monkeypatch.setattr(
        sys,
        "argv",
        ["sphinx-revealjs-quickstart", "-p", "Demo", "-a", "Alice", str(project_dir)],
    )

    exit_code = main()

    assert exit_code == 1
    assert conf_path.read_text() == "project = 'Existing'\n"
    assert not (project_dir / "Makefile").exists()
