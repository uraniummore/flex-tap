# Flex tap

This project is an app, where you could log your workouts in gym. Right now, it has nothing, however, that is subject to change.

## Current quests
1. Authentication. Note: auth is recommended for implementation with a table that is separate from user_profile to accomodate Oauth, and possibly password/email pairs.
2. Authorization.
3. Exercises as a selectable model, not plain text. They should have targeting muscles for coverage calculation, and XP value for adding XP counters and levels later. Also think of a coverage model (body) to track how well each muscle group is targeted.
4. Levels and XP for the users. Logging sets adds XP to the current workout based on the exercise and any multiplier. XP decays at the approximate rate the actual muscles decay. Possibly have each muscle group decay at its own rate. There is no need for level calibration: a novice will go slowly and build their level up. An experienced gym-goer could rack up levels fast until they a fitting one for them, then their tempo will naturally slow, and maybe even plateau.
5. XP multipliers. Slow eccentrics, slow concetrics, pauses - all should add some percentage to the experience points. Poor form, swinging, cheating - the opposite. Naturally, it is up to the user to remain fair, since the entire leveling system's purpose is to help them track their actual gym progress and optimise it, not the other way around.
6. Internationalization, localization.
7. Themes. Give a fantasy vibe to the application. Think "Lich", or "Sarenrae" as themes with appropriate aesthetics.
8. Make themes unlockable through leveling up/learning certain exercises (e.g. learn how to do reverse flyes and overhead press, which help one get "wings" and get the Sarenrae theme, think of other options too).
9. Achievements (self-explanatory). Go wild. Hard achievements might take years to get, since this is gym.

## Completed quests
0. ~~User model.~~
