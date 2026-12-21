# A minimal project CLI

This example is for a POSIX web repo with a committed `dev` command and the Playwright test runner. Adapt the commands to the scripts, package manager, and test scope already owned by the app. Keep the CLI in the project so a tester runs the same entry point as an agent.

Put this in `bin/project` and make it executable with `chmod +x bin/project`.

```sh
#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
command=${1:-}
case "$command" in
    dev)
        shift
        exec npm run dev -- --host 127.0.0.1 "$@"
        ;;
    smoke)
        shift
        exec ./node_modules/.bin/playwright test e2e/smoke.spec.ts "$@"
        ;;
    *)
        printf 'Usage: bin/project dev [args] | smoke [args]\n' >&2
        exit 2
        ;;
esac
```

This `dev` example passes the loopback flag used by Vite. Use the documented equivalent for another framework. If your Playwright config owns the server startup through `webServer`, run only `bin/project smoke`. Otherwise run `bin/project dev` and point Playwright's configured base URL at that instance, then run `bin/project smoke`. If the app depends on local data, add a `seed` subcommand that calls its fixture loader using the documented test storage.

Have `e2e/smoke.spec.ts` use a real path through the app. For an app with a display preference, open Settings, select compact mode, save, reload, and check the persisted preference from the newly rendered controls. For a server-backed write, make an independent read of the affected record or revisit its detail route. Use a repeatable fixture and leave the test instance usable for another run. [Vite server options](https://vite.dev/config/server-options#server-host) · [Playwright web server](https://playwright.dev/docs/test-webserver) · [Playwright best practices](https://playwright.dev/docs/best-practices)
