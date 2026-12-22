"""Local call log of the add-on stdio process (SIB-EXP-ONBOARD-001 C-B3, D12).

read_guide and read_brief are answered in this process and never reach the service recorder. One JSON line per call
shows the owner that the agent read them. Returned content is never written, and logging never breaks a call.
"""
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

JAKARTA = timezone(timedelta(hours=7))


def log_local_call(tool, args, ok, nbytes, env=os.environ, now=None):
    root = env.get('SIBAMBO_LOCAL_RUN_ROOT')
    if not root:
        return
    at = (now or datetime.now(JAKARTA)).astimezone(JAKARTA)
    line = json.dumps({'t': at.isoformat(timespec='milliseconds'), 'slot': env.get('SIBAMBO_CLIENT_SLOT', ''), 'pid': os.getpid(),
                       'tool': tool, 'args': args, 'ok': ok, 'bytes': nbytes}, ensure_ascii=False)
    try:
        folder = Path(root) / 'local-calls'
        folder.mkdir(parents=True, exist_ok=True)
        with (folder / f'{at:%Y-%m-%d}.jsonl').open('a', encoding='utf-8', newline='\n') as log:
            log.write(line + '\n')
    except (OSError, ValueError):
        pass
