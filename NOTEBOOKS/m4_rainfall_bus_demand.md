# M4: Rainfall Intensity and Hourly Bus Demand

## Self-Generated Question
How does average hourly rainfall intensity relate to bus passenger demand across different hours of the day and day types (weekday vs weekend/holiday)?

## Business Justification
Rainfall is one of the few external factors a Singapore bus operator can forecast but cannot control. If demand shifts systematically between dry, light-rain and heavy-rain hours, operators can pre-position capacity, adjust headways ahead of forecast storms, and set realistic reliability targets instead of reacting after buses are already overcrowded or running empty. Critically, the sensitivity is unlikely to be uniform: peak-hour commuters travelling to work or school have little flexibility, whereas off-peak and weekend discretionary trips are far easier to defer or shift to another mode.

## Analytical Scope and Limitation
LTA origin–destination volumes are aggregated to month, day type and hour-of-day and contain no individual journey date. Rainfall is therefore aggregated to matching monthly-hourly averages before joining, so this analysis compares like grain with like grain. It reveals seasonal and hour-of-day associations, not day-specific causal weather effects. Bus stops are matched to their nearest rainfall station within 3000 m as a spatial proxy, not proof of rainfall at the stop itself.