import importlib.util
import struct
from pathlib import Path

spec = importlib.util.spec_from_file_location('ocioso', Path(__file__).parent.parent / 'ocioso-pi.py')
ocioso = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ocioso)


def event(etype):
    return struct.pack(ocioso.EVENT_FMT, 0, 0, etype, 0, 0)


def test_atividade_tecla_mouse_toque():
    for t in (ocioso.EV_KEY, ocioso.EV_REL, ocioso.EV_ABS):
        assert ocioso.has_activity(event(0) + event(t))


def test_sem_atividade_so_sincronizacao():
    assert not ocioso.has_activity(event(0) * 5)
    assert not ocioso.has_activity(b'')
    assert not ocioso.has_activity(b'\x00' * (ocioso.EVENT_SIZE - 1))


def test_exclusao_por_nome():
    assert ocioso.is_excluded('vc4-hdmi-0', ['vc4-hdmi'])
    assert ocioso.is_excluded('VC4-HDMI HDMI Jack', ['vc4-hdmi'])
    assert not ocioso.is_excluded('Teclado USB', ['vc4-hdmi'])


def test_config_padrao():
    secs, exclude, dry, warns = ocioso.load_config({})
    assert secs == 40 * 60 and exclude == ['vc4-hdmi'] and not dry and not warns


def test_minimo_fora_do_teste():
    secs, _, _, warns = ocioso.load_config({'IDLE_MINUTES': '0.5'})
    assert secs == ocioso.MIN_MINUTES * 60 and warns


def test_valor_pequeno_permitido_em_teste():
    secs, _, dry, warns = ocioso.load_config({'IDLE_MINUTES': '0.5', 'DRY_RUN': '1'})
    assert secs == 30 and dry and not warns


def test_valor_invalido():
    for raw in ('abc', '-3', '0'):
        secs, _, _, warns = ocioso.load_config({'IDLE_MINUTES': raw})
        assert secs == 40 * 60 and warns
