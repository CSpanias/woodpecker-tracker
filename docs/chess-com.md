# Chess.com Rapid

## Refresh public data

Enter a Chess.com username and select **Refresh from Chess.com**. By default, the app retrieves all available public completed standard Rapid game archives through the current UTC date, plus the current Rapid rating. To download a shorter period instead, uncheck **All available history** and choose **Games from (UTC)**. Refreshing also records a dated rating snapshot.

Games are stored locally by username. Refreshes merge games by URL so the same game is not counted twice. The username is sent to Chess.com; training records are not sent. The refresh is manual, not a background sync.

Rated and unrated games are included. Game dates are their UTC completion dates, not necessarily their start dates.

## Reading the dashboard

- **Rapid rating** is the current rating returned by the stats endpoint at the latest refresh.
- **Monthly results** group cached games by completion month. W/D/L means wins, draws, and losses.
- **Game score** is `(wins + draws / 2) / games`, distinct from the percentage of games won.
- **Rating history** uses the player rating reported in each game archive. The app does not assume that this field represents the rating before a game.
- **Cycle comparison** uses the selected set and cycle. Before contains all cached games before its start; during contains games from its start through the actual finish, or through today while unfinished; after contains all cached games after its actual finish, through today. Earlier and later cycles can be included in the before and after periods.
- Each period shows game count, game score, W/D/L, average opponent rating when available, and first and last archived ratings when available. Archive ratings are as reported by Chess.com, not assumed pre-game ratings.

The comparison updates from saved games when you select a cycle or refresh; it does not fetch automatically. Until a full-history refresh has completed through today, the app warns that cached results may be incomplete. A full history can involve many monthly archive requests.

Changes in rating or results do not prove that training caused them. Opponents, game volume, and many other factors can also affect results.
