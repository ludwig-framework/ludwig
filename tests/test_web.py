"""
Tests for Ludwig web module
"""

import json
from unittest.mock import patch

import pytest
from ludwig.web import Web


def request(web, path):
    return web._handle_request("GET", path, {}, None)


@pytest.fixture
def public(tmp_path):
    """Static directory with secrets next to it, including a name-prefix sibling."""
    directory = tmp_path / "public"
    (directory / "css").mkdir(parents=True)
    (directory / "hello.txt").write_text("hello")
    (directory / "my file.txt").write_text("spaced")
    (directory / "css" / "site.css").write_text("body {}")
    (tmp_path / "secret.txt").write_text("secret")
    (tmp_path / "public-private").mkdir()
    (tmp_path / "public-private" / "secret.txt").write_text("secret")
    return directory


@pytest.fixture
def web(public):
    web = Web()
    web.static("/static", str(public))
    return web


def symlink(link, target, **kwargs):
    try:
        link.symlink_to(target, **kwargs)
    except OSError:
        pytest.skip("symlinks are not available")


class TestStaticFiles:
    """Test static file serving."""

    @pytest.mark.parametrize("path,body,content_type", [
        ("/static/hello.txt", b"hello", "application/octet-stream"),
        ("/static/css/site.css", b"body {}", "text/css"),
        ("/static/css/../hello.txt", b"hello", "application/octet-stream"),
        ("/static/my%20file.txt", b"spaced", "application/octet-stream"),
    ])
    def test_serves_files(self, web, path, body, content_type):
        response = request(web, path)
        assert (response.status, response.body) == (200, body)
        assert response.content_type == content_type

    @pytest.mark.parametrize("path", [
        "/static/../secret.txt",
        "/static/css/../../secret.txt",
        "/static/../public-private/secret.txt",
        "/static/%2e%2e/secret.txt",
        "/static/..%2fsecret.txt",
        "/static%2f%2E%2E%2Fsecret.txt",
        "/static/%252e%252e/secret.txt",
        "/static/hello.txt%00",
    ])
    def test_traversal_is_not_found(self, web, path):
        response = request(web, path)
        assert (response.status, response.body) == (404, "Not Found")

    def test_absolute_path_is_not_served(self, web, public):
        secret = public.parent / "secret.txt"
        assert request(web, f"/static/{secret}").status == 404
        assert request(web, f"/static/%2f{secret}").status == 404

    def test_symlink_outside_is_not_found(self, web, public):
        symlink(public / "link.txt", public.parent / "secret.txt")
        symlink(public / "linkdir", public.parent, target_is_directory=True)
        assert request(web, "/static/link.txt").status == 404
        assert request(web, "/static/linkdir/secret.txt").status == 404

    def test_symlink_inside_is_served(self, web, public):
        symlink(public / "link.txt", public / "hello.txt")
        assert request(web, "/static/link.txt").body == b"hello"

    def test_static_directory_may_be_a_symlink(self, public):
        link = public.parent / "assets"
        symlink(link, public, target_is_directory=True)
        web = Web()
        web.static("/static", str(link))
        assert request(web, "/static/hello.txt").body == b"hello"
        assert request(web, "/static/../secret.txt").status == 404

    @pytest.mark.parametrize("prefix", ["/static", "/static/"])
    def test_prefix_respects_path_boundary(self, public, prefix):
        (public / "foo").write_text("foo")
        web = Web()
        web.static(prefix, str(public))
        web.get("/staticfoo")(lambda req: "route")
        assert request(web, "/static/foo").body == b"foo"
        assert request(web, "/staticfoo").body == "route"
        assert request(web, "/statichello.txt").status == 404

    def test_root_prefix_falls_through_to_routes(self, public):
        web = Web()
        web.static("/", str(public))
        web.get("/api")(lambda req: "route")
        assert request(web, "/hello.txt").body == b"hello"
        assert request(web, "/api").body == "route"
        assert request(web, "/../secret.txt").status == 404


class TestErrors:
    """Test that internal errors stay internal unless debug is on."""

    @pytest.fixture
    def failing(self):
        web = Web()

        @web.get("/fail")
        def fail(req):
            raise RuntimeError("password=hunter2")

        return web

    def test_error_text_is_hidden_but_logged(self, failing, caplog):
        response = request(failing, "/fail")
        assert response.status == 500
        assert json.loads(response.body) == {"error": "Internal Server Error"}
        assert "hunter2" in caplog.text

    @pytest.mark.parametrize("debug,error", [
        (True, "password=hunter2"),
        (False, "Internal Server Error"),
    ])
    def test_run_debug_controls_error_text(self, failing, debug, error):
        with patch.object(failing, "_run_server"):
            failing.run(debug=debug)
        assert json.loads(request(failing, "/fail").body) == {"error": error}

    def test_unreadable_static_file_hides_error(self, web, public):
        with patch("builtins.open", side_effect=PermissionError(f"denied: {public}")):
            response = request(web, "/static/hello.txt")
        assert response.status == 500
        assert json.loads(response.body) == {"error": "Internal Server Error"}
