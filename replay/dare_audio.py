"""Bounded OGG playback through the game's DARE audio backend.

This is a Windows-only port backend, not a recovered native D_PlaySound
handoff. Dialogue references use the existing `sounds\\dialogs\\` join and
are explicitly PORT_ONLY until the native Server-to-Client mapping is proven.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import uuid
from pathlib import Path

from automation.host_paths import assert_writable_target, resolve_host_path
from sound_map import resolve, vo_for_dialogue_ref


class AudioPlaybackError(RuntimeError):
    """The command reference or configured DARE playback route is unavailable."""


MEASURED_PLAYBACK_FLOOR_BYTES = 43279
"""The smallest packaged voice resource DARE actually played, measured.

Iteration 1613 played all 68 placed-corpus references through this DLL: 61 reported
a stable stream position and 7 did not, with **no overlap** — every failing file was
at or below 34303 bytes and every playing file at or above 43279 bytes.

Iteration 1619 showed what the real variable is, with SYNTHESIZED tones from one
encoder (so content and encoder are held constant): 0.5 s never reports a position,
1.0 s and 1.6 s report 88200 once and then 0, and 2.0 s, 2.5 s and 4.0 s hold
176400 — all of them far below 34303 bytes. The boundary is therefore a DURATION of
about 2 s (88200 decoded samples), and a byte count is only a PROXY for it: a long
low-bitrate file could sit below this constant and still play.

Iteration 1620 confirmed the duration reading on the packaged corpus itself: every
one of the 68 placed references decoded with libsndfile, and the split is exactly a
duration split — the longest failing resource is **1.678 s** and the shortest
playing one **2.313 s**, with nothing in between. The constant below is therefore
kept only because the port does not decode OGG at runtime.

Iteration 1618 refined what "fails" means: the position is not a monotone progress
signal (`Ra_Town_Smith\a2` reports 46508 once and then 0; `Canceler\vy_po_delu`
reports 0 and then -1), so a resource below this floor is announced as expected NOT
to report a stable position — not as proof that it was silent.

