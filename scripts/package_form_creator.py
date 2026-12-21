#!/usr/bin/env python3
"""Package the ChatGPT Form Creator plugin for the OpenAI submission portal."""

import argparse
import io
import json
from pathlib import Path
import re
import struct
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "integrations/chatgpt/form-creator"
OAUTH = ROOT / "submission/form-creator-oauth.json"
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/"
STATIC = {"plugin.json", "mcp.json", "README.md", "LICENSE", "assets/icon.png"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_package():
    files = {}
    for path in PLUGIN.rglob("*"):
        name = path.relative_to(PLUGIN).as_posix()
        require(not path.is_symlink(), f"Symlink in plugin: {name}")
        if path.is_dir():
            continue
        skill = re.fullmatch(r"skills/([a-z0-9]+(?:-[a-z0-9]+)*)/SKILL.md", name)
        require(name in STATIC or skill, f"Unexpected file: {name}")
        files[name] = path.read_bytes()
        if skill:
            front, sep, body = files[name].decode().partition("\n---\n")
            require(sep and body.strip() and front.startswith("---\n"), f"Invalid skill: {name}")
            require(f"name: {skill[1]}" in front.splitlines(), f"Skill name mismatch: {name}")
            require(re.search(r"^description: \S", front, re.M), f"Missing description: {name}")
    require(STATIC < files.keys(), "Missing required file or skills")

    # Local Codex discovers OAuth. The portal requires explicit endpoints for DCR.
    mcp = json.loads(files["mcp.json"])
    require(mcp["$schema"] == SCHEMA + "mcp.schema.json", "Invalid MCP schema")
    require(list(mcp["mcpServers"]) == ["jotform"], "Expected one Jotform connection")
    server = mcp["mcpServers"]["jotform"]
    require(server == {"type": "streamable-http", "url": "https://mcp.jotform.com/chatgpt-v6-app"},
            "Unexpected ChatGPT connection")
    auth = json.loads(OAUTH.read_bytes())
    require(auth["type"] == "oauth" and auth["client"] == {"mode": "dcr"}, "Expected OAuth DCR")
    endpoints = {"authorizationUrl", "tokenUrl", "registrationUrl"}
    require(auth.keys() == endpoints | {"type", "client", "baseScopes"}, "Unexpected OAuth fields")
    require(all(re.fullmatch(r"https://oauth2\.jotform\.com/[a-z-]+", auth[k]) for k in endpoints),
            "Invalid OAuth URL")
    require(auth["baseScopes"] == ["full"], "Form writes require full scope")
    server["extensions"] = {"com.openai": {"auth": auth}}
    files["mcp.json"] = (json.dumps(mcp, indent=2) + "\n").encode()
    return files


def validate_listing(files):
    manifest = json.loads(files["plugin.json"])
    require(manifest["$schema"] == SCHEMA + "plugin.schema.json", "Invalid plugin schema")
    require(manifest["name"] == PLUGIN.name, "Wrong plugin identity")
    require(re.fullmatch(r"(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}", manifest["version"]), "Invalid version")
    ext = manifest["extensions"]["com.openai"]
    require("apps" not in manifest and "apps" not in ext, "Do not include account bindings")
    listing = ext["interface"]
    for key, limit in (("displayName", 30), ("shortDescription", 30),
                       ("longDescription", 4000), ("developerName", 80)):
        require(0 < len(listing[key].strip()) and len(listing[key]) <= limit, f"Invalid {key}")
    prompts = listing["defaultPrompt"]
    require(0 < len(prompts) <= 3 and len({" ".join(p.split()) for p in prompts}) == len(prompts)
            and all(p.strip() and len(p) <= 128 and len(p.splitlines()) == 1 for p in prompts),
            "Invalid starter prompts")
    for key in ("websiteURL", "privacyPolicyURL", "termsOfServiceURL", "supportURL"):
        require(listing[key].startswith("https://www.jotform.com/") and len(listing[key]) <= 1024, key)
    require(listing["category"] == "Productivity", "Unexpected category")
    for key in ("logo", "composerIcon"):
        require(listing[key] == "./assets/icon.png", f"Missing {key}")
    png = files["assets/icon.png"]
    require(png.startswith(b"\x89PNG\r\n\x1a\n") and len(png) <= 5 * 1024 * 1024, "Invalid icon")
    width, height = struct.unpack(">II", png[16:24])
    require(256 <= width == height <= 4096, "Invalid icon dimensions")
    cases = ext["review"]["test_cases"]
    for kind, count in (("positive", 5), ("negative", 3)):
        require(len(cases[kind]) == count, f"Expected {count} {kind} cases")
        keys = ["description", "prompt"]
        if kind == "positive":
            keys += ["tools_triggered", "expected_behavior"]
        for case in cases[kind]:
            require(all(isinstance(case[k], str) and case[k].strip() for k in keys), f"Invalid {kind} case")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    output = parser.parse_args().output.resolve()
    require(output.suffix == ".zip" and not output.is_relative_to(PLUGIN), "Choose a ZIP outside the plugin")
    files = read_package()
    validate_listing(files)
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, contents in sorted(files.items()):
            info = ZipInfo(name)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, contents, compress_type=ZIP_DEFLATED)
    with ZipFile(buffer) as archive:
        require(archive.namelist() == sorted(files), "Unexpected archive inventory")
        require(all(archive.read(name) == data for name, data in files.items()), "ZIP verification failed")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(buffer.getvalue())
    print(f"Created {output} ({len(files)} files)")


if __name__ == "__main__":
    main()
