import pytest
from click.testing import CliRunner

from prefixer import cli
from prefixer.core.exceptions import NoPrefixError
from prefixer.providers.classes import PrefixProvider


class UndetectedProvider(PrefixProvider):
    """Knows an app id, but cannot resolve a prefix for it (as Steam does for a game
    that has never been launched)."""

    def get_prefixes(self) -> dict[str, str]:
        return {'Some Game': '12345'}

    def get_prefix(self, id: str):
        return None

    def get_prefix_by_index(self, index):
        return None


@pytest.fixture
def undetected_provider(monkeypatch):
    monkeypatch.setattr(cli, 'load_providers', lambda: None)
    monkeypatch.setattr(cli, 'provider_reg', {'undetected': UndetectedProvider})


@pytest.mark.parametrize('app_id', ['12345', 'Some Game'])
def test_unresolvable_prefix_raises_no_prefix_error(undetected_provider, app_id):
    result = CliRunner().invoke(cli.prefixer, [app_id, 'info'])

    assert isinstance(result.exception, NoPrefixError), repr(result.exception)
