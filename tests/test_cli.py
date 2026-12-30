"""
Tests for Ludwig CLI
"""

import pytest
import subprocess
import sys
import tempfile
import os
import shutil


class TestCLI:
    """Test CLI commands."""
    
    def test_version(self):
        """Test ludwig version command."""
        result = subprocess.run(
            [sys.executable, "-m", "ludwig.cli", "version"],
            capture_output=True,
            text=True,
            check=True,
        )
        assert "Ludwig" in result.stdout
    
    def test_new_project_basic(self):
        """Test creating basic project."""
        with tempfile.TemporaryDirectory() as tmpdir:
            project_path = os.path.join(tmpdir, "test-project")
            
            subprocess.run(
                [sys.executable, "-m", "ludwig.cli", "new", project_path, "--template", "basic"],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                check=True,
            )
            
            # Check app.py created
            assert os.path.exists(os.path.join(project_path, "app.py"))
            assert os.path.exists(os.path.join(project_path, "requirements.txt"))
            assert os.path.exists(os.path.join(project_path, "README.md"))
    
    def test_new_project_api(self):
        """Test creating API project."""
        with tempfile.TemporaryDirectory() as tmpdir:
            project_path = os.path.join(tmpdir, "api-project")
            
            subprocess.run(
                [sys.executable, "-m", "ludwig.cli", "new", project_path, "--template", "api"],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                check=True,
            )
            
            assert os.path.exists(os.path.join(project_path, "app.py"))
            
            # Check API template content
            with open(os.path.join(project_path, "app.py")) as f:
                content = f.read()
                assert "Model" in content
                assert "@app.get" in content
    
    def test_new_project_robot(self):
        """Test creating robot project."""
        with tempfile.TemporaryDirectory() as tmpdir:
            project_path = os.path.join(tmpdir, "robot-project")
            
            subprocess.run(
                [sys.executable, "-m", "ludwig.cli", "new", project_path, "--template", "robot"],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                check=True,
            )
            
            assert os.path.exists(os.path.join(project_path, "app.py"))
            
            with open(os.path.join(project_path, "app.py")) as f:
                content = f.read()
                assert "Robot" in content


def test_generated_requirements_point_to_ludwig_framework(tmp_path):
    from ludwig.cli import create_project

    for template in ("basic", "api", "assistant", "vision", "chatbot"):
        project = tmp_path / template
        create_project(str(project), template)
        requirements = (project / "requirements.txt").read_text().splitlines()
        assert requirements[0] == (
            "ludwig-framework @ git+https://github.com/ludwig-framework/ludwig.git@main"
        )
        assert "ludwig" not in requirements
        if template in ("assistant", "vision", "chatbot"):
            assert "openai" in requirements


def test_new_project_with_cp1252_stdout(tmp_path, monkeypatch):
    """Windows pipes can use a code page that cannot encode a check mark."""
    monkeypatch.setenv("PYTHONIOENCODING", "cp1252")
    result = subprocess.run(
        [sys.executable, "-m", "ludwig.cli", "new", "example"],
        cwd=tmp_path,
        capture_output=True,
        encoding="cp1252",
    )
    assert result.returncode == 0, result.stderr
    assert "Created project: example" in result.stdout
    assert (tmp_path / "example" / "app.py").is_file()
