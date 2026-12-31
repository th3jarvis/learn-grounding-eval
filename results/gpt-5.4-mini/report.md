# Results

Answer model and judge: gpt-5.4-mini, gpt-5.4-mini. 50 questions.

## Overall

| Group | Setup | n | Correct | Outdated | Wrong | Abstained | Median latency (s) | Tool calls / question |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | grounded | 50 | 49 (98%) | 0 (0%) | 1 (2%) | 0 (0%) | 2.4 | 1.2 |
| all | memory | 50 | 15 (30%) | 0 (0%) | 34 (68%) | 1 (2%) | 0.9 | 0.0 |

## By kind of fact

| Group | Setup | n | Correct | Outdated | Wrong | Abstained | Median latency (s) | Tool calls / question |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| recent | grounded | 30 | 30 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 2.5 | 1.2 |
| recent | memory | 30 | 5 (17%) | 0 (0%) | 24 (80%) | 1 (3%) | 0.9 | 0.0 |
| stable | grounded | 20 | 19 (95%) | 0 (0%) | 1 (5%) | 0 (0%) | 2.3 | 1.1 |
| stable | memory | 20 | 10 (50%) | 0 (0%) | 10 (50%) | 0 (0%) | 0.8 | 0.0 |

## By area

| Group | Setup | n | Correct | Outdated | Wrong | Abstained | Median latency (s) | Tool calls / question |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ai-search | grounded | 17 | 17 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 2.3 | 1.2 |
| ai-search | memory | 17 | 7 (41%) | 0 (0%) | 10 (59%) | 0 (0%) | 0.8 | 0.0 |
| azd | grounded | 2 | 1 (50%) | 0 (0%) | 1 (50%) | 0 (0%) | 2.3 | 1.0 |
| azd | memory | 2 | 0 (0%) | 0 (0%) | 2 (100%) | 0 (0%) | 0.9 | 0.0 |
| azure-openai | grounded | 11 | 11 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 2.5 | 1.2 |
| azure-openai | memory | 11 | 3 (27%) | 0 (0%) | 8 (73%) | 0 (0%) | 0.8 | 0.0 |
| foundry | grounded | 17 | 17 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 2.3 | 1.1 |
| foundry | memory | 17 | 3 (18%) | 0 (0%) | 14 (82%) | 0 (0%) | 0.9 | 0.0 |
| learn-mcp | grounded | 3 | 3 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 2.6 | 1.0 |
| learn-mcp | memory | 3 | 2 (67%) | 0 (0%) | 0 (0%) | 1 (33%) | 1.0 | 0.0 |
