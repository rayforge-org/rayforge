"""Experimental offline export of Ruida jobs."""

from gettext import gettext as _

from ruida_pa.rpalib.rpa_swizzler import RpaSwizzler
from ruida_pa.rpalib.ruida_transcoder import RdEncoder
from ruida_pa.rpascript.encoding import (
    encode_command,
    is_end_job,
    should_include_in_checksum,
)
from ruida_pa.rpascript.interpreter import ScriptParser
from ruida_pa.ruidadriver.rd_gluescript import GlueScript


def export_rd(transcript: str, power_scaling_enabled: bool) -> bytes:
    """Compile a complete GlueScript job without connecting to a controller."""
    job = GlueScript()
    job.set_power_scaling_enabled(power_scaling_enabled)
    job.stage_gluescript(transcript.splitlines())

    parser = ScriptParser()
    commands = [
        command
        for command in parser.parse_lines(job.rpascript)
        if command.get("type") != "new_packet"
    ]
    mnemonics = [command["mnemonic"] for command in commands]
    if (
        mnemonics.count("START_JOB") != 1
        or mnemonics.count("END_JOB") != 1
        or mnemonics.count("EOF") != 1
        or mnemonics[-2:] != ["END_JOB", "EOF"]
    ):
        raise ValueError(
            _("Expected one complete Ruida job ending in END_JOB and EOF")
        )
    if any(mnemonic.startswith("GET_") for mnemonic in mnemonics):
        raise ValueError(_("Ruida job contains a controller query"))

    encoder = RdEncoder()
    encoded: list[bytearray] = []
    checksum = 0
    end_index: int | None = None
    for command in commands:
        raw = encode_command(
            command, parser.mnemonic_map, parser.mt_map, encoder
        )
        if is_end_job(command, parser.mnemonic_map):
            if not command["params"]:
                raw.extend(b"\x00" * 5)
            end_index = len(encoded)
        elif should_include_in_checksum(command, parser.mnemonic_map):
            checksum += sum(raw)
        encoded.append(raw)

    if end_index is None:
        raise ValueError(_("Ruida job is missing its checksum"))
    encoded[end_index][-5:] = encoder.encode_uint35(checksum)
    raw_job = bytearray().join(encoded)
    return b"RDWORKV\x00\x00\x00" + RpaSwizzler(magic=0x88).swizzle(raw_job)
