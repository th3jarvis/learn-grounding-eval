# Results

Answer model and judge: gpt-6-luna, gpt-6-luna. 50 questions.

## Overall

| Group | Setup | n | Correct | Outdated | Wrong | Abstained | Median latency (s) | Tool calls / question |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | grounded | 50 | 50 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 3.5 | 1.2 |
| all | memory | 50 | 27 (54%) | 2 (4%) | 17 (34%) | 4 (8%) | 3.9 | 0.0 |

## By kind of fact

| Group | Setup | n | Correct | Outdated | Wrong | Abstained | Median latency (s) | Tool calls / question |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| recent | grounded | 30 | 30 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 3.5 | 1.3 |
| recent | memory | 30 | 10 (33%) | 2 (7%) | 15 (50%) | 3 (10%) | 4.6 | 0.0 |
| stable | grounded | 20 | 20 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 3.5 | 1.1 |
| stable | memory | 20 | 17 (85%) | 0 (0%) | 2 (10%) | 1 (5%) | 2.5 | 0.0 |

## By area

| Group | Setup | n | Correct | Outdated | Wrong | Abstained | Median latency (s) | Tool calls / question |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ai-search | grounded | 17 | 17 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 3.4 | 1.2 |
| ai-search | memory | 17 | 8 (47%) | 1 (6%) | 5 (29%) | 3 (18%) | 5.0 | 0.0 |
| azd | grounded | 2 | 2 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 5.0 | 1.5 |
| azd | memory | 2 | 1 (50%) | 0 (0%) | 1 (50%) | 0 (0%) | 5.2 | 0.0 |
| azure-openai | grounded | 11 | 11 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 4.3 | 1.5 |
| azure-openai | memory | 11 | 8 (73%) | 1 (9%) | 2 (18%) | 0 (0%) | 2.5 | 0.0 |
| foundry | grounded | 17 | 17 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 3.5 | 1.1 |
| foundry | memory | 17 | 7 (41%) | 0 (0%) | 9 (53%) | 1 (6%) | 4.0 | 0.0 |
| learn-mcp | grounded | 3 | 3 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 3.4 | 1.0 |
| learn-mcp | memory | 3 | 3 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 1.6 | 0.0 |
