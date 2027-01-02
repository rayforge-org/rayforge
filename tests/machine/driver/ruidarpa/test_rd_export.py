from pathlib import Path

import pytest
from ruida_pa.rpalib.rpa_swizzler import RpaSwizzler
from ruida_pa.rpalib.ruida_transcoder import RdEncoder
from ruida_pa.rpascript.encoding import encode_command
from ruida_pa.rpascript.interpreter import ScriptParser
from ruida_pa.ruidadriver.rd_gluescript import GlueScript

from rayforge.image.ruida.parser import RuidaParser
from rayforge.machine.driver.ruidarpa.rd_export import export_rd

TRANSCRIPT = """\
declare_job('test', 'MACHINE')
declare_layer('layer', '#ff0000')
move_xy_to(1, 2)
cut_xy_to(3, 4)
end_job()
"""


def test_export_has_complete_job_and_driver_checksum():
    exported = export_rd(TRANSCRIPT, True)
    assert exported[:10] == b"RDWORKV\x00\x00\x00"
    raw = RpaSwizzler(magic=0x88).unswizzle(bytearray(exported[10:]))
    assert raw[-8:-6] == b"\xe5\x05"
    assert raw[-1] == 0xD7

    script = GlueScript()
    lines: list[str] = []
    lines.extend(TRANSCRIPT.splitlines())
    script.stage_gluescript(lines)
    parser = ScriptParser()
    encoder = RdEncoder()
    checksum = 0
    for command in parser.parse_lines(script.rpascript):
        packet = encode_command(
            command, parser.mnemonic_map, parser.mt_map, encoder
        )
        if packet[0] not in (0xA7, 0xDA) and packet[:2] != b"\xe5\x05":
            checksum += sum(packet)
    stored = 0
    for byte in raw[-6:-1]:
        stored = (stored << 7) | byte
    assert stored == checksum


def test_export_round_trips_representative_job():
    transcript = (
        Path(__file__).parent / "golden" / "transcript.cglu"
    ).read_text(encoding="utf-8")
    job = RuidaParser(export_rd(transcript, True)).parse()
    assert len(job.layers) == 3


def test_export_rejects_incomplete_job():
    with pytest.raises((ValueError, RuntimeError)):
        export_rd("declare_job('unfinished')", True)
