# 0/1 Knapsack Blitz Solver

Exact 0/1 knapsack solver in Python 3 (standard library only), built for the make.fun 0/1 Knapsack Blitz bounty.

## How it works

For each test case it picks the cheapest exact method that fits the case shape:

- Capacity DP when n x W is small
- Value DP when n x total value is small
- Meet-in-the-middle with Pareto pruning when n <= 30
- Trivial all-fit shortcut when total weight <= W

## Usage

Grading mode: reads the single input file in /input/ and writes the answer to /output/.
Fallback: reads stdin and writes stdout.

Input format: first line T; each case has N and W, then N lines of weight and value.
Output: T lines, one maximum total value per case.

## License

MIT - see LICENSE.
