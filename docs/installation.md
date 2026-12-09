# Installation

Use the [install or upgrade commands for your client](../README.md#quick-start), then start a new session to load the new version.

## Manual download

Download `keycloak-ai-skills-X.Y.Z.tar.gz` and its accompanying `.tar.gz.sha256` file from the [latest release](https://github.com/lhanusov/keycloak-ai-skills/releases/latest). Save both in the same directory. Replace `X.Y.Z` with the downloaded version, then verify and extract:

```bash
sha256sum --check keycloak-ai-skills-X.Y.Z.tar.gz.sha256
tar -xzf keycloak-ai-skills-X.Y.Z.tar.gz
```

These commands require `sha256sum` and `tar`. After extracting, install the directory with your client's local plugin installer, or copy an entire skill folder into its supported skill directory. Include the skill's references, assets, and scripts.

For standalone skill locations, see [client support](../skills/add-skill/references/client-support.md). Keep hidden client integration directories when installing the complete plugin.

## Run the skills in an isx sandbox

On a host with [isx](https://isx.run/docs) set up, add this checkout's `isx/` directory to `searchPaths` in `~/.config/incus-spawn/config.yaml`. For example, if you cloned the repository in `~/src`:

```yaml
searchPaths:
  - ~/src/keycloak-ai-skills/isx
```

Run `isx templates list -v` and confirm the five definitions in [isx/images](../isx/images/) resolve to this checkout before building. Search paths can override local definitions with the same names.

```bash
isx build --with-parents tpl-keycloak-ai-skills
isx branch skills-dev --from tpl-keycloak-ai-skills
```

Use `tpl-keycloak-ai-skills` to work on this collection. Its checkout includes a Python virtual environment. Run `source .venv/bin/activate` in the sandbox shell before the [collection checks](../AGENTS.md#validate-the-change).

For Keycloak development, the [public](../isx/images/tpl-keycloak.yaml) and [private](../isx/images/tpl-keycloak-private.yaml) templates clone the contributor's forks as `origin` and add the corresponding `keycloak` organization repositories as `upstream`. Before building, replace `lhanusov` in each applicable `repos[].url` with the owner of your fork. isx requires a literal clone URL.

Build and branch `tpl-keycloak` for the public checkout, JDK and Podman. For private work, use `tpl-keycloak-private` with a sandbox GitHub account that can read the private fork and upstream repository. This child template opens in `~/keycloak-private` and keeps the public checkout at `~/keycloak`.

All three development templates inherit [Ripwire](../isx/tools/ripwire.yaml) from `tpl-agent`. Their shared `tpl-skills` parent installs Keycloak AI Skills and Superpowers v7.0.2 for Codex, Claude Code and Bob Shell. It copies [isx/AGENTS.md](../isx/AGENTS.md) to `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md` and `~/.bob/AGENTS.md` inside the image. The copy comes from the skills repository revision cloned during the build. To pick up a guidance change, rebuild the chosen template with `--with-parents` and start a fresh instance.

## Bob IDE and other clients

The Bob Shell extension command installs the Shell integration. Bob IDE uses separate [skill discovery](https://bob.ibm.com/docs/ide/features/skills); install standalone skill folders through the IDE's supported mechanism.

Other Agent Skills clients can use the same skill folders through their own installer.

## If a skill is unavailable

1. Confirm that the plugin or extension is installed in the client you are using.
2. Start a new session after installation or an update.
3. Check the client's skill list; Gemini CLI exposes `/skills list`.
4. Try the explicit [invocation syntax](usage.md#invocation).
5. For a standalone skill, check its location against [client support](../skills/add-skill/references/client-support.md).

Passing repository checks does not confirm that your client has loaded the skills.

Client documentation: [Codex plugins](https://developers.openai.com/plugins/build/plugins), [Claude plugin commands](https://code.claude.com/docs/en/plugins/cli-reference), [Copilot plugin commands](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference), [Gemini extensions](https://geminicli.com/docs/extensions/reference/), and [Bob IDE skills](https://bob.ibm.com/docs/ide/features/skills).
