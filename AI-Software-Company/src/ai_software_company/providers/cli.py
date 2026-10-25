"""Explicit provider diagnostics and file-based text chat; no output execution."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from ..config import load_config
from ..errors import CompanyError
from ..logging import EventLogger, LogEvent
from ..workspace import Workspace
from .base import MAX_PROMPT_BYTES, ChatMessage, ChatRequest
from .errors import ProviderError, ProviderErrorCode
from .ollama import OllamaProvider


def add_provider_parser(parser: argparse.ArgumentParser) -> None:
    commands = parser.add_subparsers(dest="provider_command", required=True)
    for action, help_text in (("check", "Inspect local model capabilities without generation"),
                              ("chat", "Send a guarded UTF-8 prompt file to the local model")):
        command = commands.add_parser(action, help=help_text)
        command.add_argument("--root", required=True, type=Path)
        command.add_argument("--workspace", required=True, type=Path)
        if action == "chat":
            command.add_argument("--file", required=True, type=Path)


def run_provider_command(args: argparse.Namespace, workspace: Workspace) -> int:
    logger = EventLogger()
    try:
        config = load_config(workspace.checked_path("company.toml"))
        logger = EventLogger(config.log_level)
        provider = OllamaProvider(config.ollama)
        if args.provider_command == "check":
            result = provider.capabilities()
            if not result.text_chat:
                raise ProviderError(ProviderErrorCode.UNSUPPORTED)
            output = {"status": "available", **asdict(result)}
            event = LogEvent.PROVIDER_CHECKED
        else:
            target = workspace.checked_path(args.file)
            try:
                with target.open("rb") as stream:
                    payload = stream.read(MAX_PROMPT_BYTES + 4)
                prompt = payload.decode("utf-8-sig")
            except (OSError, UnicodeError):
                raise ProviderError(ProviderErrorCode.INVALID_REQUEST) from None
            result = provider.chat(ChatRequest((ChatMessage("user", prompt),)))
            output = {"status": "truncated" if result.truncated else "ok", **asdict(result)}
            event = LogEvent.PROVIDER_COMPLETED
        print(json.dumps(output, ensure_ascii=True, indent=2))
        logger.emit(event)
        return 0
    except CompanyError as error:
        output = {"status": "failed", "error": str(error)}
        if isinstance(error, ProviderError):
            output.update(code=error.code, retryable=error.retryable)
        print(json.dumps(output, ensure_ascii=True))
        logger.emit(LogEvent.PROVIDER_FAILED)
        return 1
