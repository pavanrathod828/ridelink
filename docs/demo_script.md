# Demo script: slide 12 (Role 6, Fensi)

Slide 12 is a pre-recorded video of the app (`demo_slide12.mp4`, 4:00, no audio) that starts by itself
when Pavan reaches the slide. Fensi narrates it live into Pavan's laptop mic. Times are video time;
there is no clock on screen, so start each block when the screen matches the line under it (the
step label at the bottom-left of the video shows where you are). Every number below was read from
the app's screen while the video was recorded. Paced at 2.3 words per second, with at least 3
seconds to spare in every block.

Backup if the video doesn't play: [demo_backup.mp4](https://github.com/pavanrathod828/ridelink/releases/tag/submitted-2026-12-13), or the app itself
(`uvicorn app.main:app`, then http://localhost:8000).

## [0:00]

Thanks, Varshal. This is RideLink running on our laptop. On the left is the control panel, where you pick a scenario, an algorithm, the detour limit and any road closures. The map on the right will show the result.

*On screen: Intro. Map tab, tiny loaded, nothing run yet ("Press Run match…"). The cursor moves over Scenario, Algorithm, Max detour and Close a road, then onto the map.*

## [0:22]

Let's start small: the tiny scenario, with min-cost flow. Blue markers are drivers, orange markers are riders, and the star is campus. Each colored line is one driver's route. The strip at the top says four of five riders got a ride. The red one is the rider no driver could reach within the limits.

*On screen: Step 1 · Tiny. Run at 0:22. Strip: 80%, riders matched (4 of 5). 0:37 cursor on driver D01 (tooltip: 2 riders, detour 9.7 min). 0:42 cursor on the red rider R02 (tooltip: no compatible driver, detour or time limits).*

## [0:51]

Now our greedy trap. Greedy hands the first driver's only seat to the rider with the smaller detour, so this other rider, in red, gets no ride.

*On screen: Step 2 · Greedy trap. greedy_trap + Greedy, Run at 0:51. Strip: 50%, 1 of 2. 0:57 tooltip on the red Rider B: "seats went to others".*

## [1:07]

Same scenario with min-cost flow. Now both riders get a ride, because flow looks at the whole graph instead of grabbing the cheapest pair first.

*On screen: Flow, Run at 1:07. Strip: 100%, 2 of 2. Both riders orange, two routes.*

## [1:31]

Next, the scarce scenario: 10 drivers, only 28 seats, and 60 riders. The Compare tab runs all three algorithms side by side. Each one serves exactly 28 riders, because there are only 28 seats. That's the constricted set Varshal explained. Where they differ is total detour, and flow is the lowest.

*On screen: Step 3 · Scarce on Compare. scarce, Run at 1:30, Compare tab at 1:31. Riders matched 28 / 28 / 28. Total detour: greedy 27.9, flow 22, stable 35.3 min (cursor on it at 1:53).*

## [2:07]

Back on the map with our normal scenario: 30 drivers, 60 riders, and flow serves all 60.

*On screen: Step 4 · Road closure. Map tab, normal, Flow, Run at 2:07. Header: 30 drivers, 60 riders. Strip: 100%, 60 of 60.*

## [2:19]

Now I'll close a stretch of the I-405 with one of our presets. The dashed red line is the closed road. Routes now go around it, and one rider loses their ride.

*On screen: I-405 preset picked at 2:17, Run at 2:19. Dashed red line on the map. Strip: 98.3%, 59 of 60.*

## [2:42]

Now rush hour. Every travel time goes up by half, so fewer pairs still fit the detour and arrival limits. On the compatibility graph tab, B shrinks from 1,532 pairs to 989.

*On screen: Step 5 · Rush hour. Clear all, rush hour on, Run at 2:42. Compatibility graph tab at 2:45: Compatible pairs 989 (cursor on it at 2:53).*

## [3:08]

The detour slider sets how far drivers will go out of their way. At two minutes, B gets much sparser, and the strip at the top shows only 44 of 60 riders getting a ride.

*On screen: Step 6 · Detour slider. Rush hour off, Map tab, slider dragged from 10 to 2 (3:08 to 3:10), Run at 3:11. Strip: 73.3%, 44 of 60.*

## [3:31]

Last, anyone can add themselves. I'll join as a rider, click my pickup point and set my arrival time. The app finds the driver who picks me up, draws the route, and shows my share of the gas cost next to what driving alone would cost.

*On screen: Step 7 · Add yourself. Tab at 3:31, Rider at 3:32, pickup click at 3:35, arrival 08:45 at 3:37, Find my match at 3:40. Card: You ride with D09 (Marco), pickup 1 of 2, gas $0.15 (driving alone $0.30).*

## [3:52]

That's RideLink. Back to Tejas for testing and results.

*On screen: The match card and route stay on screen until the video ends at 4:00. Pavan moves to slide 13.*
