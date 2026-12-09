# raspy

Small tools for work with coding agents. Each tool is a plugin in its own folder. Each plugin installs alone.

## Plugins

| Plugin | What it does |
| --- | --- |
| [`spec`](plugins/spec) | A specification tree for a project: requirements, design, code and tests in one chain, with a check and controlled write commands. |

## Install

In Claude Code:

```
/plugin marketplace add raulduk3/raspy
/plugin install spec@raspy
```

A plugin puts its commands on the path of the session, and it adds its skills and its hooks.

## Layout

```
.claude-plugin/marketplace.json   the list of the plugins
plugins/NAME/                     one plugin: bin/, lib/, hooks/, skills/, tests/, docs/
bin/check                         the tests of each plugin, then the validation of each manifest
```

A plugin imports no code of a different plugin. Plugins connect through commands and files.

## Check

```
bin/check
```

The check needs Bash, Git and Python 3. It validates the manifests when the `claude` command is present.

## License

MIT. See [LICENSE](LICENSE).