This is a measured bound from one corpus, not a property of the format: a smaller
resource may still play, and the check below only ever ANNOUNCES the risk.
"""


class DareAudioBackend:
    """Play exact OGG resources via the configured x86 DARE DLL.

    The native DARE module is 32-bit, so a 64-bit game viewer launches the
    Windows x86 PowerShell host as a short-lived audio worker. Each worker owns
    one DARE stream and frees it after the backend file cursor stops advancing.
    The resource copy must live inside the GAME directory: measured in iteration
    1615, the same bytes in `runs/` make `StreamCreateFile` return 0, while in
    `runtime/disposable/work/game` they return a valid token and play. Copies are
    therefore made in the writable `work` tree and removed with the worker.
    """

    def __init__(self, sounds_pak):
        if os.name != 'nt':
            raise AudioPlaybackError('DARE playback requires Windows')
        windows = Path(os.environ.get('WINDIR', r'C:\Windows'))
        host_is_64_bit = sys.maxsize > 2**32
        powershell_root = 'SysWOW64' if host_is_64_bit else 'System32'
        self._powershell = windows / powershell_root / 'WindowsPowerShell' / 'v1.0' / 'powershell.exe'
        baseline_game = resolve_host_path('runtime_base', must_exist=True) / 'game'
        # Measured (iterations 1609/1615): DARE only streams a file that lives
        # inside the game directory. A copy anywhere else gets a valid token,
        # `StreamPlay` returns 1, and the stream slot is already empty at the
        # first position read (-1, error 5). Execution and the resource copy
        # therefore use the writable `work` tree, never `base`. The worker only
        # runs after the work dare.dll is byte-identical to the protected
        # baseline input.
        work_game = resolve_host_path('runtime_work', must_exist=True) / 'game'
        self._game_dir = work_game
        self._play_dir = work_game
        self._dare = work_game / 'dare.dll'
        baseline_dare = baseline_game / 'dare.dll'
        if not self._powershell.is_file():
            raise AudioPlaybackError('Windows x86 PowerShell host is unavailable')
        if not self._dare.is_file() or not baseline_dare.is_file():
            raise AudioPlaybackError('configured work/baseline dare.dll is unavailable')
        if (hashlib.sha256(self._dare.read_bytes()).digest() !=
                hashlib.sha256(baseline_dare.read_bytes()).digest()):
            raise AudioPlaybackError(
                'work dare.dll does not match the protected baseline identity')
        self._sounds_pak = sounds_pak
        self._processes = set()
        self._lock = threading.Lock()
        self._results = []

    def reference_bytes(self, reference):
        """The packaged size of a reference, or None when it does not resolve."""
        raw = resolve(self._sounds_pak, reference)
        if raw is None:
            raw = vo_for_dialogue_ref(self._sounds_pak, reference)
        return None if raw is None else len(raw)

    def play_dialogue_ref(self, reference):
        """Resolve a CScript reference and start asynchronous OGG playback.

        Full `sounds\\...` paths resolve exactly. Short `Kotar\\line.ogg`
        references use the documented case-folded `sounds\\dialogs\\` join;
        treating D_PlaySound references as that resource family is a port-only
        mapping, not a native cross-module finding.
        """
        raw = resolve(self._sounds_pak, reference)
        if raw is None:
            raw = vo_for_dialogue_ref(self._sounds_pak, reference)
        if raw is None:
            raise AudioPlaybackError('no exact sound resource for %r' % reference)
        if not raw.startswith(b'OggS'):
            raise AudioPlaybackError('DARE stream backend currently supports OGG only')

        run_dir = self._new_run_dir()
        audio_path = run_dir / 'resource.ogg'
        assert_writable_target(audio_path, label='DARE audio resource copy')
        try:
            audio_path.write_bytes(raw)
            command = self._worker_command(audio_path)
            process = subprocess.Popen(
                [os.fspath(self._powershell), '-NoProfile', '-NonInteractive',
                 '-EncodedCommand', command],
                cwd=os.fspath(self._game_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
            )
        except Exception:
            self._remove_run_dir(run_dir)
            raise

        with self._lock:
            self._processes.add(process)
        threading.Thread(
            target=self._collect_worker, args=(process, run_dir), daemon=True
        ).start()
        return {
            'reference': reference,
            'status': 'STARTED_PORT_ONLY_DARE_STREAM',
            'worker_pid': process.pid,
            'resource_bytes': len(raw),
        }

    def play_sample_ref(self, reference):
        """Play a short packaged sound (UI click / animation sfx) via the
        DARE Sample API (`SampleLoad` file mode + `SamplePlayEx`).

        Measured 2026-12-15: the file-stream route ends sub-second WAV
        clicks before any cursor report (same ~2 s floor as OGG lines),
        while `SampleLoad(0, path, 0, 0, 8, 0)` returns a handle and
        `SamplePlayEx(handle, 0, 0, 0, 0, 0)` returns a channel for the
        inventory click WAV. The native Client creator passes mode 1 with
        a memory buffer pointer instead (FUN_120c0e78); file mode 0 here
        is the port's equivalent proven route. Exact `sounds\\...` paths
        only; no dialogue join.
        """
        raw = resolve(self._sounds_pak, reference)
        if raw is None:
            raise AudioPlaybackError('no exact sound resource for %r' % reference)
        if raw.startswith(b'OggS'):
            suffix = '.ogg'
        elif raw.startswith(b'RIFF'):
            suffix = '.wav'
        else:
            raise AudioPlaybackError(
                'DARE sample backend supports OGG/WAV resources only')
        run_dir = self._new_run_dir()
        audio_path = run_dir / ('resource' + suffix)
        assert_writable_target(audio_path, label='DARE audio resource copy')
        try:
            audio_path.write_bytes(raw)
            command = self._sample_worker_command(audio_path)
            process = subprocess.Popen(
                [os.fspath(self._powershell), '-NoProfile', '-NonInteractive',
                 '-EncodedCommand', command],
                cwd=os.fspath(self._game_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
            )
        except Exception:
            self._remove_run_dir(run_dir)
            raise
        with self._lock:
            self._processes.add(process)
        threading.Thread(
            target=self._collect_worker, args=(process, run_dir), daemon=True
        ).start()
        return {
            'reference': reference,
            'status': 'STARTED_PORT_ONLY_DARE_SAMPLE',
            'worker_pid': process.pid,
            'resource_bytes': len(raw),
        }

    @property
    def results(self):
        with self._lock:
            return tuple(self._results)

    def close(self):
        """Stop only audio workers owned by this backend instance."""
        with self._lock:
            processes = tuple(self._processes)
        for process in processes:
            if process.poll() is None:
                process.terminate()
        for process in processes:
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=3)

    def _new_run_dir(self):
        # The resource must sit inside the game directory for DARE to stream it,
        # so the worker's directory is created there (the writable `work` tree),
        # not under `runs/`.
        assert_writable_target(self._play_dir, label='DARE playback directory')
        path = self._play_dir / ('_dare_play_' + uuid.uuid4().hex)
        assert_writable_target(path, label='DARE audio worker directory')
        path.mkdir()
        return path

    @staticmethod
    def _remove_run_dir(path):
        target = assert_writable_target(path, label='DARE audio cleanup')
        if target.exists():
            shutil.rmtree(target)

    def _collect_worker(self, process, run_dir):
        stdout, stderr = process.communicate()
        result = {
            'worker_pid': process.pid,
            'returncode': process.returncode,
            'stdout': stdout.decode('utf-8', 'replace').strip(),
            'stderr': stderr.decode('utf-8', 'replace').strip(),
        }
        with self._lock:
            self._processes.discard(process)
            self._results.append(result)
        self._remove_run_dir(run_dir)

    def _sample_worker_command(self, audio_path):
        dll_literal = json.dumps(os.fspath(self._dare), ensure_ascii=True)
        audio_literal = "'" + os.fspath(audio_path).replace("'", "''") + "'"
        native = f'''using System;
using System.Runtime.InteropServices;
public static class ZlatoDareSample {{
  [DllImport({dll_literal}, EntryPoint="_DARE_Init@16", CallingConvention=CallingConvention.StdCall)]
  public static extern int Init(int device, int rate, int channels, int flags);
  [DllImport({dll_literal}, EntryPoint="_DARE_Start@0", CallingConvention=CallingConvention.StdCall)]
  public static extern int Start();
  [DllImport({dll_literal}, EntryPoint="_DARE_SampleLoad@24", CallingConvention=CallingConvention.StdCall)]
  public static extern int SampleLoad(int mode, string fileName, int a3, int a4, int a5, int flags);
  [DllImport({dll_literal}, EntryPoint="_DARE_SamplePlayEx@24", CallingConvention=CallingConvention.StdCall)]
  public static extern int SamplePlayEx(int sample, int a2, int a3, int a4, int a5, int a6);
  [DllImport({dll_literal}, EntryPoint="_DARE_SampleSetVAMParams@12", CallingConvention=CallingConvention.StdCall)]
  public static extern int SampleSetVAMParams(int sample, int a2, int a3);
  [DllImport({dll_literal}, EntryPoint="_DARE_SampleFree@4", CallingConvention=CallingConvention.StdCall)]
  public static extern int SampleFree(int sample);
  [DllImport({dll_literal}, EntryPoint="_DARE_Stop@0", CallingConvention=CallingConvention.StdCall)]
  public static extern int Stop();
  [DllImport({dll_literal}, EntryPoint="_DARE_Free@0", CallingConvention=CallingConvention.StdCall)]
  public static extern int Free();
}}'''
        script = f'''$ErrorActionPreference = 'Stop'
Add-Type -TypeDefinition @'
{native}
'@
$initialized = $false
$handle = 0
try {{
  $init = [ZlatoDareSample]::Init(-1, 44100, 4, 0)
  if ($init -eq 0) {{ throw 'DARE_Init failed' }}
  $initialized = $true
  $start = [ZlatoDareSample]::Start()
  if ($start -eq 0) {{ throw 'DARE_Start failed' }}
  $handle = [ZlatoDareSample]::SampleLoad(0, {audio_literal}, 0, 0, 8, 0)
  if ($handle -eq 0) {{ throw 'DARE_SampleLoad failed' }}
  $channel = [ZlatoDareSample]::SamplePlayEx($handle, 0, 0, 0, 0, 0)
  if ($channel -eq 0) {{
    [void][ZlatoDareSample]::SampleSetVAMParams($handle, 6, 0)
    $channel = [ZlatoDareSample]::SamplePlayEx($handle, 0, 0, 0, 0, 0)
  }}
  if ($channel -eq 0) {{ throw 'DARE_SamplePlayEx failed' }}
  Start-Sleep -Milliseconds 2000
  [pscustomobject]@{{ init=$init; start=$start; handle=$handle; channel=$channel }} | ConvertTo-Json -Compress
}} finally {{
  if ($handle -ne 0) {{ [void][ZlatoDareSample]::SampleFree($handle) }}
  if ($initialized) {{ [void][ZlatoDareSample]::Stop(); [void][ZlatoDareSample]::Free() }}
}}'''
        return base64.b64encode(script.encode('utf-16le')).decode('ascii')

    def _worker_command(self, audio_path):
        # json.dumps produces a valid escaped C# string literal for DllImport.
        dll_literal = json.dumps(os.fspath(self._dare), ensure_ascii=True)
        audio_literal = "'" + os.fspath(audio_path).replace("'", "''") + "'"
        native = f'''using System;
using System.Runtime.InteropServices;
public static class ZlatoDareAudio {{
  [DllImport({dll_literal}, EntryPoint="_DARE_Init@16", CallingConvention=CallingConvention.StdCall)]
  public static extern int Init(int device, int rate, int channels, int flags);
  [DllImport({dll_literal}, EntryPoint="_DARE_Start@0", CallingConvention=CallingConvention.StdCall)]
  public static extern int Start();
  [DllImport({dll_literal}, EntryPoint="_DARE_StreamCreateFile@20", CallingConvention=CallingConvention.StdCall, CharSet=CharSet.Ansi)]
  public static extern int StreamCreateFile(int memory, string fileName, int a3, int a4, int a5);
  [DllImport({dll_literal}, EntryPoint="_DARE_StreamPlay@16", CallingConvention=CallingConvention.StdCall)]
  public static extern int StreamPlay(int token, int a2, int a3, int a4);
  [DllImport({dll_literal}, EntryPoint="_DARE_StreamGetFilePosition@8", CallingConvention=CallingConvention.StdCall)]
  public static extern int StreamGetFilePosition(int token, int mode);
  [DllImport({dll_literal}, EntryPoint="_DARE_StreamFree@4", CallingConvention=CallingConvention.StdCall)]
  public static extern int StreamFree(int token);
  [DllImport({dll_literal}, EntryPoint="_DARE_Stop@0", CallingConvention=CallingConvention.StdCall)]
  public static extern int Stop();
  [DllImport({dll_literal}, EntryPoint="_DARE_CDFree@0", CallingConvention=CallingConvention.StdCall)]
  public static extern int CDFree();
  [DllImport({dll_literal}, EntryPoint="_DARE_Free@0", CallingConvention=CallingConvention.StdCall)]
  public static extern int Free();
}}'''
        script = f'''$ErrorActionPreference = 'Stop'
Add-Type -TypeDefinition @'
{native}
'@
$initialized = $false
$token = 0
try {{
  $init = [ZlatoDareAudio]::Init(-1, 44100, 4, 0)
  if ($init -eq 0) {{ throw 'DARE_Init failed' }}
  $initialized = $true
  $start = [ZlatoDareAudio]::Start()
  if ($start -eq 0) {{ throw 'DARE_Start failed' }}
  $token = [ZlatoDareAudio]::StreamCreateFile(0, {audio_literal}, 0, 0, 0)
  if ($token -eq 0 -or $token -eq -1) {{ throw 'DARE_StreamCreateFile failed' }}
  $positionBefore = [ZlatoDareAudio]::StreamGetFilePosition($token, 0)
  $play = [ZlatoDareAudio]::StreamPlay($token, 1, 0, 0)
  if ($play -eq 0) {{ throw 'DARE_StreamPlay failed' }}
  $last = $positionBefore
  $stable = 0
  $elapsed = 0
  $sawAdvance = $false
  $sawNonzero = ($last -gt 0)
  $ended = $false
  while ($elapsed -lt 60000) {{
    Start-Sleep -Milliseconds 100
    $elapsed += 100
    $position = [ZlatoDareAudio]::StreamGetFilePosition($token, 0)
    if ($position -lt 0) {{
      # Measured (iteration 1615): the export returns -1 with error 5 exactly when
      # the stream slot is empty, which is what DARE does when the stream has
      # ENDED. A line that reported a position and then ended is finished, not
      # broken; a line that never reported one never played.
      if ($sawNonzero) {{ $ended = $true; break }}
      throw 'DARE stream ended before reporting any position'
    }}
    if ($position -gt 0) {{ $sawNonzero = $true }}
    if ($position -gt $last) {{
      $last = $position
      $stable = 0
      $sawAdvance = $true
    }} else {{
      $stable += 1
    }}
    if ($sawAdvance -and $stable -ge 8) {{ break }}
    if (-not $sawNonzero -and $elapsed -ge 5000) {{ throw 'DARE stream reported no position' }}
  }}
  if (-not $sawNonzero) {{ throw 'DARE stream reported no position' }}
  [pscustomobject]@{{ init=$init; start=$start; token=$token; play=$play; position_before=$positionBefore; position_after=$last; elapsed_ms=$elapsed; ended=$ended }} | ConvertTo-Json -Compress
}} finally {{
  if ($token -ne 0 -and $token -ne -1) {{ [void][ZlatoDareAudio]::StreamFree($token) }}
  if ($initialized) {{ [void][ZlatoDareAudio]::Stop(); [void][ZlatoDareAudio]::CDFree(); [void][ZlatoDareAudio]::Free() }}
}}'''
        return base64.b64encode(script.encode('utf-16le')).decode('ascii')
