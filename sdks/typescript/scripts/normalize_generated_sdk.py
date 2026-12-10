#!/usr/bin/env python3
"""Normalize generated TypeScript SDK files for deterministic output."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

_EMPTY_HOOK_REGISTRATION = (
    'import { Hooks } from "./types.js";\n\n'
    "/*\n"
    " * This file is only ever generated once on the first generation "
    "and then is free to be modified.\n"
    " * Any hooks you wish to add should be registered in the initHooks function. "
    "Feel free to define them\n"
    " * in this file or in separate files in the hooks folder.\n"
    " */\n\n"
    "// @ts-ignore remove this line when you add your first hook and hooks is used\n"
    "export function initHooks(hooks: Hooks) {\n"
    "  // Add hooks by calling "
    "hooks.register{ClientInit/BeforeCreateRequest/BeforeRequest/AfterSuccess/AfterError}Hook\n"
    "  // with an instance of a hook that implements that specific Hook interface\n"
    "  // Hooks are registered per SDK instance, "
    "and are valid for the lifetime of the SDK instance\n"
    "}\n"
)


def _strip_empty_hook_registration(generated_dir: Path) -> None:
    """Discard only the exact optional no-op hook scaffold emitted by Speakeasy."""
    registration_file = generated_dir / "hooks" / "registration.ts"
    hooks_file = generated_dir / "hooks" / "hooks.ts"
    if not registration_file.exists() or not hooks_file.exists():
        return
    # Do not parse or strip custom hook code, including modified boilerplate.
    if registration_file.read_text(encoding="utf-8") != _EMPTY_HOOK_REGISTRATION:
        return
    hooks = hooks_file.read_text(encoding="utf-8")
    hook_import = 'import { initHooks } from "./registration.js";\n\n'
    hook_call = "    initHooks(this);\n"
    if hooks.count(hook_import) != 1 or hooks.count(hook_call) != 1:
        return
    hooks = hooks.replace(hook_import, "").replace(hook_call, "")
    hooks_file.write_text(hooks, encoding="utf-8")
    registration_file.unlink()


def _strip_generated_validation_error_context_fields(file_path: Path) -> None:
    original = file_path.read_text(encoding="utf-8")
    normalized = original
    normalized = re.sub(r"export type Context = \{\};\n\n", "", normalized)
    normalized = re.sub(
        r"\n  ctx\?: Context \| undefined;\n  input\?: any \| undefined;",
        "",
        normalized,
    )
    normalized = re.sub(
        r"/\*\* @internal \*/\n"
        r"export const Context\$inboundSchema: z\.ZodMiniType<Context, unknown> = z\.object\(\n"
        r"  \{},\n"
        r"\);\n\n"
        r"export function contextFromJSON\(\n"
        r"  jsonString: string,\n"
        r"\): SafeParseResult<Context, SDKValidationError> \{\n"
        r"  return safeParse\(\n"
        r"    jsonString,\n"
        r"    \(x\) => Context\$inboundSchema\.parse\(JSON\.parse\(x\)\),\n"
        r"    `Failed to parse 'Context' from JSON`,\n"
        r"  \);\n"
        r"\}\n\n",
        "",
        normalized,
    )
    normalized = re.sub(
        r"  ctx: types\.optional\(z\.lazy\(\(\) => Context\$inboundSchema\)\),\n"
        r"  input: types\.optional\(z\.any\(\)\),\n",
        "",
        normalized,
    )

    if normalized != original:
        file_path.write_text(normalized, encoding="utf-8")


def _normalize_sdk_metadata_version(file_path: Path) -> None:
    original = file_path.read_text(encoding="utf-8")
    normalized = re.sub(
        r'openapiDocVersion: "[^"]+",',
        'openapiDocVersion: "0.0.0",',
        original,
    )
    normalized = re.sub(
        r'userAgent: "speakeasy-sdk/typescript ([^"]+) ([^"]+) [^"]+ ([^"]+)",',
        r'userAgent: "speakeasy-sdk/typescript \1 \2 0.0.0 \3",',
        normalized,
    )

    if normalized != original:
        file_path.write_text(normalized, encoding="utf-8")


def _strip_unstable_type_comments(file_path: Path, type_name: str, description: str) -> None:
    original = file_path.read_text(encoding="utf-8")
    normalized = original.replace(
        f"/**\n * {description}\n */\nexport type {type_name} = {{",
        f"export type {type_name} = {{",
    )

    if normalized != original:
        file_path.write_text(normalized, encoding="utf-8")


def normalize_generated_sdk(_schema_path: Path, generated_dir: Path) -> None:
    """Normalize generated SDK output to keep generation deterministic."""
    _strip_empty_hook_registration(generated_dir)
    config_file = generated_dir / "lib" / "config.ts"
    if config_file.exists():
        _normalize_sdk_metadata_version(config_file)

    # Speakeasy output varies in whether these type-level descriptions are present.
    # Normalize only the known unstable comments; retain field documentation.
    for filename, type_name, description in (
        (
            "template-control-input.ts",
            "TemplateControlInput",
            "Template-backed input payload for control create/update requests.",
        ),
        ("regex-template-parameter.ts", "RegexTemplateParameter", "RE2 regex template parameter."),
    ):
        model_file = generated_dir / "models" / filename
        if model_file.exists():
            _strip_unstable_type_comments(model_file, type_name, description)

    validation_error_file = generated_dir / "models" / "validation-error.ts"
    if not validation_error_file.exists():
        return

    _strip_generated_validation_error_context_fields(validation_error_file)


def main() -> None:
    parser = argparse.ArgumentParser(description="Normalize generated TypeScript SDK output.")
    parser.add_argument("--schema", required=True, help="Path to the OpenAPI schema JSON file.")
    parser.add_argument(
        "--generated-dir",
        required=True,
        help="Path to the generated TypeScript SDK directory.",
    )
    args = parser.parse_args()

    normalize_generated_sdk(Path(args.schema), Path(args.generated_dir))


if __name__ == "__main__":
    main()
