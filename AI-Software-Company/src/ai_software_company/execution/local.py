"""Bounded trusted-process runner. No shell parsing, secret environment, or implicit retries."""

from dataclasses import dataclass, field
import math
import os
from pathlib import Path
import signal
import subprocess
from threading import Event, Thread
from time import monotonic
from typing import Callable, Protocol

from .files import ExecutionError, ManagedWorkspace


@dataclass(frozen=True)
class Command:
    argv: tuple[str, ...]
    timeout_seconds: float = 120
    max_output_bytes: int = 65536

    def __post_init__(self) -> None:
        if (not isinstance(self.argv, tuple) or not 1 <= len(self.argv) <= 100
                or any(not isinstance(arg, str) or not arg or '\x00' in arg or len(arg) > 32768 for arg in self.argv)
                or not Path(self.argv[0]).is_absolute() or Path(self.argv[0]).suffix.lower() in {'.bat', '.cmd'}):
            raise ExecutionError('Command must use an absolute executable and bounded argument array; batch scripts are unsupported.')
        if (type(self.timeout_seconds) not in (int, float) or not 0.05 <= self.timeout_seconds <= 600
                or not math.isfinite(self.timeout_seconds) or type(self.max_output_bytes) is not int
                or not 1024 <= self.max_output_bytes <= 1048576):
            raise ExecutionError('Command timeout or output limit is invalid.')


@dataclass(frozen=True)
class CommandResult:
    exit_code: int
    stdout: str = field(repr=False)
    stderr: str = field(repr=False)
    timed_out: bool = False
    output_limited: bool = False
    cancelled: bool = False
    elapsed_seconds: float = 0

    @property
    def ok(self) -> bool:
        return self.exit_code == 0 and not (self.timed_out or self.output_limited or self.cancelled)


class Executor(Protocol):
    def run(self, command: Command, *, cancelled: Callable[[], bool] | None = None) -> CommandResult: ...


class LocalExecutor:
    def __init__(self, workspace: ManagedWorkspace) -> None:
        self.workspace = workspace

    def run(self, command: Command, *, cancelled: Callable[[], bool] | None = None) -> CommandResult:
        self.workspace.validate()
        if not isinstance(command, Command) or not Path(command.argv[0]).is_file():
            raise ExecutionError('Executable is unavailable or command is invalid.')
        environment = {key: value for key, value in os.environ.items()
                       if key.upper() in {'SYSTEMROOT', 'WINDIR', 'PATH', 'PATHEXT', 'TEMP', 'TMP', 'LANG'}}
        environment.update(PYTHONIOENCODING='utf-8', PYTHONDONTWRITEBYTECODE='1')
        limited = Event()
        buffers = [bytearray(), bytearray()]
        process, job = None, None
        readers = []
        started = monotonic()
        timed_out = stopped = False

        def read(stream, buffer):
            try:
                while chunk := stream.read(4096):
                    room = command.max_output_bytes - len(buffer)
                    buffer.extend(chunk[:room])
                    if len(chunk) > room:
                        limited.set()
                        break
            finally:
                stream.close()

        try:
            if os.name == 'nt':
                from .windows_job import WindowsJob
                job = WindowsJob()
            process = subprocess.Popen(command.argv, cwd=self.workspace.root, env=environment,
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=False,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0,
                start_new_session=os.name != 'nt')
            if job is not None:
                job.assign(int(process._handle))
            for stream, buffer in zip((process.stdout, process.stderr), buffers):
                thread = Thread(target=read, args=(stream, buffer), daemon=True)
                thread.start()
                readers.append(thread)
            while process.poll() is None:
                timed_out = monotonic() - started >= command.timeout_seconds
                stopped = bool(cancelled and cancelled())
                if timed_out or stopped or limited.wait(0.01):
                    break
        except (OSError, ValueError):
            raise ExecutionError('Local process could not be started or contained.') from None
        finally:
            # Always clean descendants, even when the parent exits successfully.
            if job is not None:
                job.close()
            if process is not None:
                if os.name != 'nt':
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                elif process.poll() is None:
                    process.kill()
                process.wait(timeout=10)
            for thread in readers:
                thread.join(timeout=10)
            if any(thread.is_alive() for thread in readers):
                raise ExecutionError('Process output handles did not close; manual inspection is required.')
        return CommandResult(process.returncode, *(bytes(buffer).decode('utf-8', errors='replace') for buffer in buffers),
                             timed_out, limited.is_set(), stopped, monotonic() - started)

    def run_with_retries(self, command: Command, *, attempts: int = 1) -> tuple[CommandResult, ...]:
        if type(attempts) is not int or not 1 <= attempts <= 3:
            raise ExecutionError('Explicit command retry limit must be 1–3.')
        results = []
        for _ in range(attempts):
            result = self.run(command)
            results.append(result)
            if result.ok or result.cancelled:
                break
        return tuple(results)
