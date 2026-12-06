# Woodpecker Tracker

A local-first Python tool for recording repeated chess exercise cycles and exploring public Chess.com Rapid results. The browser interface records training directly; a spreadsheet is not required.

## Install and run

Requires Python 3.10+ and [uv](https://docs.astral.sh/uv/). In the project directory:

```sh
uv tool install .
woodpecker-tracker
```

Open the address printed by the command. Keep the terminal running while using the app, and press Ctrl+C to stop it. To change the port or data location:

```sh
woodpecker-tracker --port 8765 --data-dir YOUR_DATA_DIRECTORY
```

By default, records are stored in `~/.woodpecker-tracker/tracker.json`, outside the repository. The server listens only on the local loopback interface. It is not designed to be exposed to the internet or shared by multiple users.

To update an installed version from the local checkout, run `uv tool install --force .`. If the executable is not on your path, follow uv's setup instructions or run it from uv's tool bin directory.

For detailed instructions, see the [documentation](docs/index.md). To build the MkDocs site locally:

```sh
uv run --extra docs mkdocs build --strict
```

## Use

- The initial plan contains 222 exercises in each of seven cycles. Cycle one starts tomorrow by default and has a 28-day target. Its initial schedule assigns eight exercises per day, with six on the final day. For later cycles, save a start and target, then use **Plan exercise dates** to schedule unscored exercises. Editing a cycle's start date does not automatically reschedule exercise dates.
- For each attempted exercise, record its actual date, solve seconds, score, maximum available points, and optional note. The timer stops before checking the solution. Save the group before navigating away.
- A score of zero counts as attempted. A cycle's points percentage is hidden until every scored exercise has a maximum. Session time is the sum of individual solve times and excludes review, research, and breaks.
- Enter your Chess.com username and choose the first date, then refresh. The app downloads public completed standard Rapid games through the current UTC date and saves a current Rapid rating snapshot. Data is separated by username and retained locally. A refresh is not automatic.
- Comparison uses equally long before/during windows based on the selected cycle. The app warns if the downloaded date range does not cover the comparison. Game counts, ratings, and results can vary for reasons other than training.
- Export a JSON backup regularly. Restoring it replaces all current data. XLSX export is for analysis and sharing; it is not a restore format.

## Privacy and limitations

Training records are not sent to Chess.com or stored in the repository. Local records are not encrypted; anyone with access to the data directory or local server may be able to read or change them. Refreshing contacts the Chess.com public API with the chosen username and downloads publicly available games. Rated and unrated Rapid games are both included. Archive dates are UTC completion dates, and archive ratings are labelled as reported by Chess.com rather than assumed to be pre-game.

Two open tabs cannot silently overwrite one another: stale saves are rejected. Reload after a conflict, first copying any unsaved edits. Data is not synchronized between devices. The app provides no accounts or cloud hosting.

## Tests

```sh
python -m unittest discover -s tests
```
