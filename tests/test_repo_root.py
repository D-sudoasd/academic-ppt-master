from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import config  # noqa: E402
import project_manager  # noqa: E402
import update_repo  # noqa: E402


class RepoRootTests(unittest.TestCase):
    def test_repo_root_resolves_to_repository_directory(self) -> None:
        expected = REPO_DIR.resolve()
        self.assertEqual(config.PROJECT_ROOT.resolve(), expected)
        self.assertEqual(config.REPO_ROOT.resolve(), expected)
        self.assertEqual(project_manager.REPO_ROOT.resolve(), expected)
        self.assertEqual(update_repo.REPO_ROOT.resolve(), expected)
        self.assertEqual(update_repo.REQUIREMENTS_FILE.resolve(), expected / "requirements.txt")
        self.assertTrue(update_repo.REQUIREMENTS_FILE.is_file())

    def test_parent_domain_paths_are_not_treated_as_inside_repo_root(self) -> None:
        sibling_path = REPO_DIR.parent / "good-story" / "SKILL.md"
        grandparent_path = REPO_DIR.parent.parent / "README.md"
        self.assertFalse(project_manager.is_within_path(sibling_path, project_manager.REPO_ROOT))
        self.assertFalse(project_manager.is_within_path(grandparent_path, project_manager.REPO_ROOT))
        self.assertTrue(project_manager.is_within_path(REPO_DIR / "SKILL.md", project_manager.REPO_ROOT))

    def test_import_sources_from_outside_repo_copies_without_moving_source(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            manager = project_manager.ProjectManager(base_dir=tmp_path / "projects")
            project_path = Path(manager.init_project("smoke", base_dir=str(tmp_path / "projects")))
            external_source = tmp_path / "external_notes.md"
            external_source.write_text("# Notes\n\nTest content.\n", encoding="utf-8")

            summary = manager.import_sources(str(project_path), [str(external_source)])

            self.assertTrue(external_source.is_file(), "external source must be copied, not moved")
            self.assertEqual(len(summary["archived"]), 1)
            self.assertTrue(Path(summary["archived"][0]).is_file())

    def test_resolve_repo_root_supports_nested_skills_layout_and_isolated_install(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            installed_skill = tmp_path / "home" / ".agents" / "skills" / "academic-ppt-master"
            installed_skill.mkdir(parents=True)
            (installed_skill / "SKILL.md").write_text("---\nname: academic-ppt-master\n---\n", encoding="utf-8")
            self.assertEqual(
                project_manager._resolve_repo_root(installed_skill),
                installed_skill.resolve(),
            )

            legacy_repo = tmp_path / "legacy-repo"
            nested_skill = legacy_repo / "skills" / "academic-ppt-master"
            nested_skill.mkdir(parents=True)
            (legacy_repo / ".git").mkdir()
            self.assertEqual(
                project_manager._resolve_repo_root(nested_skill),
                legacy_repo.resolve(),
            )


if __name__ == "__main__":
    unittest.main()
