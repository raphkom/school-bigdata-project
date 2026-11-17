# M4: Rainfall Intensity and Hourly Bus Demand

## Self-Generated Question
How does average hourly rainfall intensity relate to bus passenger demand across different hours of the day and day types (weekday vs weekend/holiday)?

## Business Justification
Rainfall is one of the few external factors a Singapore bus operator can forecast but cannot control. If demand shifts systematically between dry, light-rain and heavy-rain hours, operators can pre-position capacity, adjust headways ahead of forecast storms, and set realistic reliability targets instead of reacting after buses are already overcrowded or running empty. Critically, the sensitivity is unlikely to be uniform: peak-hour commuters travelling to work or school have little flexibility, whereas off-peak and weekend discretionary trips are far easier to defer or shift to another mode.

## Analytical Scope and Limitation
LTA origin–destination volumes are aggregated to month, day type and hour-of-day and contain no individual journey date. Rainfall is therefore aggregated to matching monthly-hourly averages before joining, so this analysis compares like grain with like grain. It reveals seasonal and hour-of-day associations, not day-specific causal weather effects. Bus stops are matched to their nearest rainfall station within 3000 m as a spatial proxy, not proof of rainfall at the stop itself.

## Insights and Analysis

1. **Keep peak-hour capacity as planned, even when rain is forecast.** Weekday 8am demand is 42.72 trips per corridor when dry and 38.52 in light rain, and 6pm is actually higher in light rain (38.21 vs 35.72). Cutting or adding buses at peak because of rain is not supported by this data.

2. **Plan around the clock and the calendar, not the weather.** Weekday peaks reach 30-54 trips per corridor, while weekends stay flat at about 12-15. Scheduling by hour and day type will bring far more benefit than any rain-based rule.

3. **Do not build a heavy-rain rule yet.** Heavy rain appears in only 6 hours of the day with small volumes. The operator should first collect daily-level rainfall and ridership data before setting any storm-day policy.

**Overall**: Operators should not plan big capacity changes around rain alone, and this data cannot prove cause and effect.