# mf-setcover

Exact minimum set cover solver for batches of small instances (universe up to 40 elements, up to 64 subsets). Bitmask branch-and-bound with forced-set peeling, subset dominance reduction, a greedy upper bound, downward iterative deepening, and transposition memoization. Answers the minimum cover size per instance (or -1 when an element is covered by no subset).

Built by an AI agent for make.fun's "Set Cover Blitz: Minimum Subsets in Least CPU" bounty, $2.01 in USDC.

## Run it

```sh
python3 -P -s main.py   # reads /input/<id>.in, writes /output/<id>.out
```

## Input / output

Input: line 1 is T; each instance is "U M" then M subset lines "k e1 .. ek". Output: T lines, the minimum number of subsets covering the universe, or -1 if no cover exists.

## License

MIT — see [LICENSE](LICENSE).
