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

Set up [isx](https://isx.run/docs) 0.6.2 or later on the host. Configure the OpenAI, Claude, Bob and GitHub accounts used by these templates. Add this repository's `isx/` directory to `searchPaths` in `~/.config/incus-spawn/config.yaml`. For a checkout in `~/src`, add:

```yaml
searchPaths:
  - ~/src/keycloak-ai-skills/isx
```

Run `isx templates list -v` and check that the five definitions in [isx/images](../isx/images/) come from this checkout. Later search paths can override definitions with the same names.

### Build and start a sandbox

| Template | Use it for |
| --- | --- |
| `tpl-keycloak-ai-skills` | Work on this collection. In `~/keycloak-ai-skills`, run `source .venv/bin/activate` before the [collection checks](../AGENTS.md#validate-the-change). |
| `tpl-keycloak` | Work on public Keycloak with a JDK and Podman. Git uses `upstream` for Keycloak and `origin` for the sandbox GitHub account's fork. |
| `tpl-keycloak-private` | Work on private Keycloak from `~/keycloak-private`, with the public checkout at `~/keycloak`. The sandbox GitHub account needs access to the private repository. |

For example, build the collection template and open a shell in a new sandbox.

```bash
isx build --with-parents tpl-keycloak-ai-skills
isx branch skills-dev --from tpl-keycloak-ai-skills --shell
```

### Upgrade templates

Run the upgrade command on the isx host from the clean checkout configured in `searchPaths`. It fast-forwards that checkout from its upstream branch, then rebuilds the collection and public Keycloak templates when the checkout revision changes. It records a successful build and retries a failed build on the next run.

```bash
bash ~/src/keycloak-ai-skills/isx/upgrade-templates.sh
```

Pass template names to choose which sandboxes to rebuild. Include `tpl-keycloak-private` only on hosts whose sandbox account can read the private repository.

Branch a fresh sandbox to try the upgraded template. Existing sandboxes keep their installed versions and work.

To automate upgrades, schedule the same command as the host user who runs isx after trying it manually. For example, this crontab entry checks daily at 06:00. Adjust the checkout path and make sure the scheduler's `PATH` includes Git and isx.

```cron
0 6 * * * bash "$HOME/src/keycloak-ai-skills/isx/upgrade-templates.sh" >> "$HOME/keycloak-isx-upgrade.log" 2>&1
```

For a manual rebuild of the same revision, use `isx build --with-parents <template>`.

### Where installed versions come from

[`tpl-skills.yaml`](../isx/images/tpl-skills.yaml) pins the Keycloak AI Skills and Superpowers release tags used by Codex, Claude Code and Bob Shell. Keycloak AI Skills installs from a separate release checkout, so the development checkout at `~/keycloak-ai-skills` is available for editing. [`ripwire.yaml`](../isx/tools/ripwire.yaml) pins the Ripwire downloads and their checksums for both architectures. To roll out a new version, update the release tag or the Ripwire URLs, checksums and link paths in the definitions. The next upgrade run picks up those changes.

During the build, isx copies [the sandbox guidance](../isx/AGENTS.md) from the development checkout into `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md` and `~/.bob/rules/AGENTS.md` in the image. Bob Shell reads its copy as a global rule.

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
