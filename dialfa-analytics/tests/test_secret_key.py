"""SECRET_KEY firma la cookie de sesión del login. Antes, sin la variable, la app usaba una constante escrita en el
código de un repositorio público: cualquiera podía firmarse una sesión de admin. Ahora, sin la variable, la clave es
al azar (nunca una constante), la comparten los workers de gunicorn de un mismo contenedor (si no, cada request
caería en un worker con otra clave y el login se rompería), y el arranque lo avisa sin decir la clave."""
import importlib
import logging
import os
import subprocess
import sys

import dotenv
import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _config(monkeypatch, tmp_path=None, secret_key=None):
    """config.py recargado con SECRET_KEY puesta o no, sin leer ningún .env y con la carpeta temporal en tmp_path."""
    monkeypatch.setattr(dotenv, "load_dotenv", lambda *a, **k: False)
    if secret_key is None:
        monkeypatch.delenv("SECRET_KEY", raising=False)
    else:
        monkeypatch.setenv("SECRET_KEY", secret_key)
    if tmp_path is not None:
        monkeypatch.setattr("tempfile.tempdir", str(tmp_path))
    import config
    return importlib.reload(config)


@pytest.fixture(autouse=True)
def _config_como_estaba():
    yield
    import config
    importlib.reload(config)   # con el entorno ya restaurado por monkeypatch


def test_con_la_variable_se_usa_la_variable(monkeypatch, tmp_path):
    c = _config(monkeypatch, tmp_path, secret_key="la-del-entorno")
    assert c.Config.SECRET_KEY == "la-del-entorno" and c.Config.SECRET_KEY_FROM_ENV is True
    assert os.listdir(tmp_path) == []          # no se escribe nada cuando la variable está


def test_sin_la_variable_la_clave_es_al_azar_no_una_constante(monkeypatch, tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    a = _config(monkeypatch, tmp_path / "a", None)
    clave_a, del_entorno = a.Config.SECRET_KEY, a.Config.SECRET_KEY_FROM_ENV
    clave_b = _config(monkeypatch, tmp_path / "b", None).Config.SECRET_KEY
    assert del_entorno is False
    assert len(clave_a) == 64 and int(clave_a, 16) >= 0      # 32 bytes al azar, en hex
    assert clave_a != clave_b                                # otro contenedor, otra clave: no hay constante


def test_sin_la_variable_dos_workers_del_mismo_contenedor_comparten_la_clave(monkeypatch, tmp_path):
    uno = _config(monkeypatch, tmp_path, None).Config.SECRET_KEY
    otro = _config(monkeypatch, tmp_path, None).Config.SECRET_KEY
    assert uno == otro


def test_workers_que_arrancan_a_la_vez_terminan_con_la_misma_clave(tmp_path):
    # procesos de verdad, como los 4 workers de gunicorn: la creación del archivo es atómica y gana uno solo
    env = {k: v for k, v in os.environ.items() if k != "SECRET_KEY"}
    env.update(TMPDIR=str(tmp_path), TEMP=str(tmp_path), TMP=str(tmp_path))
    codigo = ("import dotenv; dotenv.load_dotenv = lambda *a, **k: False\n"
              "import config, hashlib\n"
              "print(config.Config.SECRET_KEY_FROM_ENV, hashlib.sha256(config.Config.SECRET_KEY.encode()).hexdigest())")
    procesos = [subprocess.Popen([sys.executable, "-c", codigo], cwd=RAIZ, env=env, stdout=subprocess.PIPE, text=True)
                for _ in range(6)]
    salidas = [p.communicate(timeout=60)[0].strip() for p in procesos]
    assert all(p.returncode == 0 for p in procesos)
    assert len(set(salidas)) == 1 and salidas[0].startswith("False ")
    assert len(os.listdir(tmp_path)) == 1      # la clave y ningún temporal olvidado


def test_si_la_carpeta_no_sirve_la_clave_es_al_azar_por_proceso(monkeypatch, tmp_path):
    c = _config(monkeypatch, tmp_path, None)
    no_existe = str(tmp_path / "no" / "existe")
    uno, otro = c.shared_random_key(no_existe), c.shared_random_key(no_existe)
    assert len(uno) == 64 and len(otro) == 64 and uno != otro


def test_un_archivo_que_no_es_una_clave_no_se_usa(monkeypatch, tmp_path):
    c = _config(monkeypatch, tmp_path, None)
    carpeta = tmp_path / "plantado"
    carpeta.mkdir()
    (carpeta / c.SECRET_KEY_FILE).write_text("corta")
    clave = c.shared_random_key(str(carpeta))
    assert clave != "corta" and len(clave) == 64


@pytest.mark.skipif(not hasattr(os, "getuid"), reason="permisos POSIX")
def test_un_archivo_legible_por_otros_no_se_usa(monkeypatch, tmp_path):
    c = _config(monkeypatch, tmp_path, None)
    carpeta = tmp_path / "abierto"
    carpeta.mkdir()
    plantada = "a" * 64
    (carpeta / c.SECRET_KEY_FILE).write_text(plantada)
    os.chmod(carpeta / c.SECRET_KEY_FILE, 0o644)
    assert c.shared_random_key(str(carpeta)) != plantada


def _app(monkeypatch, tmp_path, secret_key):
    for v in ("DB_USER", "DB_PASSWORD", "SPISA_PG_URL", "ADMIN_USERNAME", "ADMIN_PASSWORD_HASH"):
        monkeypatch.delenv(v, raising=False)
    c = _config(monkeypatch, tmp_path, secret_key)
    import app as app_mod
    importlib.reload(app_mod)
    return c, app_mod.create_app()


def test_la_app_arranca_sin_la_variable_y_lo_avisa_sin_decir_la_clave(monkeypatch, tmp_path, caplog):
    with caplog.at_level(logging.WARNING):
        c, a = _app(monkeypatch, tmp_path, None)
    assert a.config["SECRET_KEY"] == c.Config.SECRET_KEY and len(a.config["SECRET_KEY"]) == 64
    assert "SECRET_KEY" in caplog.text and a.config["SECRET_KEY"] not in caplog.text


def test_la_app_con_la_variable_no_avisa(monkeypatch, tmp_path, caplog):
    with caplog.at_level(logging.WARNING):
        _, a = _app(monkeypatch, tmp_path, "la-del-entorno")
    assert a.config["SECRET_KEY"] == "la-del-entorno"
    assert "SECRET_KEY" not in caplog.text


def test_ningun_archivo_que_corre_trae_una_clave_escrita():
    # la regresión que importa: que nadie vuelva a escribir un valor al lado de SECRET_KEY
    import re
    literal = re.compile(r"SECRET_KEY['\"]?\]?\s*=\s*(os\.environ\.get\([^)]*\)\s*or\s*)?['\"]")
    for nombre in ("config.py", "app.py"):
        with open(os.path.join(RAIZ, nombre), encoding="utf-8") as f:
            assert not literal.search(f.read()), nombre
