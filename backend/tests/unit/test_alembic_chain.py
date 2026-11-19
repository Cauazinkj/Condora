"""
Testes da cadeia de migrations do Alembic.

Não precisam de banco: inspecionam só os scripts em alembic/versions.
Se alguém criar uma migration com down_revision errado (dois heads) ou
esquecer a base, o `alembic upgrade head` quebra em ambiente novo.
"""
from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory

BACKEND_DIR = Path(__file__).resolve().parents[2]


def _script_directory() -> ScriptDirectory:
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    return ScriptDirectory.from_config(config)


def test_cadeia_tem_uma_unica_base_000():
    assert _script_directory().get_bases() == ["000"]


def test_cadeia_tem_um_unico_head():
    assert len(_script_directory().get_heads()) == 1


def test_cadeia_e_linear_da_base_ao_head():
    script = _script_directory()
    revisoes = list(script.walk_revisions(base="base", head="heads"))
    assert [r.revision for r in reversed(revisoes)][:8] == [
        "000", "001", "002", "003", "004", "005", "006", "007",
    ]
    assert all(not r.is_merge_point for r in revisoes)
