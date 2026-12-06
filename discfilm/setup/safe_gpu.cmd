@echo off
rem Optional: cap the RTX 5070 at 190 W (default 250 W) before long renders. The card crashed twice at ~244 W.
rem Right-click -> Run as administrator. Resets on reboot. Costs roughly 10-15%% speed, much less heat and fewer spikes.
nvidia-smi -pl 190
nvidia-smi --query-gpu=power.limit,temperature.gpu --format=csv
pause
