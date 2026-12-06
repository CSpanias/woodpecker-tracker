# Chess.com Rapid

## Refresh public data

Enter a Chess.com username, choose **Games from (UTC)**, and select **Refresh from Chess.com**. The app retrieves public completed standard Rapid games from that date through the current UTC date, plus the current Rapid rating. Refreshing also records a dated rating snapshot.

Games are stored locally by username. Refreshes merge games by URL so the same game is not counted twice. The username is sent to Chess.com; training records are not sent. The refresh is manual, not a background sync.

Rated and unrated games are included. Game dates are their UTC completion dates, not necessarily their start dates.

## Reading the dashboard

- **Rapid rating** is the current rating returned by the stats endpoint at the latest refresh.
- **Monthly results** group cached games by completion month. W/D/L means wins, draws, and losses.
- **Game score** is `(wins + draws / 2) / games`, distinct from the percentage of games won.
- **Rating history** uses the player rating reported in each game archive. The app does not assume that this field represents the rating before a game.
- **Cycle comparison** compares the selected cycle's elapsed period with an equally long period immediately before it. If the data coverage is incomplete or unverified, the app displays a warning.

To compare a full 28-day cycle, refresh from at least 28 days before the cycle start after the cycle ends. A shorter first refresh remains partial until the earlier dates are fetched.

Changes in rating or results do not prove that training caused them. Opponents, game volume, and many other factors can also affect results.
